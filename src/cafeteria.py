from datetime import datetime
from pathlib import Path
import uuid
import pandas as pd
import plotly.express as px
from pymongo import MongoClient
from sqlalchemy import text
import streamlit as st

RUTA_LOGO=Path(__file__).resolve().parent.parent/"data"/"logo.jpeg"

ESTILO_CAFE="""
<style>
.stApp {
    background-color: #FAF7F5;
    color: #2C1E1A;
}

[data-testid="stSidebar"] {
    background-color: #EFEBE9;
    border-right: 1px solid #D7CCC8;
}

[data-testid="stSidebar"] [data-testid="stImage"] img {
    border-radius: 14px;
    border: 2px solid #D7CCC8;
    padding: 4px;
    background-color: #FFFDFB;
}

.tarjeta-sesion {
    background-color: #FFFDFB;
    border: 1px solid #D7CCC8;
    border-radius: 12px;
    padding: 14px 16px;
    margin-top: 8px;
    margin-bottom: 12px;
}

.badge-rol {
    display: inline-block;
    background-color: #5D4037;
    color: #FFFDFB;
    font-size: 12px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
    margin-bottom: 8px;
    text-transform: uppercase;
}

.dato-item {
    font-size: 13px;
    color: #4E342E;
    margin: 4px 0;
}

h1, h2, h3, h4 {
    color: #3E2723 !important;
    font-weight: 600;
}

.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background-color: #5D4037;
    color: #FFFDFB;
    border: 1px solid #4E342E;
    border-radius: 8px;
}

.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover {
    background-color: #3E2723;
    border-color: #3E2723;
}

.stButton > button[kind="secondary"] {
    background-color: #FFFDFB;
    color: #4E342E;
    border: 1px solid #BCAAA4;
    border-radius: 8px;
}

[data-testid="stMetric"] {
    background-color: #FFFDFB;
    border: 1px solid #E6DDD8;
    border-radius: 10px;
    padding: 12px 16px;
}

.stTabs [data-baseweb="tab"] {
    color: #5D4037;
}

.stTabs [aria-selected="true"] {
    color: #3E2723 !important;
    border-bottom-color: #5D4037 !important;
}
</style>
"""

def error_pg(exc:Exception)->str:
    # obtiene el mensaje principal de error desde postgresql
    orig=getattr(exc,"orig",None)
    if orig is not None:
        pgerror=getattr(orig,"pgerror",None)
        if isinstance(pgerror,bytes):
            return pgerror.decode("utf-8",errors="replace").strip()
        if isinstance(pgerror,str) and pgerror.strip():
            return pgerror.strip()
        return str(orig).strip()
    return str(exc).strip()

def mongo_col():
    # conecta a mongodb y regresa cliente y coleccion de extras
    uri="mongodb://localhost:27017/"
    bd="cafeteria_bd"
    col="extras_pedidos"
    try:
        cfg=st.secrets.get("mongodb",{})
        uri=cfg.get("uri",uri)
        bd=cfg.get("database",bd)
        col=cfg.get("collection",col)
    except Exception:
        pass

    cliente=MongoClient(uri,serverSelectionTimeoutMS=2500)
    cliente.admin.command("ping")
    return cliente,cliente[bd][col]


def _catalogo(engine,menu:str)->pd.DataFrame:
    # consulta los productos del menu elegido
    consultas={
        "bebida_caliente":"""
            SELECT id_bebida_caliente AS id_item, clave, nombre, precio_base, stock_unidades
            FROM public.bebidas_calientes
            ORDER BY id_bebida_caliente;
        """,
        "bebida_fria":"""
            SELECT id_bebida_fria AS id_item, clave, nombre, precio_base, stock_unidades
            FROM public.bebidas_frias
            ORDER BY id_bebida_fria;
        """,
        "reposteria":"""
            SELECT id_reposteria AS id_item, clave, nombre, precio_base, stock_unidades
            FROM public.reposteria
            ORDER BY id_reposteria;
        """,
    }
    with engine.connect() as conn:
        return pd.read_sql(text(consultas[menu]),conn)


