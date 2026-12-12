import os
from pathlib import Path
import subprocess
import sys
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from cafeteria import mostrar_panel_cafeteria

# evitamos que los mensajes de error salgan con simbolos raros
os.environ["PGCLIENTENCODING"]="utf-8"

# configuracion basica de la pestana del navegador
st.set_page_config(
    page_title="Cafetería Aromitz",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)


def limpiar_error(error: Exception) -> str:
    # sacamos el mensaje limpio del error para no mostrar todo el texto largo
    origen=getattr(error,"orig",None)
    if origen is not None:
        detalle=getattr(origen,"pgerror",None)
        if isinstance(detalle,bytes):
            return detalle.decode("utf-8",errors="replace").strip()
        if isinstance(detalle,str) and detalle.strip():
            return detalle.strip()
        return str(origen).strip()
    return str(error).strip()


@st.cache_resource
def obtener_motor(rol: str = "login"):
    # selecciona la conexion segun el rol autenticado en PostgreSQL
    secreto = st.secrets.get("connections", {}).get("postgresql", {})
    mapa_urls = {
        "login": secreto.get("url_login"),
        "cajero": secreto.get("url_cajero"),
        "gerente": secreto.get("url_gerente"),
    }
    enlace = mapa_urls.get(rol) or secreto.get("url_login") or "postgresql://postgres:postgres@localhost:5432/Cafeteria?client_encoding=utf8"
    return create_engine(enlace, pool_pre_ping=True)


def validar_acceso(motor, curp: str, nombre: str) -> dict | None:
    # limpiamos lo que escribio la persona para buscarla sin fallas
    curp_limpia = (curp or "").strip().upper()
    nombre_limpio = (nombre or "").strip().lower()
    if not curp_limpia or not nombre_limpio:
        return None

    # buscamos al empleado por su curp en la vista segura de login
    with motor.connect() as conexion:
        fila = conexion.execute(
            text("""
                SELECT
                    id_empleado,
                    curp,
                    primer_nombre,
                    apellidop,
                    apellidom,
                    rol,
                    activo
                FROM public.vw_empleados_login
                WHERE UPPER(TRIM(curp)) = :curp
                LIMIT 1;
            """),
            {"curp": curp_limpia},
        ).mappings().first()

    # si no existe o ya no trabaja aqui no lo dejamos pasar
    if not fila or not bool(fila["activo"]):
        return None

    # armamos su nombre completo para revisar si coincide con lo que escribio
    primer_nombre = str(fila["primer_nombre"] or "").strip()
    paterno = str(fila["apellidop"] or "").strip()
    materno = str(fila["apellidom"] or "").strip()
    nombre_completo = " ".join(parte for parte in [primer_nombre, paterno, materno] if parte).strip()

    if nombre_limpio not in {primer_nombre.lower(), nombre_completo.lower()}:
        return None

    # regresamos los datos listos para guardar su sesion
    return {
        "id_empleado": int(fila["id_empleado"]),
        "curp": str(fila["curp"]).strip().upper(),
        "nombre": nombre_completo or primer_nombre,
        "rol": str(fila["rol"]).strip().lower(),
    }


def _armar_tupla(partes: list) -> str | None:
    # junta varios textos en formato compuesto para postgresql
    limpios=[]
    hay_dato=False
    for parte in partes:
        if parte is None or pd.isna(parte):
            limpios.append("")
        else:
            texto=str(parte).strip()
            if texto!="":
                hay_dato=True
            texto=texto.replace("\\","\\\\").replace('"','\\"')
            if any(simbolo in texto for simbolo in [",","(",")",'"'," "]):
                texto=f'"{texto}"'
            limpios.append(texto)
    if not hay_dato:
        return None
    return f"({','.join(limpios)})"


def _columnas_tabla(conexion,tabla: str) -> dict:
    # consulta los nombres y tipos de columnas de una tabla en postgres
    filas=conexion.execute(
        text("""
            SELECT column_name, udt_name
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = :tabla
            ORDER BY ordinal_position;
        """),
        {"tabla":tabla},
    ).fetchall()
    return {fila[0]:fila[1] for fila in filas}


def cargar_datos_csv(motor,ruta: str):
    # carga el csv en las tablas de postgres y ejecuta el script de mongo
    archivo=Path(ruta)
    if not archivo.exists():
        archivo_alterno=Path("..")/ruta
        if archivo_alterno.exists():
            archivo=archivo_alterno
        else:
            return False,f"No se encontró el archivo CSV en: {ruta}"

    try:
        tabla=pd.read_csv(archivo,encoding="utf-8-sig")
    except UnicodeDecodeError:
        tabla=pd.read_csv(archivo,encoding="latin-1")
    if tabla.empty:
        return False,"El archivo CSV está vacío."

    # convertimos a numeros enteros y decimales las columnas necesarias
    for columna in ["id_empleado","id_item","cantidad","stock_unidades","vaso_oz","porcion_gramos"]:
        if columna in tabla.columns:
            tabla[columna]=pd.to_numeric(tabla[columna],errors="coerce")

    for columna in ["precio_base","temp_servido_c","precio_base_unitario","costo_extras_unitario","subtotal_base","subtotal_extras","subtotal_linea","salario"]:
        if columna in tabla.columns:
            tabla[columna]=pd.to_numeric(tabla[columna],errors="coerce")

    for columna in ["curp","id_supervisor","id_mongo","folio"]:
        if columna in tabla.columns:
            tabla[columna]=tabla[columna].apply(lambda valor:str(valor).strip() if pd.notna(valor) and str(valor).strip()!="" else None)

    menus={
        "bebidas_calientes":"id_bebida_caliente",
        "bebidas_frias":"id_bebida_fria",
        "reposteria":"id_reposteria",
    }

    with motor.begin() as conexion:
        # 1. insertamos personas y empleados ordenando primero a los supervisores
        for nombre_tabla,llave in [("persona","curp"),("empleados","id_empleado")]:
            columnas=_columnas_tabla(conexion,nombre_tabla)
            if columnas and llave in tabla.columns:
                subtabla=tabla.dropna(subset=[llave]).drop_duplicates(subset=[llave]).copy()
                if "id_supervisor" in subtabla.columns:
                    subtabla["_orden"]=subtabla["id_supervisor"].apply(lambda valor:0 if pd.isna(valor) or str(valor).strip()=="" else 1)
                    subtabla=subtabla.sort_values(by=["_orden","curp"]).drop(columns=["_orden"])

                for _,fila in subtabla.iterrows():
                    datos={}
                    for col,tipo in columnas.items():
                        if tipo in {"tipo_nombre","nom_persona"} or col=="nombre":
                            valor=_armar_tupla([fila.get("primer_nombre"),fila.get("apellidop"),fila.get("apellidom")])
                            if valor is not None:
                                datos[col]=valor
                        elif tipo in {"tipo_direccion","dir_postal"} or col=="direccion":
                            valor=_armar_tupla([fila.get("calle"),fila.get("numero"),fila.get("colonia"),fila.get("ciudad")])
                            if valor is not None:
                                datos[col]=valor
                        elif col in tabla.columns and pd.notna(fila[col]):
                            valor=fila[col]
                            if col=="id_empleado":
                                valor=int(valor)
                            elif col=="activo":
                                valor=bool(valor)
                            elif hasattr(valor,"item"):
                                valor=valor.item()
                            datos[col]=valor
                    if "activo" in columnas and "activo" not in datos:
                        datos["activo"]=True
                    if datos:
                        campos=", ".join(datos.keys())
                        valores=", ".join(f":{clave}" for clave in datos.keys())
                        conexion.execute(text(f"INSERT INTO public.{nombre_tabla} ({campos}) VALUES ({valores}) ON CONFLICT DO NOTHING;"),datos)

        # 2. insertamos productos en bebidas calientes, bebidas frias y reposteria
        if "tabla_producto" in tabla.columns and "id_item" in tabla.columns:
            for tabla_menu,llave_menu in menus.items():
                columnas=_columnas_tabla(conexion,tabla_menu)
                if not columnas:
                    continue
                grupo=tabla[tabla["tabla_producto"].astype(str).str.strip()==tabla_menu].dropna(subset=["id_item"]).drop_duplicates(subset=["id_item"])
                for _,fila in grupo.iterrows():
                    datos={}
                    for col in columnas:
                        if col==llave_menu:
                            datos[col]=int(fila["id_item"])
                        elif col=="nombre" and "nombre_producto" in tabla.columns and pd.notna(fila["nombre_producto"]):
                            datos[col]=str(fila["nombre_producto"])
                        elif col in tabla.columns and pd.notna(fila[col]):
                            valor=fila[col]
                            datos[col]=valor.item() if hasattr(valor,"item") else valor
                    if llave_menu in datos:
                        campos=", ".join(datos.keys())
                        valores=", ".join(f":{clave}" for clave in datos.keys())
                        conexion.execute(text(f"INSERT INTO public.{tabla_menu} ({campos}) VALUES ({valores}) ON CONFLICT DO NOTHING;"),datos)

        # 3. cargamos pedidos y detalle_pedido limpios
        col_pedidos=_columnas_tabla(conexion,"pedidos")
        col_detalle=_columnas_tabla(conexion,"detalle_pedido")
        if not col_detalle:
            return True,"Empleados y productos cargados."

        conexion.execute(text("TRUNCATE TABLE public.detalle_pedido RESTART IDENTITY CASCADE;"))
        if col_pedidos:
            conexion.execute(text("TRUNCATE TABLE public.pedidos RESTART IDENTITY CASCADE;"))

        mapa_folios={}
        if col_pedidos and "folio" in tabla.columns:
            campos_ped=[col for col in col_pedidos if col in tabla.columns and col!="id_pedido"]
            sub_ped=tabla[campos_ped].dropna(subset=["folio"]).drop_duplicates(subset=["folio"])
            for _,fila in sub_ped.iterrows():
                datos={}
                for col in campos_ped:
                    if pd.notna(fila[col]):
                        valor=int(fila[col]) if col=="id_empleado" else fila[col]
                        datos[col]=valor.item() if hasattr(valor,"item") else valor
                res=conexion.execute(
                    text(f"INSERT INTO public.pedidos ({', '.join(datos.keys())}) VALUES ({', '.join(f':{clave}' for clave in datos.keys())}) RETURNING id_pedido;"),
                    datos,
                )
                mapa_folios[str(fila["folio"])]=res.scalar_one()

        renglones=0
        for _,fila in tabla.iterrows():
            datos={}
            for col in col_detalle:
                if col=="id_detalle":
                    continue
                if col=="id_pedido" and mapa_folios and "folio" in tabla.columns:
                    folio_texto=str(fila["folio"]) if pd.notna(fila["folio"]) else None
                    if folio_texto in mapa_folios:
                        datos["id_pedido"]=mapa_folios[folio_texto]
                elif col in tabla.columns and pd.notna(fila[col]):
                    valor=fila[col]
                    if col in {"id_item","cantidad"}:
                        valor=int(valor)
                    datos[col]=valor.item() if hasattr(valor,"item") else valor
            if datos:
                conexion.execute(
                    text(f"INSERT INTO public.detalle_pedido ({', '.join(datos.keys())}) VALUES ({', '.join(f':{clave}' for clave in datos.keys())});"),
                    datos,
                )
                renglones+=1

        # 4. actualizamos secuencias serial para que no choquen al agregar registros nuevos
        conexion.execute(text("SELECT setval(pg_get_serial_sequence('public.empleados', 'id_empleado'), COALESCE((SELECT MAX(id_empleado) FROM public.empleados), 1));"))
        conexion.execute(text("SELECT setval(pg_get_serial_sequence('public.bebidas_calientes', 'id_bebida_caliente'), COALESCE((SELECT MAX(id_bebida_caliente) FROM public.bebidas_calientes), 1));"))
        conexion.execute(text("SELECT setval(pg_get_serial_sequence('public.bebidas_frias', 'id_bebida_fria'), COALESCE((SELECT MAX(id_bebida_fria) FROM public.bebidas_frias), 1));"))
        conexion.execute(text("SELECT setval(pg_get_serial_sequence('public.reposteria', 'id_reposteria'), COALESCE((SELECT MAX(id_reposteria) FROM public.reposteria), 1));"))

    # 5. ejecutamos tambien tu script data/cargar_mongo.py para sincronizar mongodb
    script_mongo=Path(__file__).resolve().parent.parent/"data"/"cargar_mongo.py"
    if script_mongo.exists():
        subprocess.run([sys.executable,str(script_mongo)],check=True)

    return True,f"Carga lista: {len(mapa_folios)} pedidos y {renglones} líneas en PostgreSQL + MongoDB actualizado."