def _folio()->str:
    # arma un folio unico para el ticket
    return f"TKT-{datetime.now().strftime('%y%m%d%H%M')}-{uuid.uuid4().hex[:4].upper()}"


def _ticket(datos:dict)->str:
    # arma el ticket en texto plano
    lineas=""
    if datos["extras"]:
        for ex in datos["extras"]:
            lineas+=f"  + {ex['nombre']:<22} ${ex['precio']:>6.2f}\n"
    else:
        lineas="  (Sin extras)\n"

    notas=datos.get("notas") or "Ninguna"
    return (
        "========================================\n"
        "        CAFETERÍA AROMITZ - TICKET      \n"
        "========================================\n"
        f"Folio:     {datos['folio']}\n"
        f"Fecha:     {datos['fecha']}\n"
        f"Atendió:   {datos['empleado']} (ID {datos['id_empleado']})\n"
        "----------------------------------------\n"
        f"Producto:  {datos['producto']}\n"
        f"Menú:      {datos['menu']}\n"
        f"Cantidad:  {datos['cantidad']} x ${datos['precio']:.2f}\n"
        "Extras:\n"
        f"{lineas}"
        f"Notas:     {notas}\n"
        "----------------------------------------\n"
        f"Base:      ${datos['base']:>8.2f}\n"
        f"Extras:    ${datos['extra_total']:>8.2f}\n"
        f"TOTAL:     ${datos['total']:>8.2f}\n"
        f"Mongo ID:  {datos['id_mongo'] or 'N/A'}\n"
        "========================================\n"
    )


def _cobrar(engine,usuario:dict,menu:str,item:pd.Series,cantidad:int,extras:list[dict],notas:str)->dict:
    # guarda extras en mongodb y llama al procedimiento sp_registrar_pedido_cafe en postgresql
    folio=_folio()
    fecha=datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    extra_unit=round(sum(float(x["precio"]) for x in extras),2)
    precio=float(item["precio_base"])
    id_item=int(item["id_item"])

    id_mongo=None
    cliente=None
    try:
        if extras or (notas and notas.strip()):
            cliente,col=mongo_col()
            id_mongo=f"ext_{uuid.uuid4().hex[:8]}"
            col.insert_one({
                "id_mongo":id_mongo,
                "folio":folio,
                "fecha_hora":fecha,
                "id_empleado":usuario["id_empleado"],
                "tipo_menu":menu,
                "id_item":id_item,
                "nombre_producto":str(item["nombre"]),
                "extras_detalle":extras,
                "notas_extra":notas.strip(),
                "estado":"activo",
            })

        with engine.begin() as conn:
            conn.execute(
                text("""
                    CALL public.sp_registrar_pedido_cafe(
                        :p_id_empleado,
                        :p_folio,
                        :p_tipo_menu,
                        :p_id_item,
                        :p_cantidad,
                        :p_costo_extras_unitario,
                        :p_id_mongo
                    );
                """),
                {
                    "p_id_empleado":usuario["id_empleado"],
                    "p_folio":folio,
                    "p_tipo_menu":menu,
                    "p_id_item":id_item,
                    "p_cantidad":int(cantidad),
                    "p_costo_extras_unitario":extra_unit,
                    "p_id_mongo":id_mongo,
                },
            )
    except Exception:
        if id_mongo and cliente is not None:
            try:
                cliente["cafeteria_bd"]["extras_pedidos"].delete_one({"id_mongo":id_mongo})
            except Exception:
                pass
        raise
    finally:
        if cliente is not None:
            cliente.close()

    base=round(precio*cantidad,2)
    extra_total=round(extra_unit*cantidad,2)
    return {
        "folio":folio,
        "fecha":fecha,
        "empleado":usuario["nombre"],
        "id_empleado":usuario["id_empleado"],
        "producto":str(item["nombre"]),
        "menu":menu,
        "cantidad":cantidad,
        "precio":precio,
        "extras":extras,
        "notas":notas.strip(),
        "base":base,
        "extra_total":extra_total,
        "total":round(base+extra_total,2),
        "id_mongo":id_mongo,
    }


def _compuesto(partes:list)->str|None:
    # arma una tupla compuesta para postgresql
    limpios=[]
    hay_dato=False
    for p in partes:
        if p is None or pd.isna(p):
            limpios.append("")
        else:
            s=str(p).strip()
            if s!="":
                hay_dato=True
            s=s.replace("\\","\\\\").replace('"', '\\"')
            if any(ch in s for ch in [",","(",")",'"'," "]):
                s=f'"{s}"'
            limpios.append(s)
    if not hay_dato:
        return None
    return f"({','.join(limpios)})"


def _vista_orden(engine,usuario:dict):
    # muestra la vista para armar ordenes, elegir extras y sacar ticket
    st.subheader("Ordenar en Barra")

    extras_menu={
        "Shot espresso (+$8)":{"nombre":"Shot extra espresso","precio":8.0},
        "Jarabe vainilla (+$8)":{"nombre":"Jarabe vainilla","precio":8.0},
        "Jarabe caramelo (+$8)":{"nombre":"Jarabe caramelo","precio":8.0},
        "Leche almendra (+$6)":{"nombre":"Leche de almendra","precio":6.0},
        "Leche deslactosada (+$5)":{"nombre":"Leche deslactosada","precio":5.0},
        "Crema batida (+$7)":{"nombre":"Crema batida","precio":7.0},
    }

    col1,col2=st.columns([1,2])
    with col1:
        menu=st.selectbox(
            "Menú:",
            options=["bebida_caliente","bebida_fria","reposteria"],
            format_func=lambda m:{
                "bebida_caliente":"cafeCaliente",
                "bebida_fria":"cafeFrio",
                "reposteria":"reposteria",
            }[m],
        )

    df_menu=_catalogo(engine,menu)
    if df_menu.empty:
        st.warning("No hay productos en este menú.")
        return

    ids=df_menu["id_item"].tolist()
    mapa=df_menu.set_index("id_item").to_dict("index")

    with col2:
        id_item=st.selectbox(
            "Producto:",
            options=ids,
            format_func=lambda i:f"{mapa[i]['clave']} · {mapa[i]['nombre']} (${mapa[i]['precio_base']:.2f} · Stock: {mapa[i]['stock_unidades']})",
        )

    item=df_menu[df_menu["id_item"]==id_item].iloc[0]
    stock=int(item["stock_unidades"])
    precio=float(item["precio_base"])

    with st.form("orden_form"):
        f1,f2=st.columns(2)
        with f1:
            cantidad=st.number_input("Cantidad:",min_value=1,max_value=max(1,stock),value=1,disabled=(stock<=0))
            extras_sel=st.multiselect("Extras:",options=list(extras_menu.keys()))
        with f2:
            notas=st.text_input("Notas:",placeholder="Ej. Sin azúcar, caliente")
            extra_unit=sum(extras_menu[k]["precio"] for k in extras_sel)
            total=(precio+extra_unit)*cantidad
            st.metric("Total",f"${total:,.2f}")

        cobrar=st.form_submit_button("Cobrar y Emitir Ticket",type="primary",use_container_width=True,disabled=(stock<=0))

    if cobrar:
        try:
            extras=[extras_menu[k] for k in extras_sel]
            res=_cobrar(engine,usuario,menu,item,int(cantidad),extras,notas)
            st.session_state["ticket"]=_ticket(res)
            st.success(f"Orden cobrada · Folio {res['folio']}")
        except Exception as e:
            st.error(f"Error al cobrar: {error_pg(e)}")

    if st.session_state.get("ticket"):
        st.markdown("#### Ticket")
        st.code(st.session_state["ticket"],language="text")
        st.download_button(
            "Descargar ticket (.txt)",
            data=st.session_state["ticket"].encode("utf-8"),
            file_name="ticket_cafeteria.txt",
            mime="text/plain",
        )