def aplicar_estilo():
    # colores y estilo visual para que la pantalla de entrada parezca cafeteria
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #fdf8f3 0%, #f3e5d8 100%);
        }
        header[data-testid="stHeader"] {
            background: transparent;
        }
        .caja-titulo {
            text-align: center;
            padding: 1rem 0 0.5rem 0;
        }
        .caja-titulo h1 {
            color: #3e2723;
            font-size: 2.3rem;
            font-weight: 800;
            margin-bottom: 0.2rem;
        }
        .caja-titulo p {
            color: #795548;
            font-size: 1.05rem;
            margin-top: 0;
        }
        div[data-testid="stForm"] {
            background-color: #ffffff;
            padding: 2rem 2rem 1.8rem 2rem;
            border-radius: 18px;
            border: 1px solid #e6d5c3;
            box-shadow: 0 12px 28px rgba(62, 39, 35, 0.10);
        }
        div[data-testid="stForm"] label p {
            color: #4e342e !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
        }
        div[data-testid="stForm"] input {
            background-color: #faf6f2 !important;
            border: 1px solid #d7ccc8 !important;
            border-radius: 10px !important;
            color: #3e2723 !important;
        }
        div[data-testid="stForm"] input:focus {
            border-color: #6f4e37 !important;
            box-shadow: 0 0 0 2px rgba(111, 78, 55, 0.2) !important;
        }
        div[data-testid="stFormSubmitButton"] button,
        div[data-testid="stButton"] button {
            background-color: #6f4e37 !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.65rem 1rem !important;
            font-weight: 700 !important;
            font-size: 1rem !important;
            margin-top: 0.4rem;
            transition: all 0.2s ease;
        }
        div[data-testid="stFormSubmitButton"] button:hover,
        div[data-testid="stButton"] button:hover {
            background-color: #4e342e !important;
            transform: translateY(-1px);
        }
        .aviso-login {
            background-color: #f5ebe0;
            border-left: 4px solid #8d6e63;
            color: #4e342e;
            padding: 0.85rem 1rem;
            border-radius: 10px;
            font-size: 0.92rem;
            margin-bottom: 1.2rem;
        }
        .caja-ruta-csv {
            background-color: #ffffff;
            border: 1px solid #d7ccc8;
            border-radius: 10px;
            padding: 0.65rem 1rem;
            color: #3e2723;
            font-family: monospace;
            font-size: 0.95rem;
            margin-top: 0.3rem;
            margin-bottom: 0.6rem;
        }
        .etiqueta-csv {
            color: #4e342e;
            font-weight: 600;
            font-size: 0.95rem;
            margin-top: 0.8rem;
        }
        </style>
    """,unsafe_allow_html=True)


def iniciar():
    # encendemos la conexion minima de login y revisamos si ya hay alguien dentro
    motor_login = obtener_motor("login")

    if "usuario_logueado" not in st.session_state:
        st.session_state.usuario_logueado = None

    # si la persona ya entro la mandamos directo al panel con los privilegios de su rol
    if st.session_state.usuario_logueado is not None:
        rol_actual = st.session_state.usuario_logueado.get("rol", "cajero")
        motor_sesion = obtener_motor(rol_actual)
        mostrar_panel_cafeteria(motor_sesion, st.session_state.usuario_logueado)
        return

    # aplicamos los colores y diseno de la portada
    aplicar_estilo()

    # encabezado centrado con el nombre del negocio
    st.markdown("""
        <div class="caja-titulo">
            <h1>☕ AROMITZ CAFETERÍA</h1>
            <p>Sistema de Gestión, Pedidos y Cobro en Barra</p>
        </div>
    """, unsafe_allow_html=True)

    # centramos el cuadro de acceso en medio de la pantalla
    _, centro, _ = st.columns([1.1, 1.3, 1.1])
    with centro:
        # cuadro de ayuda arriba de los campos
        st.markdown("""
            <div class="aviso-login">
                <b>Bienvenido de nuevo.</b><br>
                Escribe tu <b>CURP</b> y tu <b>primer nombre</b> (o nombre completo) para abrir tu turno.
            </div>
        """, unsafe_allow_html=True)

        # formulario con las cajas de texto y el boton principal para entrar
        with st.form("form_login_cafeteria"):
            curp = st.text_input("CURP del empleado", max_chars=18, placeholder="Ej. GORV960923MVZMY02")
            nombre = st.text_input("Nombre", placeholder="Ej. Valeria o Valeria Gomez Reyes")
            entrar = st.form_submit_button("Abrir turno e ingresar", type="primary", use_container_width=True)

        # revisamos los datos cuando presionan el boton de ingresar
        if entrar:
            try:
                empleado = validar_acceso(motor_login, curp, nombre)
                if empleado:
                    st.session_state.usuario_logueado = empleado
                    st.rerun()
                else:
                    st.error("Los datos no coinciden o el empleado está dado de baja.")
            except Exception as error:
                st.error(f"No se pudo conectar con la base de datos: {limpiar_error(error)}")

        st.markdown("---")

        # bloque directo para cargar el csv a postgres y mongodb antes de entrar
        ruta = "data/dataset_cafeteria.csv"
        if not os.path.exists(ruta) and os.path.exists(os.path.join("..", ruta)):
            ruta = os.path.join("..", ruta)

        st.markdown("""
            <div class="etiqueta-csv">CSV:</div>
            <div class="caja-ruta-csv">data/dataset_cafeteria.csv</div>
        """, unsafe_allow_html=True)

        # boton para poblar tablas reales y mongodb desde el archivo de la carpeta
        if st.button("Cargar CSV", use_container_width=True, key="btn_cargar_csv_login"):
            try:
                listo, mensaje = cargar_datos_csv(obtener_motor("gerente"), ruta)
                if listo:
                    st.cache_data.clear()
                    st.success(mensaje)
                else:
                    st.warning(mensaje)
            except Exception as error:
                st.error(f"Error al cargar el CSV: {limpiar_error(error)}")


if __name__ == "__main__":
    iniciar()