def _vista_ventas(engine):
    # muestra metricas, tabla y graficas de ventas para gerencia
    st.subheader("Ventas e Ingresos")

    filtro=st.selectbox("Menú:",options=["Todos","bebida_caliente","bebida_fria","reposteria"])

    with engine.connect() as conn:
        df=pd.read_sql(
            text("""
                SELECT
                    d.id_detalle,
                    p.id_pedido,
                    p.folio,
                    p.fecha_hora,
                    (e.nombre).primer_nombre || ' ' || (e.nombre).apellidop AS empleado,
                    d.tipo_menu AS menu,
                    COALESCE(bc.nombre, bf.nombre, rp.nombre, 'Ítem #' || d.id_item) AS producto,
                    d.cantidad,
                    d.subtotal_base,
                    d.subtotal_extras,
                    d.subtotal_linea,
                    d.id_mongo
                FROM public.detalle_pedido d
                JOIN public.pedidos p ON d.id_pedido = p.id_pedido
                JOIN public.empleados e ON p.id_empleado = e.id_empleado
                LEFT JOIN public.bebidas_calientes bc ON d.tipo_menu = 'bebida_caliente' AND d.id_item = bc.id_bebida_caliente
                LEFT JOIN public.bebidas_frias bf ON d.tipo_menu = 'bebida_fria' AND d.id_item = bf.id_bebida_fria
                LEFT JOIN public.reposteria rp ON d.tipo_menu = 'reposteria' AND d.id_item = rp.id_reposteria
                ORDER BY p.fecha_hora DESC, d.id_detalle DESC;
            """),
            conn,
        )

    if not df.empty and filtro!="Todos":
        df=df[df["menu"]==filtro]

    m1,m2,m3=st.columns(3)
    m1.metric("Tickets",f"{df['id_pedido'].nunique() if not df.empty else 0}")
    m2.metric("Extras",f"${df['subtotal_extras'].sum() if not df.empty else 0:,.2f}")
    m3.metric("Ingresos",f"${df['subtotal_linea'].sum() if not df.empty else 0:,.2f}")

    if df.empty:
        st.info("Sin registros de ventas.")
        return

    st.dataframe(df,use_container_width=True,hide_index=True)

    g1,g2=st.columns(2)
    with g1:
        df_prod=df.groupby("producto",as_index=False)["subtotal_linea"].sum().sort_values("subtotal_linea",ascending=False)
        st.plotly_chart(px.bar(df_prod,x="producto",y="subtotal_linea",title="Ingresos por producto"),use_container_width=True)
    with g2:
        df_menu=df.groupby("menu",as_index=False)["subtotal_linea"].sum()
        st.plotly_chart(px.pie(df_menu,names="menu",values="subtotal_linea",title="Ingresos por menú",hole=0.4),use_container_width=True)


def _vista_empleados(engine,usuario:dict):
    # muestra la tabla de empleados y pestanas para alta, edicion y baja
    st.subheader("Empleados")

    with engine.connect() as conn:
        df_emp=pd.read_sql(
            text("""
                SELECT
                    id_empleado,
                    curp,
                    (nombre).primer_nombre AS primer_nombre,
                    (nombre).apellidop AS apellidop,
                    (nombre).apellidom AS apellidom,
                    (direccion).calle AS calle,
                    (direccion).numero AS numero,
                    (direccion).colonia AS colonia,
                    (direccion).ciudad AS ciudad,
                    rol,
                    salario,
                    id_supervisor,
                    activo
                FROM public.empleados
                ORDER BY id_empleado;
            """),
            conn,
        )

    st.dataframe(df_emp,use_container_width=True,hide_index=True)

    t_alta,t_editar,t_baja=st.tabs(["Agregar","Actualizar","Baja / Eliminar"])

    with t_alta:
        with st.form("alta_emp",clear_on_submit=True):
            c1,c2,c3=st.columns(3)
            curp=c1.text_input("CURP *",max_chars=18)
            nombre=c2.text_input("Nombre *")
            apellidop=c3.text_input("Apellido paterno *")

            c4,c5,c6=st.columns(3)
            apellidom=c4.text_input("Apellido materno")
            rol=c5.selectbox("Rol *",options=["cajero","barista","gerente"])
            salario=c6.number_input("Salario *",min_value=0.0,value=12000.0,step=500.0)

            c7,c8,c9,c10=st.columns(4)
            calle=c7.text_input("Calle")
            numero=c8.text_input("Número")
            colonia=c9.text_input("Colonia")
            ciudad=c10.text_input("Ciudad")

            sup=st.selectbox("Supervisor:",options=[""]+df_emp["curp"].dropna().tolist())
            guardar=st.form_submit_button("Guardar",type="primary")

        if guardar:
            if not curp.strip() or not nombre.strip() or not apellidop.strip():
                st.warning("Completa CURP, nombre y apellido paterno.")
            else:
                try:
                    nom_c=_compuesto([nombre,apellidop,apellidom])
                    dir_c=_compuesto([calle,numero,colonia,ciudad])
                    sup_val=sup.strip().upper() if sup.strip() else None
                    with engine.begin() as conn:
                        conn.execute(
                            text("INSERT INTO public.persona (curp, nombre, direccion) VALUES (:curp, :nom, :dir) ON CONFLICT (curp) DO NOTHING;"),
                            {"curp":curp.strip().upper(),"nom":nom_c,"dir":dir_c},
                        )
                        conn.execute(
                            text("""
                                INSERT INTO public.empleados (curp, nombre, direccion, rol, salario, id_supervisor, activo)
                                VALUES (:curp, :nom, :dir, :rol, :sal, :sup, true);
                            """),
                            {"curp":curp.strip().upper(),"nom":nom_c,"dir":dir_c,"rol":rol,"sal":float(salario),"sup":sup_val},
                        )
                    st.success("Empleado agregado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al agregar: {error_pg(e)}")

    with t_editar:
        if df_emp.empty:
            st.info("No hay empleados.")
        else:
            ids=df_emp["id_empleado"].tolist()
            mapa=df_emp.set_index("id_empleado").to_dict("index")
            id_sel=st.selectbox("Empleado:",options=ids,format_func=lambda i:f"{i} · {mapa[i]['primer_nombre']} {mapa[i]['apellidop']} ({mapa[i]['rol']})")
            emp=mapa[id_sel]

            with st.form("editar_emp"):
                e1,e2,e3=st.columns(3)
                n1=e1.text_input("Nombre",value=emp["primer_nombre"] or "")
                n2=e2.text_input("Apellido paterno",value=emp["apellidop"] or "")
                n3=e3.text_input("Apellido materno",value=emp["apellidom"] or "")

                e4,e5,e6=st.columns(3)
                roles=["cajero","barista","gerente"]
                r_sel=e4.selectbox("Rol",options=roles,index=roles.index(emp["rol"]))
                sal_sel=e5.number_input("Salario",min_value=0.0,value=float(emp["salario"]),step=500.0)
                act_sel=e6.checkbox("Activo",value=bool(emp["activo"]))

                actualizar=st.form_submit_button("Actualizar",type="primary")

            if actualizar:
                try:
                    with engine.begin() as conn:
                        conn.execute(
                            text("""
                                UPDATE public.empleados
                                SET nombre = :nom, rol = :rol, salario = :sal, activo = :act
                                WHERE id_empleado = :id;
                            """),
                            {"nom":_compuesto([n1,n2,n3]),"rol":r_sel,"sal":float(sal_sel),"act":bool(act_sel),"id":int(id_sel)},
                        )
                    st.success("Empleado actualizado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al actualizar: {error_pg(e)}")

    with t_baja:
        ids_baja=[i for i in df_emp["id_empleado"].tolist() if int(i)!=int(usuario["id_empleado"])]
        if not ids_baja:
            st.info("No hay otros empleados para dar de baja.")
        else:
            mapa=df_emp.set_index("id_empleado").to_dict("index")
            id_del=st.selectbox("Selecciona empleado:",options=ids_baja,format_func=lambda i:f"{i} · {mapa[i]['primer_nombre']} {mapa[i]['apellidop']} ({mapa[i]['curp']})")
            b1,b2=st.columns(2)
            with b1:
                if st.button("Desactivar",use_container_width=True):
                    try:
                        with engine.begin() as conn:
                            conn.execute(text("UPDATE public.empleados SET activo = false WHERE id_empleado = :id;"),{"id":int(id_del)})
                        st.success("Empleado desactivado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al desactivar: {error_pg(e)}")
            with b2:
                if st.button("Eliminar",type="primary",use_container_width=True):
                    try:
                        curp_del=mapa[id_del]["curp"]
                        with engine.begin() as conn:
                            conn.execute(text("DELETE FROM public.empleados WHERE id_empleado = :id;"),{"id":int(id_del)})
                            conn.execute(text("DELETE FROM public.persona WHERE curp = :curp;"),{"curp":curp_del})
                        st.success("Empleado eliminado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"No se pudo eliminar: {error_pg(e)}")


def mostrar_panel_cafeteria(engine,usuario:dict):
    # dibuja la barra lateral y las vistas de cafeteria aromitz segun el rol
    st.markdown(ESTILO_CAFE,unsafe_allow_html=True)
    rol=usuario["rol"]
    fecha_hoy=datetime.now().strftime("%d/%m/%Y")

    with st.sidebar:
        if RUTA_LOGO.exists():
            _,col_img,_=st.columns([0.5,9,0.5])
            with col_img:
                st.image(str(RUTA_LOGO),width=190)

        st.markdown(
            f"""
            <div class="tarjeta-sesion">
                <div class="badge-rol">{rol}</div>
                <div style="font-size:16px;font-weight:700;color:#3E2723;margin-bottom:6px;">
                    {usuario['nombre']}
                </div>
                <div class="dato-item"><strong>CURP:</strong> {usuario['curp']}</div>
                <div class="dato-item"><strong>ID Empleado:</strong> #{usuario['id_empleado']}</div>
                <div class="dato-item"><strong>Fecha:</strong> {fecha_hoy}</div>
                <div class="dato-item"><strong>Turno:</strong> Activo</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("#### Acceso y Menús")
        st.caption("• Cafe Caliente · Cafe Frio · reposteria")
        st.caption("• Extras vinculados a MongoDB")
        if rol=="gerente":
            st.caption("• Reportes de ingresos y CRUD personal")
        else:
            st.caption("• Cobro en barra y emisión de ticket")

        st.markdown("---")
        if st.button("Cerrar sesión",use_container_width=True):
            st.session_state.usuario_logueado=None
            st.session_state.pop("ticket",None)
            st.rerun()

    st.title("Cafetería Aromitz")
    st.caption(f"{usuario['nombre']} · {rol}")

    if rol=="gerente":
        t_ventas,t_emp,t_orden=st.tabs(["Ventas e Ingresos","Empleados","Ordenar"])
        with t_ventas:
            _vista_ventas(engine)
        with t_emp:
            _vista_empleados(engine,usuario)
        with t_orden:
            _vista_orden(engine,usuario)
    else:
        _vista_orden(engine,usuario)