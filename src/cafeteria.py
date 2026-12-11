import base64
from datetime import datetime
from io import StringIO
import json
from pathlib import Path
import re
import uuid
import pandas as pd
import plotly.express as px
from pymongo import MongoClient
from sqlalchemy import text
import streamlit as st
import streamlit.components.v1 as components

# Rutas principales de la cafeteria
rutaLogo = Path(__file__).resolve().parent.parent / "data" / "logo.jpeg"
carpetaMenuImg = Path(__file__).resolve().parent.parent / "data" / "menu"
rutaCsv = Path(__file__).resolve().parent.parent / "data" / "dataset_cafeteria.csv"

# Colores y estilos visuales de la pantalla
estiloCafe = """
<style>
.stApp {
    background: radial-gradient(circle at top right, #FBF7F2 0%, #F4ECE2 65%, #EDE2D4 100%);
    color: #2C1E1A;
}

[data-testid="stSidebar"] {
    background-color: #EFE8DF;
    border-right: 1px solid #DDD0C0;
}

[data-testid="stSidebar"] [data-testid="stImage"] img {
    border-radius: 14px;
    border: 2px solid #D8CBB8;
    padding: 4px;
    background-color: #FFFDFB;
}

.tarjeta-sesion {
    background-color: #FFFDFB;
    border: 1px solid #DFD3C3;
    border-radius: 14px;
    padding: 14px 16px;
    margin-top: 8px;
    margin-bottom: 12px;
    box-shadow: 0 4px 14px rgba(62, 39, 35, 0.04);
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

.card-prod-meta {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 14px;
    padding: 10px 12px;
    margin-top: 8px;
    margin-bottom: 8px;
    box-shadow: 0 3px 10px rgba(62, 39, 35, 0.04);
}

.pill-cat {
    display: inline-block;
    font-size: 11px;
    font-weight: 600;
    color: #5D4037;
    background-color: #F3EAE0;
    padding: 2px 8px;
    border-radius: 999px;
    margin-bottom: 4px;
}

.card-prod-titulo {
    font-size: 15px;
    font-weight: 700;
    color: #3E2723;
    margin: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.card-prod-subfila {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-top: 4px;
}

.card-prod-precio {
    font-size: 15px;
    font-weight: 800;
    color: #5D4037;
    margin: 0;
}

.card-prod-stock {
    font-size: 12px;
    color: #8D6E63;
    margin: 0;
}

.orden-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 8px;
    border-bottom: 1px solid #E5D9C9;
    margin-bottom: 12px;
}

.orden-titulo {
    font-size: 20px;
    font-weight: 800;
    color: #3E2723;
    margin: 0;
}

.orden-badge {
    background-color: #EFE6DA;
    color: #4E342E;
    font-size: 12px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
}

.item-orden-titulo {
    font-size: 15px;
    font-weight: 700;
    color: #2C1E1A;
    margin: 2px 0 0 0;
}

.item-orden-monto {
    font-size: 15px;
    font-weight: 700;
    color: #6D4C41;
}

.item-orden-sub {
    font-size: 12px;
    color: #795548;
    margin: 2px 0 6px 0;
}

.fila-resumen {
    display: flex;
    justify-content: space-between;
    font-size: 14px;
    color: #5D4037;
    margin: 6px 0;
}

[data-testid="stExpander"] {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 10px;
    margin-bottom: 6px;
}

.fila-total {
    display: flex;
    justify-content: space-between;
    font-size: 19px;
    font-weight: 800;
    color: #3E2723;
    border-top: 2px solid #DFD2C2;
    padding-top: 10px;
    margin-top: 10px;
    margin-bottom: 12px;
}

.kpi-card {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 16px;
    padding: 14px 18px;
    display: flex;
    align-items: center;
    gap: 14px;
    box-shadow: 0 3px 10px rgba(62, 39, 35, 0.04);
    margin-bottom: 10px;
}

.kpi-icon {
    width: 44px;
    height: 44px;
    min-width: 44px;
    border-radius: 12px;
    background-color: #EFE5D8;
    color: #5D4037;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    font-weight: 800;
}

.kpi-valor {
    font-size: 23px;
    font-weight: 800;
    color: #3E2723;
    line-height: 1.15;
    margin: 0;
}

.kpi-label {
    font-size: 12px;
    color: #795548;
    margin: 2px 0 0 0;
    font-weight: 600;
}

.ventas-board {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 16px;
    padding: 6px 14px;
    box-shadow: 0 4px 14px rgba(62, 39, 35, 0.04);
    margin-bottom: 14px;
}

.ventas-head-row {
    display: grid;
    grid-template-columns: 1.15fr 1.25fr 1.9fr 0.9fr 0.85fr;
    gap: 10px;
    padding: 10px 8px;
    font-size: 12px;
    font-weight: 700;
    color: #8D6E63;
    border-bottom: 1px solid #EFE5D8;
}

.ventas-data-row {
    display: grid;
    grid-template-columns: 1.15fr 1.25fr 1.9fr 0.9fr 0.85fr;
    gap: 10px;
    align-items: center;
    padding: 11px 8px;
    font-size: 13.5px;
    color: #3E2723;
    border-bottom: 1px solid #F6EFE6;
    border-radius: 10px;
    transition: background-color 0.15s ease;
}

.ventas-data-row:last-child {
    border-bottom: none;
}

.ventas-data-row.activa {
    background-color: #F7EFE6;
    border-left: 3px solid #5D4037;
    padding-left: 10px;
}

.pill-estado-ok {
    display: inline-block;
    background-color: #E8F5E9;
    color: #2E7D32;
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}

.confirm-eliminar-box {
    background-color: #FFF9F2;
    border: 1px solid #E6CCB2;
    border-left: 4px solid #8D4E3A;
    border-radius: 14px;
    padding: 14px 16px;
    margin-top: 10px;
    margin-bottom: 10px;
    box-shadow: 0 3px 10px rgba(93, 64, 55, 0.06);
}

.confirm-eliminar-titulo {
    font-size: 14px;
    font-weight: 800;
    color: #4E2C22;
    margin: 0 0 4px 0;
}

.confirm-eliminar-texto {
    font-size: 12.5px;
    color: #6D4C41;
    margin: 0;
    line-height: 1.45;
}

.editar-panel-header {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 14px;
    padding: 12px 16px;
    margin-top: 12px;
    margin-bottom: 10px;
    box-shadow: 0 3px 10px rgba(62, 39, 35, 0.04);
}

.editar-panel-titulo {
    font-size: 15px;
    font-weight: 800;
    color: #3E2723;
    margin: 0 0 2px 0;
}

.editar-panel-sub {
    font-size: 12px;
    color: #795548;
    margin: 0;
}

.editar-unidad-tag {
    display: inline-block;
    background-color: #F3EAE0;
    border-left: 3px solid #5D4037;
    color: #3E2723;
    font-size: 13px;
    font-weight: 700;
    padding: 5px 10px;
    border-radius: 8px;
    margin-top: 8px;
    margin-bottom: 6px;
}

.detalle-ticket-card {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 4px 14px rgba(62, 39, 35, 0.04);
}

.detalle-folio-big {
    font-size: 24px;
    font-weight: 800;
    color: #3E2723;
    margin: 6px 0 4px 0;
}

.detalle-meta {
    font-size: 12px;
    color: #795548;
    margin-bottom: 12px;
}

.detalle-linea {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    padding: 8px 0;
    border-bottom: 1px solid #F0E6DA;
    font-size: 14px;
}


.detalle-total-fila {
    display: flex;
    justify-content: space-between;
    font-size: 18px;
    font-weight: 800;
    color: #3E2723;
    padding-top: 12px;
    margin-top: 4px;
}

.badge-pagado {
    display: inline-block;
    background-color: #E8F5E9;
    color: #2E7D32;
    font-size: 12px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
}

[data-baseweb="tag"] {
    background-color: #5D4037 !important;
    color: #FFFDFB !important;
    border-radius: 8px !important;
}

[data-baseweb="tag"] span {
    color: #FFFDFB !important;
}

[data-testid="stForm"] {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 3px 12px rgba(62, 39, 35, 0.04);
}

.seccion-form {
    font-size: 14px;
    font-weight: 700;
    color: #6F4E37;
    border-bottom: 1px dashed #DFCBB9;
    padding-bottom: 6px;
    margin-top: 8px;
    margin-bottom: 14px;
}

.tarjeta-kpi {
    background-color: #FFFDFB;
    border: 1px solid #E6D7C9;
    border-top: 4px solid #C87D55;
    border-radius: 16px;
    padding: 16px 20px;
    box-shadow: 0 6px 18px rgba(78, 52, 46, 0.05);
}

.tarjeta-kpi-matcha {
    background-color: #FFFDFB;
    border: 1px solid #E6D7C9;
    border-top: 4px solid #6B8E6E;
    border-radius: 16px;
    padding: 16px 20px;
    box-shadow: 0 6px 18px rgba(78, 52, 46, 0.05);
}

.tarjeta-kpi-titulo {
    font-size: 13px;
    font-weight: 600;
    color: #8D6E63;
    margin-bottom: 6px;
}

.tarjeta-kpi-valor {
    font-size: 28px;
    font-weight: 800;
    color: #3B2820;
}

.tarjeta-destacada {
    background: linear-gradient(135deg, #6F4E37 0%, #A65E3E 100%);
    color: #FFFDFB;
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 10px 24px rgba(111, 78, 55, 0.22);
}

.caja-documento {
    background-color: #FFFDFB;
    border: 1px solid #E2D3C5;
    border-left: 5px solid #C87D55;
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 6px 16px rgba(78, 52, 46, 0.05);
}

.caja-baja {
    background-color: #FFFDFB;
    border: 1px solid #DFCBB9;
    border-top: 4px solid #A65E3E;
    border-radius: 16px;
    padding: 20px 22px;
    box-shadow: 0 6px 16px rgba(78, 52, 46, 0.05);
}

.franja-pizarra {
    background: linear-gradient(135deg, #3E2723 0%, #5D4037 55%, #8D5B4C 100%);
    color: #FFFDFB;
    border-radius: 18px;
    padding: 20px 26px;
    margin-bottom: 18px;
    box-shadow: 0 10px 24px rgba(62, 39, 35, 0.18);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
}

.pizarra-bloque {
    min-width: 140px;
}

.pizarra-etiqueta {
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    color: #E6CCB2;
    margin-bottom: 4px;
}

.pizarra-dato {
    font-size: 24px;
    font-weight: 800;
    color: #FFFDFB;
}

.ficha-producto {
    background-color: #FFFDFB;
    border: 1px solid #E2D3C5;
    border-radius: 16px;
    padding: 15px 18px;
    margin-bottom: 12px;
    box-shadow: 0 4px 14px rgba(78, 52, 46, 0.05);
}

.ficha-encabezado {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}

.sello-clave {
    background-color: #F3EAE2;
    color: #6F4E37;
    border: 1px solid #D7BFA9;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}

.precio-ficha {
    font-size: 19px;
    font-weight: 800;
    color: #A65E3E;
}


.nombre-ficha {
    font-size: 16px;
    font-weight: 700;
    color: #3B2820;
    margin-bottom: 8px;
}

.barra-fondo {
    background-color: #EFE5DC;
    border-radius: 999px;
    height: 8px;
    width: 100%;
    overflow: hidden;
    margin-top: 6px;
}

.cinta-usuario {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background-color: #FFFDFB;
    border: 1px solid #E2D3C5;
    border-left: 4px solid #C87D55;
    border-radius: 999px;
    padding: 6px 16px;
    margin-top: -6px;
    margin-bottom: 14px;
    box-shadow: 0 3px 10px rgba(78, 52, 46, 0.05);
}

.cinta-nombre {
    font-size: 14px;
    font-weight: 700;
    color: #3B2820;
}

.cinta-rol {
    background-color: #6F4E37;
    color: #FFFDFB;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 10px;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

h1, h2, h3, h4 {
    color: #3E2723 !important;
    font-weight: 700;
}

.stButton > button {
    border-radius: 10px;
    min-height: 36px;
}

.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background-color: #5D4037 !important;
    color: #FFFDFB !important;
    border: 1px solid #4E342E !important;
}

.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover {
    background-color: #3E2723 !important;
    border-color: #3E2723 !important;
}

.stButton > button[kind="secondary"],
.stFormSubmitButton > button[kind="secondary"] {
    background-color: #FFFDFB !important;
    color: #4E342E !important;
    border: 1px solid #CBB9A6 !important;
}
</style>
"""

# Estos son extras de respaldo por si falla la carga desde las bds
extrasRespaldo = {
    "Shot espresso (+$8)": {"nombre": "Shot extra espresso", "precio": 8.0},
    "Jarabe vainilla (+$8)": {"nombre": "Jarabe vainilla", "precio": 8.0},
    "Jarabe caramelo (+$6)": {"nombre": "Jarabe de caramelo", "precio": 6.0},
    "Leche almendra (+$10)": {"nombre": "Leche de almendra", "precio": 10.0},
    "Leche deslactosada (+$6)": {"nombre": "Leche deslactosada", "precio": 6.0},
    "Crema batida (+$8)": {"nombre": "Crema batida extra", "precio": 8.0},
}

# Etiquetas legibles para los titulos de cada categoria del menu
menuLabels = {
    "bebida_caliente": "Bebidas Calientes",
    "bebida_fria": "Bebidas Frías",
    "reposteria": "Repostería",
}

# Etiquetas cortas que se muestran en las tarjetas de producto
pillLabels = {
    "bebida_caliente": "Caliente",
    "bebida_fria": "Fría",
    "reposteria": "Repostería",
}

# Relacion entre el tipo de menu y el nombre real de la tabla en PostgreSQL
tablaPorMenu = {
    "bebida_caliente": "bebidas_calientes",
    "bebida_fria": "bebidas_frias",
    "reposteria": "reposteria",
}

# Nombres de fotos que coinciden con cada clave de producto
imagenesPorClave = {
    "cal-001": "latte",
    "cal-002": "americano",
    "cal-003": "capuccino",
    "cal-004": "mocha",
    "cal-005": "espresso_doble",
    "cal-006": "flat_white",
    "cal-007": "Chai_latte_caliente",
    "cal-008": "matcha_caliente",
    "cal-009": "chocolate_calienteOax",
    "cal-010": "cortado",
    "fri-001": "frappe_oreo",
    "fri-002": "frappe_magnum",
    "fri-003": "Cold_brew",
    "fri-004": "matcha_frio",
    "fri-005": "Iced_VanillaLatte",
    "fri-006": "Iced_Americano",
    "fri-007": "frappe_caramelo",
    "fri-008": "matcha_blanco",
    "fri-009": "Cold_BrewCrema",
    "fri-010": "iced_ChaiLatte",
    "rep-001": "Croissant_Mantequilla",
    "rep-002": "Cheesecake_Vasco",
    "rep-003": "Brownie_Chocolate",
    "rep-004": "galleta_chispaChocolate",
    "rep-005": "panque_PlataNuez",
    "rep-006": "roll_canela",
    "rep-007": "tarta_limon",
    "rep-008": "muffin_Arandanos",
    "rep-009": "Pain_Chocolat",
    "rep-010": "pastel_zanahoria",
}


def _estilizar_tabla(tabla: pd.DataFrame):
    """Pinta las filas alternadas en tonos claros para que se lean mejor"""
    def color_filas(fila):
        # Alternamos el color segun si el renglon es par o impar
        fondo = "#FFFDFB" if fila.name % 2 == 0 else "#F7EFE8"
        return [f"background-color:{fondo};color:#3B2820;"] * len(fila)

    return tabla.reset_index(drop=True).style.apply(color_filas, axis=1)


def error_pg(exc: Exception) -> str:
    """Saca el mensaje directo del error cuando algo falla en la base de datos"""
    orig = getattr(exc, "orig", None)
    if orig is not None:
        pgerror = getattr(orig, "pgerror", None)
        if isinstance(pgerror, bytes):
            return pgerror.decode("utf-8", errors="replace").strip()
        if isinstance(pgerror, str) and pgerror.strip():
            return pgerror.strip()
        return str(orig).strip()
    return str(exc).strip()


def mongo_col():
    """Abre conexion a mongo y regresa la coleccion donde guardamos extras y notas"""
    uri = "mongodb://localhost:27017/"
    bd = "cafeteria_bd"
    col = "extras_pedidos"
    try:
        # Si hay configuracion guardada en secrets la tomamos de ahi
        cfg = st.secrets.get("mongodb", {})
        uri = cfg.get("uri", uri)
        bd = cfg.get("database", bd)
        col = cfg.get("collection", col)
    except Exception:
        pass

    # Validamos que el servidor responda antes de devolver la coleccion
    cliente = MongoClient(uri, serverSelectionTimeoutMS=2500)
    cliente.admin.command("ping")
    return cliente, cliente[bd][col]


def _separar_extras_y_nota(texto: str) -> tuple[list[str], str]:
    """Separa los extras de la nota cuando vienen juntos en un mismo texto"""
    raw = str(texto or "").strip()
    if not raw or raw.lower() in {"none", "null", "nan"}:
        return [], ""

    notaExtraida = ""
    extrasLimpios = []

    for tramo in re.split(r"[;|]+", raw):
        t = tramo.strip()
        if not t:
            continue
        # Detectamos si el pedazo empieza con la palabra nota
        mNota = re.match(r"^(?:nota|notas)\s*:\s*(.*)$", t, flags=re.IGNORECASE)
        if mNota:
            nt = mNota.group(1).strip()
            if nt and not notaExtraida:
                notaExtraida = nt
            continue
        extrasLimpios.append(t)

    return extrasLimpios, notaExtraida


def _parsear_extra_texto(texto_extra: str) -> tuple[str, float] | None:
    """Saca el nombre del extra y su precio a partir de un texto como extra (+8.00)"""
    extrasLimpios, _ = _separar_extras_y_nota(texto_extra)
    if not extrasLimpios:
        return None

    s = extrasLimpios[0].strip()
    # Ignoramos valores que sean unicamente numeros o simbolos de moneda
    if not s or re.fullmatch(r"[\$+\-\s]*[0-9]+(?:[.,][0-9]+)?", s):
        return None

    # Buscamos el patron "Nombre (+$precio)" al final de la cadena
    m = re.match(r"^(.*?)\s*\(\s*\+?\s*\$?\s*([0-9]+(?:[.,][0-9]+)?)\s*\)\s*$", s)
    if m:
        nombre = m.group(1).strip()
        precio = float(m.group(2).replace(",", "."))
        if nombre and not re.fullmatch(r"[\$+\-\s]*[0-9]+(?:[.,][0-9]+)?", nombre):
            return nombre, round(precio, 2)
        return None

    return s, 0.0


def _registrar_extra_en_mapa(mapa: dict[str, dict], nombre: str, precio: float):
    """Guarda el extra en el diccionario sin repetir y cuidando que no se cuele una nota"""
    extrasLimpios, _ = _separar_extras_y_nota(nombre)
    nombreLimpio = (extrasLimpios[0] if extrasLimpios else "").strip()
    if not nombreLimpio or re.fullmatch(r"[\$+\-\s]*[0-9]+(?:[.,][0-9]+)?", nombreLimpio):
        return

    # Formateamos el nombre con mayuscula inicial y armamos su etiqueta con precio
    precioVal = round(float(precio or 0.0), 2)
    nombreFmt = nombreLimpio[0].upper() + nombreLimpio[1:] if nombreLimpio.islower() else nombreLimpio
    precioStr = f"{precioVal:g}" if precioVal % 1 == 0 else f"{precioVal:.2f}"
    label = f"{nombreFmt} (+${precioStr})"

    # Si ya estaba sin precio y ahora llega con precio actualizamos ese mismo extra
    for kExist, vExist in list(mapa.items()):
        if vExist["nombre"].strip().lower() == nombreLimpio.lower():
            if precioVal > 0 and vExist["precio"] == 0:
                mapa.pop(kExist)
                mapa[label] = {"nombre": nombreFmt, "precio": precioVal}
            return

    mapa[label] = {"nombre": nombreFmt, "precio": precioVal}


def _cargar_extras_bd(engine) -> dict[str, dict]:
    """Revisa mongo, postgres y el csv para armar la lista de extras disponibles"""
    mapa: dict[str, dict] = {}

    # 1. Recolectamos extras guardados en los documentos de MongoDB
    cliente = None
    try:
        cliente, col = mongo_col()
        for doc in col.find({}, {"_id": 0, "detalle_extras_mongo": 1, "extras_detalle": 1, "extras": 1, "unidades": 1}):
            detStr = doc.get("detalle_extras_mongo")
            if detStr:
                exList, _ = _separar_extras_y_nota(str(detStr))
                for parte in exList:
                    parsed = _parsear_extra_texto(parte)
                    if parsed:
                        _registrar_extra_en_mapa(mapa, parsed[0], parsed[1])

            for ex in doc.get("extras_detalle") or []:
                if isinstance(ex, dict) and ex.get("nombre"):
                    _registrar_extra_en_mapa(mapa, str(ex["nombre"]), float(ex.get("precio") or 0.0))

            for exS in doc.get("extras") or []:
                exList, _ = _separar_extras_y_nota(str(exS))
                for parte in exList:
                    parsed = _parsear_extra_texto(parte)
                    if parsed:
                        _registrar_extra_en_mapa(mapa, parsed[0], parsed[1])

            for uM in doc.get("unidades") or []:
                if isinstance(uM, dict):
                    if uM.get("detalle_extras_mongo"):
                        exList, _ = _separar_extras_y_nota(str(uM["detalle_extras_mongo"]))
                        for parte in exList:
                            parsed = _parsear_extra_texto(parte)
                            if parsed:
                                _registrar_extra_en_mapa(mapa, parsed[0], parsed[1])
                    for ex in uM.get("extras_detalle") or []:
                        if isinstance(ex, dict) and ex.get("nombre"):
                            _registrar_extra_en_mapa(mapa, str(ex["nombre"]), float(ex.get("precio") or 0.0))
    except Exception:
        pass
    finally:
        if cliente is not None:
            cliente.close()

    # 2. Complementamos con columnas de detalle de extras en PostgreSQL si existen
    try:
        with engine.connect() as conn:
            colsExtra = conn.execute(
                text("""
                    SELECT table_name, column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                      AND column_name ILIKE '%detalle_extras%'
                    ORDER BY table_name, ordinal_position;
                """)
            ).fetchall()
            for tName, cName in colsExtra:
                vals = conn.execute(
                    text(f'SELECT DISTINCT "{cName}"::text FROM public."{tName}" WHERE "{cName}" IS NOT NULL LIMIT 500;')
                ).scalars().all()
                for val in vals:
                    exList, _ = _separar_extras_y_nota(str(val))
                    for parte in exList:
                        parsed = _parsear_extra_texto(parte)
                        if parsed:
                            _registrar_extra_en_mapa(mapa, parsed[0], parsed[1])
    except Exception:
        pass

    # 3. Revisamos el archivo CSV historico para no perder extras previos
    if rutaCsv.exists():
        try:
            dfC = _leer_csv_seguro(rutaCsv)
            if "detalle_extras_mongo" in dfC.columns:
                for val in dfC["detalle_extras_mongo"].dropna().unique():
                    exList, _ = _separar_extras_y_nota(str(val))
                    for parte in exList:
                        parsed = _parsear_extra_texto(parte)
                        if parsed:
                            _registrar_extra_en_mapa(mapa, parsed[0], parsed[1])
        except Exception:
            pass

    # Si ninguna fuente devolvio extras usamos el catalogo fijo de respaldo
    if not mapa:
        return dict(extrasRespaldo)
    return mapa


def _buscar_imagen_producto(menu: str, clave: str | None, id_item: int) -> Path | None:
    """Busca la foto del producto en la carpeta del menu y si no hay usa el logo"""
    exts = [".jpg", ".jpeg", ".png", ".webp"]
    if carpetaMenuImg.exists():
        bases = []
        if clave:
            cStr = str(clave).strip()
            if cStr.lower() in imagenesPorClave:
                bases.append(imagenesPorClave[cStr.lower()])
            bases.extend([cStr, cStr.lower(), cStr.replace("-", "_")])

        # Probamos primero coincidencias directas por clave, menu o id
        bases.extend([f"{menu}_{id_item}", str(id_item)])
        for base in bases:
            for ext in exts:
                ruta = carpetaMenuImg / f"{base}{ext}"
                if ruta.exists():
                    return ruta

        # Intentamos comparar ignorando guiones y mayusculas por si el archivo tiene otro formato
        normalizadoTarget = "".join(
            ch for ch in (imagenesPorClave.get(str(clave).strip().lower(), "") or str(clave or "")).lower()
            if ch.isalnum()
        )
        if normalizadoTarget:
            for archivo in carpetaMenuImg.iterdir():
                if archivo.is_file() and archivo.suffix.lower() in exts:
                    limpio = "".join(ch for ch in archivo.stem.lower() if ch.isalnum())
                    if limpio == normalizadoTarget:
                        return archivo

    # Si no se encontro foto especifica devolvemos el logo general
    if rutaLogo.exists():
        return rutaLogo
    return None


@st.cache_data(show_spinner=False)
def _imagen_html(ruta_str: str | None, alto: int = 185) -> str:
    """Arma la etiqueta de imagen con tamaño parejo para que las tarjetas se vean alineadas"""
    estiloImg = (
        f"width:100%;height:{alto}px;object-fit:cover;object-position:center;"
        "border-radius:12px;border:1px solid #E5D9C9;display:block;"
    )
    if not ruta_str:
        return (
            f"<div style='width:100%;height:{alto}px;background:#EFE8DF;border-radius:12px;"
            "border:1px solid #E5D9C9;display:flex;align-items:center;justify-content:center;"
            "color:#6D4C41;font-size:13px;'>Sin imagen</div>"
        )
    rutaImg = Path(ruta_str)
    if not rutaImg.exists():
        return (
            f"<div style='width:100%;height:{alto}px;background:#EFE8DF;border-radius:12px;"
            "border:1px solid #E5D9C9;display:flex;align-items:center;justify-content:center;"
            "color:#6D4C41;font-size:13px;'>Sin imagen</div>"
        )

    # Convertimos la imagen a base64 para incrustarla directo en el HTML de la tarjeta
    ext = rutaImg.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in {"jpg", "jpeg"} else ext
    b64 = base64.b64encode(rutaImg.read_bytes()).decode("ascii")
    return f'<img src="data:image/{mime};base64,{b64}" style="{estiloImg}" alt="{rutaImg.stem}"/>'


def _leer_csv_seguro(ruta: Path) -> pd.DataFrame:
    """Intenta leer el csv probando distintas codificaciones para evitar errores de acentos"""
    raw = ruta.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin1"):
        try:
            return pd.read_csv(StringIO(raw.decode(enc)))
        except UnicodeDecodeError:
            continue
    return pd.read_csv(StringIO(raw.decode("utf-8", errors="replace")))


def _siguiente_id_y_clave_producto(engine, categoria: str) -> tuple[int, str]:
    """Calcula el siguiente id y la siguiente clave para un producto nuevo"""
    configCat = {
        "bebida_caliente": ("public.bebidas_calientes", "id_bebida_caliente", "cal"),
        "bebida_fria": ("public.bebidas_frias", "id_bebida_fria", "FRI"),
        "reposteria": ("public.reposteria", "id_reposteria", "REP"),
    }
    tabla, colId, prefijo = configCat.get(
        categoria, ("public.bebidas_calientes", "id_bebida_caliente", "cal")
    )

    maxId = 0
    maxNumClave = 0

    # Consultamos el maximo ID y el numero mas alto en las claves existentes de esa tabla
    with engine.connect() as conn:
        idDb = conn.execute(text(f"SELECT COALESCE(MAX({colId}), 0) FROM {tabla};")).scalar_one()
        maxId = int(idDb or 0)

        clavesDb = conn.execute(text(f"SELECT clave FROM {tabla} WHERE clave IS NOT NULL;")).scalars().all()
        for cl in clavesDb:
            m = re.search(r"(\d+)$", str(cl).strip())
            if m:
                maxNumClave = max(maxNumClave, int(m.group(1)))

    siguienteId = maxId + 1
    siguienteNum = max(maxNumClave, maxId) + 1
    siguienteClave = f"{prefijo}-{siguienteNum:03d}"
    return siguienteId, siguienteClave


def _siguiente_id_mongo(engine) -> str:
    """Busca el numero mas alto usado en id_mongo y regresa el que sigue"""
    maxNum = 199
    patronExt = re.compile(r"^ext_(\d+)", flags=re.IGNORECASE)

    # Revisamos primero los identificadores registrados en PostgreSQL
    try:
        with engine.connect() as conn:
            idsPg = conn.execute(
                text("SELECT DISTINCT id_mongo FROM public.detalle_pedido WHERE id_mongo IS NOT NULL;")
            ).scalars().all()
            for rawId in idsPg:
                baseId = str(rawId).strip().split("#")[0]
                m = patronExt.match(baseId)
                if m:
                    maxNum = max(maxNum, int(m.group(1)))
    except Exception:
        pass

    # Revisamos tambien los documentos existentes en MongoDB
    cliente = None
    try:
        cliente, col = mongo_col()
        for doc in col.find({}, {"_id": 0, "id_mongo": 1}):
            baseId = str(doc.get("id_mongo") or "").strip().split("#")[0]
            m = patronExt.match(baseId)
            if m:
                maxNum = max(maxNum, int(m.group(1)))
    except Exception:
        pass
    finally:
        if cliente is not None:
            cliente.close()

    # Por ultimo verificamos el CSV para evitar colisiones de folio externo
    if rutaCsv.exists():
        try:
            dfC = _leer_csv_seguro(rutaCsv)
            if "id_mongo" in dfC.columns:
                for rawId in dfC["id_mongo"].dropna().unique():
                    baseId = str(rawId).strip().split("#")[0]
                    m = patronExt.match(baseId)
                    if m:
                        maxNum = max(maxNum, int(m.group(1)))
        except Exception:
            pass

    return f"ext_{maxNum + 1}"


def _siguiente_folio(engine) -> str:
    """Revisa folios existentes y arma el siguiente ticket consecutivo"""
    maxNum = 0
    # Buscamos el consecutivo mas alto en la tabla de pedidos
    try:
        with engine.connect() as conn:
            foliosPg = conn.execute(text("SELECT folio FROM public.pedidos;")).scalars().all()
            for f in foliosPg:
                m = re.search(r"(\d+)$", str(f or ""))
                if m:
                    maxNum = max(maxNum, int(m.group(1)))
    except Exception:
        pass

    # Comparamos contra el CSV por si hay folios historicos cargados ahi
    if rutaCsv.exists():
        try:
            dfC = _leer_csv_seguro(rutaCsv)
            if "folio" in dfC.columns:
                for f in dfC["folio"].dropna().unique():
                    m = re.search(r"(\d+)$", str(f))
                    if m:
                        maxNum = max(maxNum, int(m.group(1)))
        except Exception:
            pass

    return f"tkt-{maxNum + 1:04d}"


def _sincronizar_csv_alta(engine, usuario: dict, folio: str, fecha_hora: str, unidades: list[dict], id_mongo: str | None):
    """Pasa las unidades cobradas al archivo csv para mantenerlo al dia"""
    if not rutaCsv.exists():
        return

    try:
        dfCsv = _leer_csv_seguro(rutaCsv)
        columnas = list(dfCsv.columns)

        with engine.connect() as conn:
            # Obtenemos los datos completos del empleado que cobro la venta
            emp = conn.execute(
                text("""
                    SELECT
                        e.id_empleado,
                        e.curp,
                        (e.nombre).primer_nombre AS primer_nombre,
                        (e.nombre).apellidop AS apellidop,
                        (e.nombre).apellidom AS apellidom,
                        (e.direccion).calle AS calle,
                        (e.direccion).numero AS numero,
                        (e.direccion).colonia AS colonia,
                        (e.direccion).ciudad AS ciudad,
                        e.rol,
                        e.salario,
                        e.id_supervisor,
                        e.activo
                    FROM public.empleados e
                    WHERE e.id_empleado = :id_emp
                    LIMIT 1;
                """),
                {"id_emp": int(usuario["id_empleado"])},
            ).mappings().first()

            nuevasFilas = []
            for idxU, u in enumerate(unidades, start=1):
                menu = u["menu"]
                idItem = int(u["id_item"])
                prodMeta = {}

                # Consultamos los atributos especificos del producto segun su categoria
                if menu == "bebida_caliente":
                    rowP = conn.execute(
                        text("SELECT clave, nombre, precio_base, stock_unidades, temp_servido_c, lleva_vaporizador FROM public.bebidas_calientes WHERE id_bebida_caliente = :id;"),
                        {"id": idItem},
                    ).mappings().first()
                    if rowP:
                        prodMeta = dict(rowP)
                elif menu == "bebida_fria":
                    rowP = conn.execute(
                        text("SELECT clave, nombre, precio_base, stock_unidades, tipo_hielo, vaso_oz FROM public.bebidas_frias WHERE id_bebida_fria = :id;"),
                        {"id": idItem},
                    ).mappings().first()
                    if rowP:
                        prodMeta = dict(rowP)
                elif menu == "reposteria":
                    rowP = conn.execute(
                        text("SELECT clave, nombre, precio_base, stock_unidades, porcion_gramos, requiere_horneado FROM public.reposteria WHERE id_reposteria = :id;"),
                        {"id": idItem},
                    ).mappings().first()
                    if rowP:
                        prodMeta = dict(rowP)

                extrasTxtParts = [f"{ex['nombre'].lower()} (+{ex['precio']:.2f})" for ex in u.get("extras", [])]
                if u.get("notas"):
                    extrasTxtParts.append(f"nota: {u['notas']}")
                detalleMongoStr = "|".join(extrasTxtParts) if extrasTxtParts else None

                cant = 1
                pUnit = float(u["precio"])
                exUnit = round(sum(float(x["precio"]) for x in u.get("extras", [])), 2)
                subBase = round(pUnit * cant, 2)
                subEx = round(exUnit * cant, 2)
                subLin = round(subBase + subEx, 2)
                # Si van varias unidades en el mismo ticket les ponemos sufijo para distinguirlas
                refMongoU = f"{id_mongo}#{idxU}" if id_mongo and len(unidades) > 1 else id_mongo

                # Construimos el renglon respetando las columnas exactas del CSV
                fila = {c: None for c in columnas}
                datosBase = {
                    "folio": folio,
                    "fecha_hora": fecha_hora,
                    "id_empleado": int(usuario["id_empleado"]),
                    "curp": emp["curp"] if emp else usuario["curp"],
                    "primer_nombre": emp["primer_nombre"] if emp else usuario["nombre"],
                    "apellidop": emp["apellidop"] if emp else "",
                    "apellidom": emp["apellidom"] if emp else "",
                    "calle": emp["calle"] if emp else None,
                    "numero": emp["numero"] if emp else None,
                    "colonia": emp["colonia"] if emp else None,
                    "ciudad": emp["ciudad"] if emp else None,
                    "rol": emp["rol"] if emp else usuario.get("rol", "cajero"),
                    "salario": float(emp["salario"]) if emp and emp["salario"] is not None else None,
                    "id_supervisor": emp["id_supervisor"] if emp else None,
                    "activo": bool(emp["activo"]) if emp else True,
                    "tabla_producto": tablaPorMenu.get(menu, menu),
                    "tipo_menu": menu,
                    "id_item": idItem,
                    "clave": prodMeta.get("clave", u.get("clave")),
                    "nombre_producto": prodMeta.get("nombre", u["producto"]),
                    "precio_base": pUnit,
                    "stock_unidades": prodMeta.get("stock_unidades"),
                    "temp_servido_c": prodMeta.get("temp_servido_c"),
                    "lleva_vaporizador": prodMeta.get("lleva_vaporizador"),
                    "tipo_hielo": prodMeta.get("tipo_hielo"),
                    "vaso_oz": prodMeta.get("vaso_oz"),
                    "porcion_gramos": prodMeta.get("porcion_gramos"),
                    "requiere_horneado": prodMeta.get("requiere_horneado"),
                    "cantidad": cant,
                    "precio_base_unitario": pUnit,
                    "costo_extras_unitario": exUnit,
                    "subtotal_base": subBase,
                    "subtotal_extras": subEx,
                    "subtotal_linea": subLin,
                    "id_mongo": refMongoU,
                    "detalle_extras_mongo": detalleMongoStr,
                }
                for k, v in datosBase.items():
                    if k in fila:
                        fila[k] = v
                nuevasFilas.append(fila)

        if nuevasFilas:
            dfActualizado = pd.concat([dfCsv, pd.DataFrame(nuevasFilas)], ignore_index=True)
            dfActualizado.to_csv(rutaCsv, index=False, encoding="utf-8-sig")
    except Exception:
        pass


def _sincronizar_csv_edicion_unidades(folio: str, id_mongo: str | None, ediciones_por_fila: list[dict]):
    """Actualiza extras, notas y totales en el csv cuando se edita un ticket"""
    if not rutaCsv.exists():
        return
    try:
        dfCsv = _leer_csv_seguro(rutaCsv)
        if "folio" not in dfCsv.columns:
            return

        indicesFolio = dfCsv[dfCsv["folio"].astype(str) == str(folio)].index.tolist()
        if not indicesFolio:
            return

        # Recorremos cada fila del folio en el CSV y recalculamos subtotales y extras
        for pos, idxCsv in enumerate(indicesFolio):
            ed = ediciones_por_fila[pos] if pos < len(ediciones_por_fila) else ediciones_por_fila[-1]
            extrasObjs = ed["extras_objs"]
            notaTxt = (ed.get("notas") or "").strip()
            exUnit = round(sum(float(x["precio"]) for x in extrasObjs), 2)

            extrasTxtParts = [f"{ex['nombre'].lower()} (+{ex['precio']:.2f})" for ex in extrasObjs]
            if notaTxt:
                extrasTxtParts.append(f"nota: {notaTxt}")
            detalleStr = "|".join(extrasTxtParts) if extrasTxtParts else None

            cant = int(pd.to_numeric(dfCsv.at[idxCsv, "cantidad"], errors="coerce") or 1)
            subB = float(pd.to_numeric(dfCsv.at[idxCsv, "subtotal_base"], errors="coerce") or 0.0)
            subE = round(exUnit * cant, 2)

            if "costo_extras_unitario" in dfCsv.columns:
                dfCsv.at[idxCsv, "costo_extras_unitario"] = exUnit
            if "subtotal_extras" in dfCsv.columns:
                dfCsv.at[idxCsv, "subtotal_extras"] = subE
            if "subtotal_linea" in dfCsv.columns:
                dfCsv.at[idxCsv, "subtotal_linea"] = round(subB + subE, 2)
            if "id_mongo" in dfCsv.columns and id_mongo:
                dfCsv.at[idxCsv, "id_mongo"] = (
                    f"{id_mongo}#{pos + 1}" if len(indicesFolio) > 1 else id_mongo
                )
            if "detalle_extras_mongo" in dfCsv.columns:
                dfCsv.at[idxCsv, "detalle_extras_mongo"] = detalleStr

        dfCsv.to_csv(rutaCsv, index=False, encoding="utf-8-sig")
    except Exception:
        pass


def _sincronizar_csv_baja(folio: str):
    """Quita del csv los renglones que pertenecen al folio borrado"""
    if not rutaCsv.exists():
        return
    try:
        dfCsv = _leer_csv_seguro(rutaCsv)
        if "folio" not in dfCsv.columns:
            return
        dfCsv = dfCsv[dfCsv["folio"].astype(str) != str(folio)].copy()
        dfCsv.to_csv(rutaCsv, index=False, encoding="utf-8-sig")
    except Exception:
        pass


def _catalogo(engine, menu: str) -> pd.DataFrame:
    """Trae los productos de una sola seccion del menu"""
    consultas = {
        "bebida_caliente": """
            SELECT
                'bebida_caliente' AS tipo_menu,
                id_bebida_caliente AS id_item,
                clave,
                nombre,
                precio_base,
                stock_unidades
            FROM public.bebidas_calientes
            ORDER BY id_bebida_caliente;
        """,
        "bebida_fria": """
            SELECT
                'bebida_fria' AS tipo_menu,
                id_bebida_fria AS id_item,
                clave,
                nombre,
                precio_base,
                stock_unidades
            FROM public.bebidas_frias
            ORDER BY id_bebida_fria;
        """,
        "reposteria": """
            SELECT
                'reposteria' AS tipo_menu,
                id_reposteria AS id_item,
                clave,
                nombre,
                precio_base,
                stock_unidades
            FROM public.reposteria
            ORDER BY id_reposteria;
        """,
    }
    with engine.connect() as conn:
        return pd.read_sql(text(consultas[menu]), conn)


def _catalogo_general(engine, filtro_menu: str = "todos") -> pd.DataFrame:
    """Une los catalogos si piden todos o regresa solo el que eligieron"""
    if filtro_menu in menuLabels:
        return _catalogo(engine, filtro_menu)
    return pd.concat(
        [
            _catalogo(engine, "bebida_caliente"),
            _catalogo(engine, "bebida_fria"),
            _catalogo(engine, "reposteria"),
        ],
        ignore_index=True,
    )


def _ticket(datos: dict) -> str:
    """Arma el texto del ticket listo para verse, descargarse o imprimirse"""
    bloquesItems = []
    # Armamos el bloque visual de cada producto con sus extras y notas
    for it in datos["items"]:
        lineasEx = ""
        if it.get("extras"):
            for ex in it["extras"]:
                lineasEx += f"  + {ex['nombre']:<26} $ {ex['precio']:>6.2f}\n"
        else:
            lineasEx = "  (Sin extras)\n"

        notasIt = (it.get("notas") or "").strip() or "Ninguna"
        bloque = (
            f"Producto:   {it['producto']}\n"
            f"Categoría:  {it['menu']}\n"
            f"Cantidad:   {it['cantidad']} x ${it['precio']:.2f}\n"
            f"Extras por unidad:\n"
            f"{lineasEx}"
            f"Notas:      {notasIt}"
        )
        bloquesItems.append(bloque)

    cuerpoItems = "\n----------------------------------------\n".join(bloquesItems)

    return (
        "========================================\n"
        "        CAFETERÍA BDA - TICKET          \n"
        "========================================\n"
        f"Folio:      {datos['folio']}\n"
        f"Fecha:      {datos['fecha']}\n"
        f"Atendió:    {datos['empleado']}\n"
        "----------------------------------------\n"
        f"{cuerpoItems}\n"
        "----------------------------------------\n"
        f"Subtotal Base:    $ {datos['base']:>8.2f}\n"
        f"Subtotal Extras:  $ {datos['extra_total']:>8.2f}\n"
        f"TOTAL PAGADO:     $ {datos['total']:>8.2f}\n"
        "========================================\n"
        "        ¡Gracias por su compra!         \n"
        "========================================\n"
    )


def _boton_imprimir_ticket(ticket_texto: str, key_sufijo: str):
    """Pone un boton que abre una ventanita lista para mandar a imprimir el ticket"""
    payload = json.dumps(ticket_texto)
    components.html(
        f"""
        <div style="margin-top:0px;">
            <button id="btn_imp_{key_sufijo}" style="
                width:100%;
                height:38px;
                background-color:#FFFDFB;
                color:#4E342E;
                border:1px solid #CBB9A6;
                border-radius:10px;
                font-weight:600;
                font-size:14px;
                cursor:pointer;
            ">Imprimir</button>
        </div>
        <script>
            const btn = document.getElementById("btn_imp_{key_sufijo}");
            if (btn) {{
                btn.onclick = function() {{
                    const contenido = {payload};
                    const win = window.open("", "_blank", "width=460,height=640");
                    if (win) {{
                        win.document.write(
                            "<html><head><title>Ticket Cafetería Aromitz</title>" +
                            "<style>body{{font-family:monospace;white-space:pre;padding:20px;font-size:13px;}}</style>" +
                            "</head><body>" +
                            contenido.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;") +
                            "</body></html>"
                        );
                        win.document.close();
                        win.focus();
                        win.print();
                    }}
                }};
            }}
        </script>
        """,
        height=40,
    )


def _cobrar_unidades(engine, usuario: dict, unidades: list[dict]) -> dict:
    """Registra la venta, descuenta existencias, guarda extras y actualiza el csv"""
    folio = _siguiente_folio(engine)
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    idEmpleado = int(usuario["id_empleado"])

    cliente, col = mongo_col()
    idMongo = _siguiente_id_mongo(engine)

    try:
        # 1. Preparamos y guardamos en MongoDB el detalle de extras y notas por unidad
        unidadesDoc = []
        for idx, u in enumerate(unidades, start=1):
            exParts = [f"{ex['nombre'].lower()} (+{float(ex['precio']):.2f})" for ex in u.get("extras", [])]
            if (u.get("notas") or "").strip():
                exParts.append(f"nota: {(u.get('notas') or '').strip()}")
            unidadesDoc.append({
                "num_unidad": idx,
                "tipo_menu": u["menu"],
                "id_item": int(u["id_item"]),
                "nombre_producto": u["producto"],
                "precio_base": float(u["precio"]),
                "extras_detalle": u.get("extras", []),
                "notas_extra": (u.get("notas") or "").strip(),
                "detalle_extras_mongo": "|".join(exParts) if exParts else None,
            })

        col.insert_one({
            "id_mongo": idMongo,
            "folio": folio,
            "fecha_hora": fecha,
            "id_empleado": idEmpleado,
            "atendio": usuario["nombre"],
            "unidades": unidadesDoc,
            "detalle_extras_mongo": unidadesDoc[0]["detalle_extras_mongo"] if unidadesDoc else None,
            "estado": "pagado",
        })

        totalBase = 0.0
        totalExtras = 0.0

        # 2. En transaccion de PostgreSQL descontamos stock y registramos pedido y detalle
        with engine.begin() as conn:
            for u in unidades:
                menu = u["menu"]
                idItem = int(u["id_item"])
                precio = float(u["precio"])
                exUnit = round(sum(float(x["precio"]) for x in u.get("extras", [])), 2)

                # Bloqueamos la fila antes de restar para evitar que dos cobros choquen en el mismo producto
                if menu == "bebida_caliente":
                    row = conn.execute(
                        text("SELECT stock_unidades FROM public.bebidas_calientes WHERE id_bebida_caliente = :id FOR UPDATE;"),
                        {"id": idItem},
                    ).first()
                    if not row or int(row[0]) < 1:
                        raise ValueError(f"Stock insuficiente para {u['producto']}.")
                    conn.execute(
                        text("UPDATE public.bebidas_calientes SET stock_unidades = stock_unidades - 1 WHERE id_bebida_caliente = :id;"),
                        {"id": idItem},
                    )
                elif menu == "bebida_fria":
                    row = conn.execute(
                        text("SELECT stock_unidades FROM public.bebidas_frias WHERE id_bebida_fria = :id FOR UPDATE;"),
                        {"id": idItem},
                    ).first()
                    if not row or int(row[0]) < 1:
                        raise ValueError(f"Stock insuficiente para {u['producto']}.")
                    conn.execute(
                        text("UPDATE public.bebidas_frias SET stock_unidades = stock_unidades - 1 WHERE id_bebida_fria = :id;"),
                        {"id": idItem},
                    )
                elif menu == "reposteria":
                    row = conn.execute(
                        text("SELECT stock_unidades FROM public.reposteria WHERE id_reposteria = :id FOR UPDATE;"),
                        {"id": idItem},
                    ).first()
                    if not row or int(row[0]) < 1:
                        raise ValueError(f"Stock insuficiente para {u['producto']}.")
                    conn.execute(
                        text("UPDATE public.reposteria SET stock_unidades = stock_unidades - 1 WHERE id_reposteria = :id;"),
                        {"id": idItem},
                    )

                totalBase = round(totalBase + precio, 2)
                totalExtras = round(totalExtras + exUnit, 2)

            totalFinal = round(totalBase + totalExtras, 2)

            # Insertamos la cabecera del pedido y recuperamos su id_pedido
            resPed = conn.execute(
                text("""
                    INSERT INTO public.pedidos (folio, id_empleado, total_base, total_extras, total_final)
                    VALUES (:folio, :id_emp, :t_base, :t_ex, :t_fin)
                    RETURNING id_pedido;
                """),
                {
                    "folio": folio,
                    "id_emp": idEmpleado,
                    "t_base": totalBase,
                    "t_ex": totalExtras,
                    "t_fin": totalFinal,
                },
            )
            idPedido = int(resPed.scalar_one())

            # Insertamos cada unidad cobrada en detalle_pedido enlazada con su id_mongo
            for idxU, u in enumerate(unidades, start=1):
                precio = float(u["precio"])
                exUnit = round(sum(float(x["precio"]) for x in u.get("extras", [])), 2)
                subLin = round(precio + exUnit, 2)
                refMongoU = f"{idMongo}#{idxU}" if len(unidades) > 1 else idMongo

                conn.execute(
                    text("""
                        INSERT INTO public.detalle_pedido (
                            id_pedido, tipo_menu, id_item, cantidad,
                            precio_base_unitario, costo_extras_unitario,
                            subtotal_base, subtotal_extras, subtotal_linea,
                            id_mongo
                        )
                        VALUES (
                            :id_ped, :menu, :id_item, 1,
                            :p_unit, :ex_unit,
                            :sub_base, :sub_ex, :sub_lin,
                            :id_mongo
                        );
                    """),
                    {
                        "id_ped": idPedido,
                        "menu": u["menu"],
                        "id_item": int(u["id_item"]),
                        "p_unit": precio,
                        "ex_unit": exUnit,
                        "sub_base": precio,
                        "sub_ex": exUnit,
                        "sub_lin": subLin,
                        "id_mongo": refMongoU,
                    },
                )
    except Exception:
        # Si algo fallo despues de insertar en mongo borramos el documento para no dejar basura
        try:
            col.delete_one({"id_mongo": idMongo})
        except Exception:
            pass
        raise
    finally:
        cliente.close()

    # 3. Actualizamos el respaldo CSV con las nuevas filas cobradas
    _sincronizar_csv_alta(engine, usuario, folio, fecha, unidades, idMongo)

    itemsTicket = [
        {
            "producto": u["producto"],
            "menu": u["menu"],
            "cantidad": 1,
            "precio": float(u["precio"]),
            "extras": u.get("extras", []),
            "notas": (u.get("notas") or "").strip() or "Ninguna",
        }
        for u in unidades
    ]

    return {
        "folio": folio,
        "fecha": fecha,
        "empleado": usuario["nombre"],
        "id_empleado": idEmpleado,
        "items": itemsTicket,
        "base": totalBase,
        "extra_total": totalExtras,
        "total": totalFinal,
        "id_mongo": idMongo,
    }


def _consultar_ventas_cajero(engine, id_empleado: int) -> pd.DataFrame:
    """Trae solo las ventas que hizo el empleado que tiene la sesion abierta"""
    with engine.connect() as conn:
        return pd.read_sql(
            text("""
                SELECT
                    p.id_pedido,
                    p.folio,
                    p.fecha_hora,
                    d.id_detalle,
                    d.tipo_menu,
                    d.id_item,
                    COALESCE(bc.nombre, bf.nombre, rp.nombre, 'Ítem #' || d.id_item) AS producto,
                    d.cantidad,
                    d.precio_base_unitario,
                    d.costo_extras_unitario,
                    d.subtotal_base,
                    d.subtotal_extras,
                    d.subtotal_linea,
                    d.id_mongo
                FROM public.pedidos p
                JOIN public.detalle_pedido d ON p.id_pedido = d.id_pedido
                LEFT JOIN public.bebidas_calientes bc ON d.tipo_menu = 'bebida_caliente' AND d.id_item = bc.id_bebida_caliente
                LEFT JOIN public.bebidas_frias bf ON d.tipo_menu = 'bebida_fria' AND d.id_item = bf.id_bebida_fria
                LEFT JOIN public.reposteria rp ON d.tipo_menu = 'reposteria' AND d.id_item = rp.id_reposteria
                WHERE p.id_empleado = :id_emp
                ORDER BY p.fecha_hora DESC, d.id_detalle ASC;
            """),
            conn,
            params={"id_emp": int(id_empleado)},
        )


def _obtener_doc_mongo(id_mongo: str | None, folio: str) -> dict:
    """Busca en mongo los extras y notas guardados para ese ticket"""
    if not id_mongo and not folio:
        return {}
    baseMongo = id_mongo.split("#")[0] if id_mongo else None
    cliente = None
    try:
        cliente, col = mongo_col()
        doc = None
        # Buscamos primero por id_mongo base y si no aparece usamos el folio como respaldo
        if baseMongo:
            doc = col.find_one({"id_mongo": baseMongo}, {"_id": 0})
        if not doc and folio:
            doc = col.find_one({"folio": folio}, {"_id": 0})
        return doc or {}
    except Exception:
        return {}
    finally:
        if cliente is not None:
            cliente.close()


def _actualizar_venta_cajero_unidades(
    engine,
    usuario: dict,
    folio: str,
    id_mongo: str | None,
    df_folio: pd.DataFrame,
    ediciones_por_fila: list[dict],
) -> str:
    """Guarda los cambios de extras y notas en mongo, en las tablas y en el csv"""
    baseMongo = id_mongo.split("#")[0] if id_mongo else _siguiente_id_mongo(engine)
    totalFilas = len(df_folio)

    # 1. Reconstruimos la lista de unidades con sus nuevos extras y notas para MongoDB
    unidadesMongo = []
    for idxU, (_, row) in enumerate(df_folio.iterrows(), start=1):
        ed = ediciones_por_fila[idxU - 1]
        notaLimpia = (ed.get("notas") or "").strip()
        exParts = [f"{ex['nombre'].lower()} (+{float(ex['precio']):.2f})" for ex in ed["extras_objs"]]
        if notaLimpia:
            exParts.append(f"nota: {notaLimpia}")
        unidadesMongo.append({
            "num_unidad": idxU,
            "tipo_menu": str(row["tipo_menu"]),
            "id_item": int(row["id_item"]),
            "nombre_producto": str(row["producto"]),
            "precio_base": float(row["precio_base_unitario"]),
            "extras_detalle": ed["extras_objs"],
            "notas_extra": notaLimpia,
            "detalle_extras_mongo": "|".join(exParts) if exParts else None,
        })

    # Actualizamos o insertamos el documento del ticket en MongoDB
    cliente, col = mongo_col()
    try:
        col.update_one(
            {"$or": [{"id_mongo": baseMongo}, {"folio": folio}]},
            {
                "$set": {
                    "id_mongo": baseMongo,
                    "folio": folio,
                    "id_empleado": int(usuario["id_empleado"]),
                    "atendio": usuario["nombre"],
                    "unidades": unidadesMongo,
                    "extras_detalle": ediciones_por_fila[0]["extras_objs"] if ediciones_por_fila else [],
                    "notas_extra": (ediciones_por_fila[0].get("notas") or "").strip() if ediciones_por_fila else "",
                    "detalle_extras_mongo": unidadesMongo[0]["detalle_extras_mongo"] if unidadesMongo else None,
                    "estado": "pagado",
                    "actualizado_en": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                }
            },
            upsert=True,
        )
    finally:
        cliente.close()

    # 2. Recalculamos subtotales por renglon y totales generales en PostgreSQL
    totalBase = 0.0
    totalExtras = 0.0
    with engine.begin() as conn:
        for idxU, (_, row) in enumerate(df_folio.iterrows(), start=1):
            ed = ediciones_por_fila[idxU - 1]
            idDet = int(row["id_detalle"])
            cant = int(row["cantidad"])
            exUnit = round(sum(float(x["precio"]) for x in ed["extras_objs"]), 2)
            subB = round(float(row["subtotal_base"]), 2)
            subE = round(exUnit * cant, 2)
            subL = round(subB + subE, 2)
            refMongoU = f"{baseMongo}#{idxU}" if totalFilas > 1 else baseMongo

            totalBase = round(totalBase + subB, 2)
            totalExtras = round(totalExtras + subE, 2)

            conn.execute(
                text("""
                    UPDATE public.detalle_pedido
                    SET
                        costo_extras_unitario = :ex_u,
                        subtotal_extras = :sub_e,
                        subtotal_linea = :sub_l,
                        id_mongo = :id_m
                    WHERE id_detalle = :id_det;
                """),
                {
                    "ex_u": exUnit,
                    "sub_e": subE,
                    "sub_l": subL,
                    "id_m": refMongoU,
                    "id_det": idDet,
                },
            )

        conn.execute(
            text("""
                UPDATE public.pedidos
                SET
                    total_base = :t_b,
                    total_extras = :t_e,
                    total_final = :t_f
                WHERE folio = :folio;
            """),
            {
                "t_b": totalBase,
                "t_e": totalExtras,
                "t_f": round(totalBase + totalExtras, 2),
                "folio": folio,
            },
        )

    # 3. Sincronizamos la edicion en el respaldo CSV
    _sincronizar_csv_edicion_unidades(folio, baseMongo, ediciones_por_fila)
    return baseMongo


def _eliminar_venta_completa(engine, folio: str, df_folio: pd.DataFrame, id_mongo: str | None):
    """Regresa las piezas al inventario y borra la venta en todos lados"""
    # 1. Devolvemos el stock de cada producto y eliminamos el pedido en PostgreSQL
    with engine.begin() as conn:
        for _, row in df_folio.iterrows():
            menu = str(row["tipo_menu"])
            idItem = int(row["id_item"])
            cant = int(row["cantidad"])

            if menu == "bebida_caliente":
                conn.execute(
                    text("UPDATE public.bebidas_calientes SET stock_unidades = stock_unidades + :cant WHERE id_bebida_caliente = :id;"),
                    {"cant": cant, "id": idItem},
                )
            elif menu == "bebida_fria":
                conn.execute(
                    text("UPDATE public.bebidas_frias SET stock_unidades = stock_unidades + :cant WHERE id_bebida_fria = :id;"),
                    {"cant": cant, "id": idItem},
                )
            elif menu == "reposteria":
                conn.execute(
                    text("UPDATE public.reposteria SET stock_unidades = stock_unidades + :cant WHERE id_reposteria = :id;"),
                    {"cant": cant, "id": idItem},
                )

        conn.execute(
            text("DELETE FROM public.pedidos WHERE folio = :folio;"),
            {"folio": folio},
        )

    # 2. Eliminamos los documentos asociados en MongoDB
    baseMongo = id_mongo.split("#")[0] if id_mongo else None
    cliente = None
    try:
        cliente, col = mongo_col()
        if baseMongo:
            col.delete_many({"$or": [{"id_mongo": baseMongo}, {"folio": folio}]})
        else:
            col.delete_many({"folio": folio})
    except Exception:
        pass
    finally:
        if cliente is not None:
            cliente.close()

    # 3. Quitamos las filas del folio en el CSV
    _sincronizar_csv_baja(folio)


def _agregar_unidades(prod: pd.Series, cantidad: int):
    """Suma las unidades elegidas a la orden actual si alcanza el stock"""
    menu = str(prod["tipo_menu"])
    idItem = int(prod["id_item"])
    stock = int(prod["stock_unidades"])
    yaEnOrden = sum(
        1 for u in st.session_state["carrito_unidades"]
        if u["menu"] == menu and int(u["id_item"]) == idItem
    )
    # Validamos que lo que ya esta en el carrito mas lo nuevo no supere existencias
    if yaEnOrden + int(cantidad) > stock:
        return False, f"Stock insuficiente para {prod['nombre']} (disponible: {stock}, en orden: {yaEnOrden})."

    # Agregamos cada pieza como unidad independiente para poder personalizarla por separado
    for _ in range(int(cantidad)):
        st.session_state["carrito_unidades"].append({
            "uid": uuid.uuid4().hex[:8],
            "menu": menu,
            "id_item": idItem,
            "clave": str(prod["clave"]),
            "producto": str(prod["nombre"]),
            "precio": float(prod["precio_base"]),
            "extras_keys": [],
            "notas": "",
        })
    return True, ""


def _apartado_pos(engine, usuario: dict, extras_menu: dict[str, dict]):
    """Muestra el catalogo para armar pedidos, poner extras o notas y cobrar"""
    # Inicializamos el estado de sesion del carrito y del ultimo ticket emitido
    if "carrito_unidades" not in st.session_state:
        st.session_state["carrito_unidades"] = []
    if "ticket_recien_cobrado" not in st.session_state:
        st.session_state["ticket_recien_cobrado"] = None

    colGrid, colOrder = st.columns([2.15, 1.2], gap="large")

    # Columna izquierda: filtros y cuadricula de productos disponibles
    with colGrid:
        fCol1, fCol2 = st.columns([1.3, 1])
        with fCol1:
            filtroCat = st.selectbox(
                "Catálogo:",
                options=["todos", "bebida_caliente", "bebida_fria", "reposteria"],
                format_func=lambda k: "Todos los productos" if k == "todos" else menuLabels[k],
                key="pos_filtro_cat",
            )
        with fCol2:
            buscar = st.text_input("Buscar producto:", placeholder="Latte, Frappe, Croissant...", key="pos_buscar_txt")

        dfCat = _catalogo_general(engine, filtroCat)
        # Aplicamos busqueda por nombre o clave si el cajero escribio algo
        if buscar and buscar.strip():
            termino = buscar.strip().lower()
            dfCat = dfCat[
                dfCat["nombre"].astype(str).str.lower().str.contains(termino, na=False)
                | dfCat["clave"].astype(str).str.lower().str.contains(termino, na=False)
            ]

        if dfCat.empty:
            st.info("No se encontraron productos con ese filtro.")
            return

        dfCat = dfCat.reset_index(drop=True)
        dfCat["uid"] = dfCat.apply(lambda r: f"{r['tipo_menu']}_{int(r['id_item'])}", axis=1)

        # Renderizamos las tarjetas de producto en filas de 3 columnas
        colsPorFila = 3
        for inicio in range(0, len(dfCat), colsPorFila):
            filaDf = dfCat.iloc[inicio : inicio + colsPorFila]
            cols = st.columns(colsPorFila)
            for idx, (_, prod) in enumerate(filaDf.iterrows()):
                with cols[idx]:
                    uidP = prod["uid"]
                    stockP = int(prod["stock_unidades"])
                    imgPath = _buscar_imagen_producto(
                        str(prod["tipo_menu"]),
                        prod.get("clave"),
                        int(prod["id_item"]),
                    )
                    st.markdown(
                        _imagen_html(str(imgPath) if imgPath else None, alto=185),
                        unsafe_allow_html=True,
                    )

                    st.markdown(
                        f"""
                        <div class="card-prod-meta">
                            <span class="pill-cat">{pillLabels[prod['tipo_menu']]}</span>
                            <p class="card-prod-titulo">{prod['nombre']}</p>
                            <div class="card-prod-subfila">
                                <p class="card-prod-precio">${float(prod['precio_base']):,.2f}</p>
                                <p class="card-prod-stock">Stock: {stockP}</p>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    cCant, cAdd = st.columns([1.05, 1.55])
                    with cCant:
                        cantSel = st.number_input(
                            "Cant.",
                            min_value=1,
                            max_value=max(1, stockP),
                            value=1,
                            step=1,
                            disabled=(stockP <= 0),
                            label_visibility="collapsed",
                            key=f"cant_{uidP}",
                        )
                    with cAdd:
                        if st.button(
                            "Agregar",
                            key=f"add_{uidP}",
                            type="primary",
                            use_container_width=True,
                            disabled=(stockP <= 0),
                        ):
                            ok, msg = _agregar_unidades(prod, int(cantSel))
                            if not ok:
                                st.warning(msg)
                            else:
                                st.rerun()

    # Columna derecha: resumen de la orden actual, personalizacion y cobro
    with colOrder:
        carrito = st.session_state["carrito_unidades"]
        st.markdown(
            f"""
            <div class="orden-header">
                <span class="orden-titulo">Orden Actual</span>
                <span class="orden-badge">{len(carrito)} {"unidad" if len(carrito) == 1 else "unidades"}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if carrito:
            # Agrupamos las unidades identicas para mostrar cantidad y botones + / -
            gruposOrden = []
            indicesPorGrupo = {}
            for idxU, uni in enumerate(carrito):
                claveG = (uni["menu"], int(uni["id_item"]))
                if claveG not in indicesPorGrupo:
                    indicesPorGrupo[claveG] = []
                    gruposOrden.append(claveG)
                indicesPorGrupo[claveG].append(idxU)

            subBaseTotal = 0.0
            subExtrasTotal = 0.0

            for gIdx, claveG in enumerate(gruposOrden):
                idxsU = indicesPorGrupo[claveG]
                cantG = len(idxsU)
                muestra = carrito[idxsU[0]]
                precioU = float(muestra["precio"])

                exGrupo = 0.0
                for iU in idxsU:
                    exUObjs = [extras_menu[k] for k in carrito[iU].get("extras_keys", []) if k in extras_menu]
                    exGrupo = round(exGrupo + sum(float(x["precio"]) for x in exUObjs), 2)

                baseG = round(precioU * cantG, 2)
                totG = round(baseG + exGrupo, 2)
                subBaseTotal = round(subBaseTotal + baseG, 2)
                subExtrasTotal = round(subExtrasTotal + exGrupo, 2)

                etiquetaCant = f"{cantG}x " if cantG > 1 else ""
                cTit, cMin, cPls, cDel = st.columns([3.5, 0.85, 0.85, 0.85])
                with cTit:
                    st.markdown(
                        f'<div class="item-orden-titulo">{etiquetaCant}{muestra["producto"]} '
                        f'<span class="item-orden-monto">— ${totG:,.2f}</span></div>',
                        unsafe_allow_html=True,
                    )
                with cMin:
                    if st.button("−", key=f"g_min_{gIdx}_{claveG[0]}_{claveG[1]}", help="Quitar 1 unidad"):
                        carrito.pop(idxsU[-1])
                        st.rerun()
                with cPls:
                    if st.button("+", key=f"g_pls_{gIdx}_{claveG[0]}_{claveG[1]}", help="Agregar 1 unidad más"):
                        filaMatch = dfCat[
                            (dfCat["tipo_menu"] == claveG[0]) & (dfCat["id_item"] == claveG[1])
                        ]
                        stockLim = int(filaMatch["stock_unidades"].iloc[0]) if not filaMatch.empty else 999
                        if cantG + 1 > stockLim:
                            st.warning("Sin stock suficiente.")
                        else:
                            carrito.append({
                                "uid": uuid.uuid4().hex[:8],
                                "menu": muestra["menu"],
                                "id_item": int(muestra["id_item"]),
                                "clave": muestra["clave"],
                                "producto": muestra["producto"],
                                "precio": precioU,
                                "extras_keys": [],
                                "notas": "",
                            })
                            st.rerun()
                with cDel:
                    if st.button("✕", key=f"g_del_{gIdx}_{claveG[0]}_{claveG[1]}", help="Quitar todas estas unidades"):
                        for iU in sorted(idxsU, reverse=True):
                            carrito.pop(iU)
                        st.rerun()

                # Si pidieron dos o mas del mismo abrimos cada pieza aparte para ponerles extras distintos
                if cantG >= 2:
                    st.markdown(
                        '<div class="item-orden-sub">2+ unidades detectadas · Personaliza cada unidad por separado</div>',
                        unsafe_allow_html=True,
                    )
                    for nU, iU in enumerate(idxsU, start=1):
                        uniObj = carrito[iU]
                        uidU = uniObj["uid"]
                        exULista = [extras_menu[k]["nombre"] for k in uniObj.get("extras_keys", []) if k in extras_menu]
                        resumenU = ", ".join(exULista) if exULista else "Sin extras"
                        if uniObj.get("notas", "").strip():
                            resumenU += f" · Nota: {uniObj['notas'].strip()}"

                        with st.expander(f"Unidad #{nU}: {resumenU}"):
                            nuevasEx = st.multiselect(
                                f"Extras unidad #{nU}:",
                                options=list(extras_menu.keys()),
                                default=[k for k in uniObj.get("extras_keys", []) if k in extras_menu],
                                key=f"ex_u_{uidU}",
                            )
                            nuevaNt = st.text_input(
                                f"Nota unidad #{nU}:",
                                value=uniObj.get("notas", ""),
                                placeholder="Ej. Sin azúcar, extra caliente",
                                key=f"nt_u_{uidU}",
                            )
                            uniObj["extras_keys"] = nuevasEx
                            uniObj["notas"] = nuevaNt
                else:
                    uniObj = carrito[idxsU[0]]
                    uidU = uniObj["uid"]
                    exSLista = [extras_menu[k]["nombre"] for k in uniObj.get("extras_keys", []) if k in extras_menu]
                    resumenS = ", ".join(exSLista) if exSLista else "Sin extras"
                    if uniObj.get("notas", "").strip():
                        resumenS += f" · Nota: {uniObj['notas'].strip()}"

                    with st.expander(f"Extras / notas · {resumenS}"):
                        nuevasEx = st.multiselect(
                            "Extras y leches:",
                            options=list(extras_menu.keys()),
                            default=[k for k in uniObj.get("extras_keys", []) if k in extras_menu],
                            key=f"ex_s_{uidU}",
                        )
                        nuevaNt = st.text_input(
                            "Nota de preparación:",
                            value=uniObj.get("notas", ""),
                            placeholder="Ej. Sin azúcar, extra caliente",
                            key=f"nt_s_{uidU}",
                        )
                        uniObj["extras_keys"] = nuevasEx
                        uniObj["notas"] = nuevaNt
                st.divider()

            # Mostramos el desglose de subtotales y total final a cobrar
            totalPagar = round(subBaseTotal + subExtrasTotal, 2)
            st.markdown(
                f"""
                <div class="fila-resumen"><span>Subtotal Base</span><span>${subBaseTotal:,.2f}</span></div>
                <div class="fila-resumen"><span>Subtotal Extras</span><span>${subExtrasTotal:,.2f}</span></div>
                <div class="fila-total"><span>TOTAL</span><span>${totalPagar:,.2f}</span></div>
                """,
                unsafe_allow_html=True,
            )

            cCobrar, cLimpiar = st.columns([2.2, 1])
            with cCobrar:
                cobrarBtn = st.button("Cobrar y Emitir Ticket", type="primary", use_container_width=True, key="btn_cobrar_pos")
            with cLimpiar:
                if st.button("Vaciar", type="secondary", use_container_width=True, key="btn_vaciar_pos"):
                    st.session_state["carrito_unidades"] = []
                    st.rerun()

            # Procesamos el cobro al presionar el boton principal
            if cobrarBtn:
                unidadesListas = []
                for u in carrito:
                    exObjs = [extras_menu[k] for k in u.get("extras_keys", []) if k in extras_menu]
                    unidadesListas.append({
                        "menu": u["menu"],
                        "id_item": int(u["id_item"]),
                        "clave": u["clave"],
                        "producto": u["producto"],
                        "precio": float(u["precio"]),
                        "extras": exObjs,
                        "notas": (u.get("notas") or "").strip(),
                    })
                try:
                    res = _cobrar_unidades(engine, usuario, unidadesListas)
                    st.session_state["ticket_recien_cobrado"] = {
                        "folio": res["folio"],
                        "texto": _ticket(res),
                    }
                    st.session_state["carrito_unidades"] = []
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al cobrar: {error_pg(e)}")

        # Si ya se cobro una orden mostramos el ticket con opciones de descarga e impresion
        elif st.session_state.get("ticket_recien_cobrado"):
            tInfo = st.session_state["ticket_recien_cobrado"]
            st.success(f"Venta concluida · Folio {tInfo['folio']}")
            st.markdown("#### Ticket Generado")
            st.code(tInfo["texto"], language="text")

            bDl, bImp = st.columns(2)
            with bDl:
                st.download_button(
                    "Descargar (.txt)",
                    data=tInfo["texto"].encode("utf-8"),
                    file_name=f"{tInfo['folio']}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            with bImp:
                _boton_imprimir_ticket(tInfo["texto"], f"pos_{tInfo['folio']}")

            if st.button("Nueva venta", type="primary", use_container_width=True, key="btn_nueva_venta_pos"):
                st.session_state["ticket_recien_cobrado"] = None
                st.rerun()
        else:
            st.info("Selecciona cantidad y presiona **Agregar** en cualquier producto.")

def _apartado_ventas(engine, usuario: dict, extras_menu: dict[str, dict]):
    """Deja revisar tickets hechos, cambiar extras o notas y cancelar ventas"""
    
    # obtiene la fecha de hoy para armar el filtro predeterminado
    hoyStr = datetime.now().strftime("%d/%m/%Y")

    # consulta en postgresql todas las ventas registradas por el cajero en sesion
    try:
        dfVentas = _consultar_ventas_cajero(engine, int(usuario["id_empleado"]))
    except Exception as e:
        st.error(f"No se pudieron consultar las ventas: {error_pg(e)}")
        return

    if dfVentas.empty:
        st.markdown("## Registros de Ventas")
        st.info("Aún no tienes ventas registradas con tu sesión actual.")
        return

    # da formato legible a las fechas para filtrar y mostrar en la tabla
    dfVentas = dfVentas.copy()
    dfVentas["fecha_dt"] = pd.to_datetime(dfVentas["fecha_hora"], errors="coerce")
    dfVentas["fecha_solo"] = dfVentas["fecha_dt"].dt.strftime("%d/%m/%Y")
    dfVentas["fecha_str"] = dfVentas["fecha_dt"].dt.strftime("%d/%m/%Y %H:%M")

    # arma la lista de fechas disponibles poniendo hoy y todas al principio
    fechasUnicas = sorted(dfVentas["fecha_solo"].dropna().unique().tolist(), reverse=True)
    opcionesFecha = [f"Hoy: {hoyStr}", "Todas las fechas"] + [f for f in fechasUnicas if f != hoyStr]

    hCol1, hCol2 = st.columns([2.3, 1.1])
    with hCol1:
        st.markdown("## Registros de Ventas")
        st.caption(f"Consulta el historial de tus tickets · {usuario['nombre']}")
    with hCol2:
        fechaSel = st.selectbox("Fecha:", options=opcionesFecha, key="ventas_fecha_sel")

    # filtra los registros segun la fecha elegida en el selector
    dfFilt = dfVentas.copy()
    if fechaSel.startswith("Hoy: "):
        dfFilt = dfFilt[dfFilt["fecha_solo"] == hoyStr]
    elif fechaSel != "Todas las fechas":
        dfFilt = dfFilt[dfFilt["fecha_solo"] == fechaSel]

    #aplica busqueda por coincidencia de texto en folio o nombre de producto
    qVenta = st.text_input(
        "Buscar por folio o producto:",
        placeholder="Buscar por folio o producto (ej. tkt-0433, Cappuccino, Brownie)...",
        label_visibility="collapsed",
        key="ventas_buscar_q",
    )
    if qVenta and qVenta.strip():
        t = qVenta.strip().lower()
        dfFilt = dfFilt[
            dfFilt["folio"].astype(str).str.lower().str.contains(t, na=False)
            | dfFilt["producto"].astype(str).str.lower().str.contains(t, na=False)
        ]

    # calcula los indicadores principales del filtro activo
    nTickets = int(dfFilt["folio"].nunique())
    nProductos = int(dfFilt["cantidad"].sum()) if not dfFilt.empty else 0
    totalRecaudado = float(dfFilt["subtotal_linea"].sum()) if not dfFilt.empty else 0.0

    # muestra las tres tarjetas de resumen (tickets, productos y total recaudado)
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-icon">🧾</div>
                <div>
                    <p class="kpi-valor">{nTickets}</p>
                    <p class="kpi-label">Tickets</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-icon">☕</div>
                <div>
                    <p class="kpi-valor">{nProductos}</p>
                    <p class="kpi-label">Productos</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-icon">$</div>
                <div>
                    <p class="kpi-valor">${totalRecaudado:,.2f}</p>
                    <p class="kpi-label">Recaudado</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if dfFilt.empty:
        st.info(f"No hay ventas registradas para **{fechaSel}**. Cambia a **Todas las fechas** para ver tu historial completo.")
        return

    # agrupa las lineas por folio para mostrar una fila resumida por cada ticket
    resumenFolios = (
        dfFilt.groupby("folio", sort=False, as_index=False)
        .agg(
            fecha_hora=("fecha_str", "first"),
            productos=("producto", lambda s: ", ".join(pd.unique(s))),
            unidades=("cantidad", "sum"),
            total=("subtotal_linea", "sum"),
            ref_mongo=("id_mongo", "first"),
        )
    )
    foliosList = resumenFolios["folio"].tolist()

    # mantiene sincronizado el folio seleccionado entre los botones de fila y el selectbox
    if "ventas_folio_activo" not in st.session_state or st.session_state["ventas_folio_activo"] not in foliosList:
        st.session_state["ventas_folio_activo"] = foliosList[0]

    def _on_cambio_folio_select():
        st.session_state["ventas_folio_activo"] = st.session_state["ventas_folio_select_widget"]

    st.session_state["ventas_folio_select_widget"] = st.session_state["ventas_folio_activo"]
    folioSel = st.session_state["ventas_folio_activo"]

    # divide la vista en listado de tickets a la izquierda y panel de detalle a la derecha
    colTabla, colDetalle = st.columns([1.88, 1.12], gap="large")

    with colTabla:
        st.markdown('<div class="ventas-board">', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="ventas-head-row">
                <div>Folio</div>
                <div>Fecha / Hora</div>
                <div>Producto</div>
                <div>Total</div>
                <div>Estado</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # dibuja cada fila del historial con boton para inspeccionar ese ticket
        for idxR, (_, filaF) in enumerate(resumenFolios.iterrows()):
            fCod = str(filaF["folio"])
            esActiva = fCod == folioSel
            claseFila = "ventas-data-row activa" if esActiva else "ventas-data-row"

            cRowHtml, cRowBtn = st.columns([8.6, 1.4])
            with cRowHtml:
                st.markdown(
                    f"""
                    <div class="{claseFila}">
                        <div style="font-weight:700;">{fCod}</div>
                        <div style="color:#6D4C41;font-size:12.5px;">{filaF['fecha_hora']}</div>
                        <div style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{filaF['productos']}</div>
                        <div style="font-weight:700;">${float(filaF['total']):,.2f}</div>
                        <div><span class="pill-estado-ok">Pagado</span></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with cRowBtn:
                st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
                etiquetaBtn = "Activo" if esActiva else "Ver"
                if st.button(
                    etiquetaBtn,
                    key=f"btn_sel_fila_{idxR}_{fCod}",
                    type="primary" if esActiva else "secondary",
                    use_container_width=True,
                ):
                    st.session_state["ventas_folio_activo"] = fCod
                    st.session_state["ventas_folio_select_widget"] = fCod
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

        # controles inferiores para cambiar de folio o activar modo edicion / eliminacion
        cSelF, cAcc1, cAcc2 = st.columns([1.55, 1.05, 1.05])
        with cSelF:
            st.selectbox(
                "Folio:",
                options=foliosList,
                key="ventas_folio_select_widget",
                on_change=_on_cambio_folio_select,
            )
        with cAcc1:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            if st.button("Editar extras", type="secondary", use_container_width=True, key="btn_modo_editar"):
                st.session_state["ventas_modo_accion"] = "editar"
                st.rerun()
        with cAcc2:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            if st.button("Eliminar", type="primary", use_container_width=True, key="btn_modo_eliminar"):
                st.session_state["ventas_modo_accion"] = "eliminar"
                st.rerun()

    # recupera las lineas sql del ticket seleccionado y busca su documento en mongodb
    folioSel = st.session_state["ventas_folio_activo"]
    dfFolio = dfFilt[dfFilt["folio"] == folioSel].reset_index(drop=True)
    idMongoActual = None
    validM = dfFolio["id_mongo"].dropna()
    if not validM.empty and str(validM.iloc[0]).strip() != "":
        idMongoActual = str(validM.iloc[0]).strip()

    docMongo = _obtener_doc_mongo(idMongoActual, folioSel)
    notasPorUnidad = {}
    extrasPorUnidad = {}
    notasGenerales = ""
    extrasGenerales = set()

    # reconstruye extras y notas desde los distintos formatos guardados en mongodb
    if docMongo:
        notasGenerales = str(docMongo.get("notas_extra") or "")
        if docMongo.get("detalle_extras_mongo"):
            exList, ntDet = _separar_extras_y_nota(str(docMongo["detalle_extras_mongo"]))
            if ntDet and not notasGenerales:
                notasGenerales = ntDet
            for parte in exList:
                parsed = _parsear_extra_texto(parte)
                if parsed:
                    extrasGenerales.add(parsed[0].strip().lower())
                    _registrar_extra_en_mapa(extras_menu, parsed[0], parsed[1])
        for ex in docMongo.get("extras_detalle", []):
            if isinstance(ex, dict) and "nombre" in ex:
                exLim, _ = _separar_extras_y_nota(str(ex["nombre"]))
                if exLim:
                    extrasGenerales.add(exLim[0].strip().lower())
                    _registrar_extra_en_mapa(extras_menu, exLim[0], float(ex.get("precio") or 0.0))
        for exS in docMongo.get("extras") or []:
            exList, ntS = _separar_extras_y_nota(str(exS))
            if ntS and not notasGenerales:
                notasGenerales = ntS
            for parte in exList:
                parsed = _parsear_extra_texto(parte)
                if parsed:
                    extrasGenerales.add(parsed[0].strip().lower())
                    _registrar_extra_en_mapa(extras_menu, parsed[0], parsed[1])
        
        # extrae los extras y notas individuales cuando el ticket tiene varias unidades
        for uM in docMongo.get("unidades", []):
            if isinstance(uM, dict) and "num_unidad" in uM:
                numU = int(uM["num_unidad"])
                notaUVal = str(uM.get("notas_extra") or "")
                conjU = set()
                if uM.get("detalle_extras_mongo"):
                    exListU, ntUDet = _separar_extras_y_nota(str(uM["detalle_extras_mongo"]))
                    if ntUDet and not notaUVal:
                        notaUVal = ntUDet
                    for parte in exListU:
                        parsed = _parsear_extra_texto(parte)
                        if parsed:
                            conjU.add(parsed[0].strip().lower())
                            _registrar_extra_en_mapa(extras_menu, parsed[0], parsed[1])
                for ex in uM.get("extras_detalle", []):
                    if isinstance(ex, dict) and "nombre" in ex:
                        exLim, _ = _separar_extras_y_nota(str(ex["nombre"]))
                        if exLim:
                            conjU.add(exLim[0].strip().lower())
                            _registrar_extra_en_mapa(extras_menu, exLim[0], float(ex.get("precio") or 0.0))
                notasPorUnidad[numU] = notaUVal
                extrasPorUnidad[numU] = conjU

    # arma la estructura de conceptos para generar el ticket imprimible y descargable
    itemsTicket = []
    for idxR, (_, r) in enumerate(dfFolio.iterrows(), start=1):
        nombresExU = extrasPorUnidad.get(idxR) if idxR in extrasPorUnidad else extrasGenerales
        exList = [v for v in extras_menu.values() if v["nombre"].strip().lower() in nombresExU]
        notaU = notasPorUnidad.get(idxR) if idxR in notasPorUnidad else notasGenerales
        itemsTicket.append({
            "producto": r["producto"],
            "menu": r["tipo_menu"],
            "cantidad": int(r["cantidad"]),
            "precio": float(r["precio_base_unitario"]),
            "extras": exList,
            "notas": (notaU or "").strip() or "Ninguna",
        })

    fechaFmt = pd.to_datetime(dfFolio["fecha_hora"].iloc[0]).strftime("%d/%m/%Y %H:%M:%S")
    baseSum = float(dfFolio["subtotal_base"].sum())
    extrasSum = float(dfFolio["subtotal_extras"].sum())
    totalSum = float(dfFolio["subtotal_linea"].sum())

    ticketTxt = _ticket({
        "folio": folioSel,
        "fecha": fechaFmt,
        "empleado": usuario["nombre"],
        "id_empleado": int(usuario["id_empleado"]),
        "items": itemsTicket,
        "base": baseSum,
        "extra_total": extrasSum,
        "total": totalSum,
        "id_mongo": idMongoActual,
    })

    modoAccion = st.session_state.get("ventas_modo_accion", "ver")

    with colDetalle:
        
        #construye el desglose visual de productos, extras y notas del ticket
        lineasResumenHtml = ""
        for it in itemsTicket:
            exTxt = ", ".join(x["nombre"] for x in it["extras"]) if it["extras"] else "Sin extras"
            ntTxt = f" · Nota: {it['notas']}" if it["notas"] and it["notas"] != "Ninguna" else ""
            subIt = it["precio"] * it["cantidad"] + sum(x["precio"] for x in it["extras"]) * it["cantidad"]
            lineasResumenHtml += (
                f'<div class="detalle-linea">'
                f'<div><strong>{it["cantidad"]}x {it["producto"]}</strong><br>'
                f'<span style="font-size:12px;color:#795548;">{exTxt}{ntTxt}</span></div>'
                f'<strong>${subIt:,.2f}</strong>'
                f'</div>'
            )

        st.markdown(
            f"""
            <div class="detalle-ticket-card">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <span style="font-weight:700;color:#5D4037;">Detalle del Ticket</span>
                    <span class="badge-pagado">Pagado</span>
                </div>
                <div class="detalle-folio-big">{folioSel}</div>
                <div class="detalle-meta">{fechaFmt} · {usuario['nombre']}</div>
                {lineasResumenHtml}
                <div class="fila-resumen" style="margin-top:10px;"><span>Extras</span><span>${extrasSum:,.2f}</span></div>
                <div class="detalle-total-fila"><span>Total</span><span>${totalSum:,.2f}</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        #botones para descargar el comprobante en txt o mandarlo a imprimir
        st.markdown("")
        bDesc, bImp = st.columns(2)
        with bDesc:
            st.download_button(
                "Descargar",
                data=ticketTxt.encode("utf-8"),
                file_name=f"{folioSel}.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with bImp:
            _boton_imprimir_ticket(ticketTxt, f"hist_{folioSel}")

        if modoAccion == "editar":
            subMsg = (
                f"Ticket con {len(dfFolio)} productos: personaliza cada uno por separado."
                if len(dfFolio) > 1
                else f"Personaliza los extras y notas de {folioSel}."
            )
            st.markdown(
                f"""
                <div class="editar-panel-header">
                    <p class="editar-panel-titulo">Editar extras y notas</p>
                    <p class="editar-panel-sub">{subMsg}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.form(f"form_editar_multi_{folioSel}"):
                edicionesInputs = []
                for idxR, (_, r) in enumerate(dfFolio.iterrows(), start=1):
                    nombresExU = extrasPorUnidad.get(idxR) if idxR in extrasPorUnidad else extrasGenerales
                    defKeysU = [k for k, v in extras_menu.items() if v["nombre"].strip().lower() in nombresExU]
                    notaDefU = notasPorUnidad.get(idxR) if idxR in notasPorUnidad else notasGenerales

                    st.markdown(
                        f'<div class="editar-unidad-tag">#{idxR} · {int(r["cantidad"])}x {r["producto"]}</div>',
                        unsafe_allow_html=True,
                    )

                    exSelU = st.multiselect(
                        f"Extras #{idxR}:",
                        options=list(extras_menu.keys()),
                        default=defKeysU,
                        key=f"ed_ex_{folioSel}_{idxR}",
                    )
                    ntSelU = st.text_input(
                        f"Nota #{idxR}:",
                        value=notaDefU or "",
                        placeholder="Ej. Sin azúcar, mucho hielo...",
                        key=f"ed_nt_{folioSel}_{idxR}",
                    )
                    edicionesInputs.append({
                        "ex_keys": exSelU,
                        "notas": ntSelU,
                    })

                cSv, cCl = st.columns(2)
                with cSv:
                    guardarBtn = st.form_submit_button("Guardar cambios", type="primary", use_container_width=True)
                with cCl:
                    cerrarEdBtn = st.form_submit_button("Cerrar", use_container_width=True)

            if cerrarEdBtn:
                st.session_state["ventas_modo_accion"] = "ver"
                st.rerun()

            if guardarBtn:
                edicionesListas = [
                    {
                        "extras_objs": [extras_menu[k] for k in itemEd["ex_keys"] if k in extras_menu],
                        "notas": itemEd["notas"].strip(),
                    }
                    for itemEd in edicionesInputs
                ]
                try:
                    _actualizar_venta_cajero_unidades(
                        engine,
                        usuario,
                        folioSel,
                        idMongoActual,
                        dfFolio,
                        edicionesListas,
                    )
                    st.session_state["ventas_modo_accion"] = "ver"
                    st.success(f"Ticket {folioSel} actualizado en PostgreSQL, MongoDB y CSV.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al actualizar: {error_pg(e)}")

        elif modoAccion == "eliminar":
            st.markdown(
                f"""
                <div class="confirm-eliminar-box">
                    <p class="confirm-eliminar-titulo">Confirmar eliminación · {folioSel}</p>
                    <p class="confirm-eliminar-texto">
                        Se devolverán las unidades al inventario y el ticket se eliminará de
                        <strong>PostgreSQL</strong>, <strong>MongoDB</strong> y el <strong>CSV</strong>.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            cDelOk, cDelNo = st.columns(2)
            with cDelOk:
                if st.button("Sí, eliminar", type="primary", use_container_width=True, key=f"conf_del_{folioSel}"):
                    try:
                        _eliminar_venta_completa(engine, folioSel, dfFolio, idMongoActual)
                        st.session_state["ventas_modo_accion"] = "ver"
                        st.session_state.pop("ventas_folio_activo", None)
                        st.success(f"Ticket {folioSel} eliminado correctamente.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al eliminar: {error_pg(e)}")
            with cDelNo:
                if st.button("Cancelar", type="secondary", use_container_width=True, key=f"canc_del_{folioSel}"):
                    st.session_state["ventas_modo_accion"] = "ver"
                    st.rerun()
                    
                    
def _desglosar_extras_mongo(documento: dict) -> list[dict]:
    """Acomoda los extras que vienen de mongo en una lista facil de mostrar"""
    if isinstance(documento.get("extras_detalle"), list) and documento["extras_detalle"]:
        return documento["extras_detalle"]

    textoHistorico = str(documento.get("detalle_extras_mongo") or "").strip()
    if not textoHistorico:
        return []

    exList, _ = _separar_extras_y_nota(textoHistorico)
    resultado = []
    for parte in exList:
        parsed = _parsear_extra_texto(parte)
        if parsed:
            resultado.append({"nombre": parsed[0].capitalize(), "precio": parsed[1]})
    return resultado


def _vista_ventas(engine):
    """Muestra los numeros generales de ventas, graficas y los extras pedidos"""
    st.subheader("Ventas e Ingresos")

    #Etiquetas visibles para el selector de categoria de menu
    etiquetasMenu = {
        "Todos": "Todos los menús",
        "bebida_caliente": "Café Caliente",
        "bebida_fria": "Café Frío",
        "reposteria": "Repostería",
    }
    filtro = st.selectbox(
        "Categoría de menú:",
        options=list(etiquetasMenu.keys()),
        format_func=lambda clave: etiquetasMenu[clave],
        key="ger_filtro_menu_ventas",
    )

    #Consultamos el detalle de ventas uniendo pedidos, empleados y catalogos de menu
    with engine.connect() as conn:
        df = pd.read_sql(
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

    #Filtramos el DataFrame si el usuario eligio una categoria especifica
    if not df.empty and filtro != "Todos":
        df = df[df["menu"] == filtro]

    #Calculamos los indicadores principales a partir de los registros filtrados
    ticketsTotales = int(df["id_pedido"].nunique()) if not df.empty else 0
    extrasTotales = float(df["subtotal_extras"].sum()) if not df.empty else 0.0
    ingresosTotales = float(df["subtotal_linea"].sum()) if not df.empty else 0.0

    #Renderizamos las tres tarjetas de KPI superiores
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f"""
            <div class="tarjeta-kpi">
                <div class="tarjeta-kpi-titulo">Tickets emitidos</div>
                <div class="tarjeta-kpi-valor">{ticketsTotales}</div>
            </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
            <div class="tarjeta-kpi-matcha">
                <div class="tarjeta-kpi-titulo">Ingresos por extras</div>
                <div class="tarjeta-kpi-valor">${extrasTotales:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
            <div class="tarjeta-destacada">
                <div style="font-size:13px;opacity:0.92;margin-bottom:6px;">Ingresos totales</div>
                <div style="font-size:28px;font-weight:800;">${ingresosTotales:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    #Salimos temprano si no hay ventas para el filtro seleccionado
    if df.empty:
        st.info("Sin registros de ventas.")
        return

    #Preparamos una copia con nombres legibles y etiquetas por defecto para visualizacion
    nombresBonitos = {
        "bebida_caliente": "Café Caliente",
        "bebida_fria": "Café Frío",
        "reposteria": "Repostería",
    }
    tablaVisual = df.drop(columns=["id_pedido"]).copy()
    tablaVisual["menu"] = tablaVisual["menu"].replace(nombresBonitos)
    tablaVisual["id_mongo"] = tablaVisual["id_mongo"].fillna("Sin extras")

    #Mostramos la tabla estilizada del historial de ventas
    st.markdown("#### Historial de ventas")
    st.dataframe(
        _estilizar_tabla(tablaVisual),
        use_container_width=True,
        hide_index=True,
        column_config={
            "id_detalle": st.column_config.NumberColumn("Núm.", format="%d"),
            "folio": st.column_config.TextColumn("Folio"),
            "fecha_hora": st.column_config.DatetimeColumn("Fecha y hora", format="DD/MM/YYYY HH:mm"),
            "empleado": st.column_config.TextColumn("Atendió"),
            "menu": st.column_config.TextColumn("Categoría"),
            "producto": st.column_config.TextColumn("Producto"),
            "cantidad": st.column_config.NumberColumn("Cant.", format="%d"),
            "subtotal_base": st.column_config.NumberColumn("Base", format="$%.2f"),
            "subtotal_extras": st.column_config.NumberColumn("Extras", format="$%.2f"),
            "subtotal_linea": st.column_config.NumberColumn("Total", format="$%.2f"),
            "id_mongo": st.column_config.TextColumn("Referencia"),
        },
    )

    st.markdown("<br>", unsafe_allow_html=True)
    g1, g2 = st.columns([1.35, 1])

    #Grafica horizontal con los 12 productos que generan mayores ingresos
    with g1:
        dfProd = tablaVisual.groupby("producto", as_index=False)["subtotal_linea"].sum().sort_values("subtotal_linea", ascending=True)
        figProd = px.bar(
            dfProd.tail(12),
            x="subtotal_linea",
            y="producto",
            orientation="h",
            title="Productos más vendidos",
            color="subtotal_linea",
            color_continuous_scale=["#E6B89C", "#C87D55", "#6F4E37"],
            labels={"subtotal_linea": "Ingresos ($)", "producto": ""},
        )
        figProd.update_layout(
            paper_bgcolor="#FFFDFB",
            plot_bgcolor="#FFFDFB",
            coloraxis_showscale=False,
            margin=dict(t=50, b=20, l=10, r=20),
        )
        st.plotly_chart(figProd, use_container_width=True)

    #Grafica de dona con la participacion en ingresos por categoria de menu
    with g2:
        dfMenu = tablaVisual.groupby("menu", as_index=False)["subtotal_linea"].sum()
        figMenu = px.pie(
            dfMenu,
            names="menu",
            values="subtotal_linea",
            title="Participación por menú",
            hole=0.52,
            color="menu",
            color_discrete_map={
                "Café Caliente": "#6F4E37",
                "Café Frío": "#C87D55",
                "Repostería": "#6B8E6E",
            },
        )
        figMenu.update_traces(textposition="inside", textinfo="percent+label")
        figMenu.update_layout(
            paper_bgcolor="#FFFDFB",
            showlegend=False,
            margin=dict(t=50, b=20, l=20, r=20),
        )
        st.plotly_chart(figMenu, use_container_width=True)

    st.markdown("---")
    st.subheader("Extras y Complementos")

    cliente = None
    try:
        cliente, coleccion = mongo_col()

        #Agregamos en MongoDB el conteo de extras tanto si vienen como arreglo como si vienen separados por '|'
        pipelineExtras = [
            {
                "$match": {
                    "$or": [
                        {"detalle_extras_mongo": {"$exists": True, "$ne": ""}},
                        {"extras_detalle": {"$exists": True, "$ne": []}},
                    ]
                }
            },
            {
                "$project": {
                    "items": {
                        "$cond": [
                            {"$isArray": "$extras_detalle"},
                            "$extras_detalle.nombre",
                            {"$split": ["$detalle_extras_mongo", "|"]},
                        ]
                    }
                }
            },
            {"$unwind": "$items"},
            {"$project": {"extra_limpio": {"$trim": {"input": "$items"}}}},
            {"$match": {"extra_limpio": {"$ne": ""}}},
            {
                "$group": {
                    "_id": "$extra_limpio",
                    "veces_pedido": {"$sum": 1},
                }
            },
            {"$sort": {"veces_pedido": -1}},
        ]
        datosAgregados = list(coleccion.aggregate(pipelineExtras))

        colRanking, colGrafica = st.columns([1, 1.45], gap="large")

        #Tabla con el ranking completo de complementos solicitados
        with colRanking:
            st.markdown("#### Complementos más pedidos")
            if datosAgregados:
                tablaExtras = pd.DataFrame(datosAgregados).rename(columns={"_id": "extra"})
                tablaExtras["extra"] = tablaExtras["extra"].str.capitalize()
                st.dataframe(
                    _estilizar_tabla(tablaExtras),
                    use_container_width=True,
                    hide_index=True,
                    height=380,
                    column_config={
                        "extra": st.column_config.TextColumn("Complemento"),
                        "veces_pedido": st.column_config.NumberColumn("Pedidos", format="%d"),
                    },
                )
            else:
                st.info("No hay complementos registrados todavía.")

        #Grafica de barras con los 10 extras mas pedidos
        with colGrafica:
            st.markdown("#### Top 10 más solicitados")
            if datosAgregados:
                paletaCafeteria = ["#6F4E37", "#C87D55", "#6B8E6E", "#D4A373", "#C97A7E", "#8D6E63"]
                figExtras = px.bar(
                    tablaExtras.head(10),
                    x="extra",
                    y="veces_pedido",
                    color="extra",
                    color_discrete_sequence=paletaCafeteria,
                    labels={"extra": "", "veces_pedido": "Cantidad de pedidos"},
                )
                figExtras.update_layout(
                    height=380,
                    paper_bgcolor="#FFFDFB",
                    plot_bgcolor="#FFFDFB",
                    showlegend=False,
                    margin=dict(t=20, b=20, l=10, r=10),
                )
                st.plotly_chart(figExtras, use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### Detalle de extras por ticket")

        #Obtenemos las referencias base de MongoDB sin duplicados ni sufijos de unidad
        idsDisponibles = []
        vistosRef = set()
        for rawRef in df["id_mongo"].dropna().tolist():
            refLimpia = str(rawRef).strip().split("#")[0]
            if refLimpia and refLimpia not in vistosRef:
                vistosRef.add(refLimpia)
                idsDisponibles.append(refLimpia)

        if not idsDisponibles:
            st.info("No hay tickets con extras registrados en este filtro.")
        else:
            idElegido = st.selectbox(
                "Selecciona la referencia del ticket:",
                options=idsDisponibles,
                key="sel_mongo_ventas",
            )
            #Consultamos el documento correspondiente en MongoDB para mostrar su desglose
            documento = coleccion.find_one(
                {"id_mongo": idElegido},
                {
                    "_id": 0,
                    "id_mongo": 1,
                    "folio": 1,
                    "fecha_hora": 1,
                    "nombre_producto": 1,
                    "detalle_extras_mongo": 1,
                    "extras_detalle": 1,
                    "notas_extra": 1,
                    "estado": 1,
                },
            )
            if documento:
                #Respaldamos el nombre del producto desde SQL si el documento no lo trae directo
                filasSql = df[df["id_mongo"].fillna("").astype(str).str.startswith(idElegido)]
                productoMostrar = documento.get("nombre_producto") or (
                    filasSql["producto"].iloc[0] if not filasSql.empty else "Producto"
                )
                listaExtras = _desglosar_extras_mongo(documento)

                docIzq, docDer = st.columns([1, 1.2])
                #Tarjeta con datos generales y notas del pedido
                with docIzq:
                    st.markdown(f"""
                        <div class="caja-documento">
                            <div class="tarjeta-kpi-titulo">Resumen del pedido</div>
                            <div class="dato-item"><strong>Referencia:</strong> {idElegido}</div>
                            <div class="dato-item"><strong>Folio de ticket:</strong> {documento.get("folio", "Sin folio")}</div>
                            <div class="dato-item"><strong>Fecha y hora:</strong> {documento.get("fecha_hora", "Sin fecha")}</div>
                            <div class="dato-item"><strong>Producto:</strong> {productoMostrar}</div>
                            <div class="dato-item"><strong>Notas del cliente:</strong> {documento.get("notas_extra") or "Sin notas"}</div>
                        </div>
                    """, unsafe_allow_html=True)
                #Tabla con los extras incluidos o aviso si solo hubo notas
                with docDer:
                    if listaExtras:
                        dfDetalleDoc = pd.DataFrame(listaExtras)
                        st.dataframe(
                            _estilizar_tabla(dfDetalleDoc),
                            use_container_width=True,
                            hide_index=True,
                            column_config={
                                "nombre": st.column_config.TextColumn("Extra incluido"),
                                "precio": st.column_config.NumberColumn("Precio", format="$%.2f"),
                            },
                        )
                    else:
                        st.info("Este pedido solo registró notas, sin extras adicionales.")
            else:
                st.warning("No se encontró el detalle de este ticket.")

    except Exception as exc:
        st.error(f"Error al consultar complementos: {exc}")
    finally:
        # Cerramos la conexion de MongoDB pase lo que pase
        if cliente is not None:
            cliente.close()


def _vista_productos(engine):
    """Muestra los productos y deja agregar, editar, surtir o quitar cosas del menu"""
    st.subheader("Carta de Productos y Almacén")

    # mapea cada categoria del menu con su tabla fisica en postgresql y su llave primaria
    tablasInfo = {
        "bebida_caliente": {
            "tabla": "public.bebidas_calientes",
            "col_id": "id_bebida_caliente",
            "etiqueta": "Café Caliente",
            "ejemplo": "CAL-011",
        },
        "bebida_fria": {
            "tabla": "public.bebidas_frias",
            "col_id": "id_bebida_fria",
            "etiqueta": "Café Frío",
            "ejemplo": "FRI-011",
        },
        "reposteria": {
            "tabla": "public.reposteria",
            "col_id": "id_reposteria",
            "etiqueta": "Repostería",
            "ejemplo": "REP-011",
        },
    }

    # consulta y unifica los productos de las tres tablas del menu en un solo dataframe
    with engine.connect() as conn:
        dfCat = pd.read_sql(
            text("""
                SELECT
                    'bebida_caliente' AS categoria,
                    id_bebida_caliente AS id_item,
                    clave,
                    nombre,
                    precio_base,
                    stock_unidades
                FROM public.bebidas_calientes
                UNION ALL
                SELECT
                    'bebida_fria' AS categoria,
                    id_bebida_fria AS id_item,
                    clave,
                    nombre,
                    precio_base,
                    stock_unidades
                FROM public.bebidas_frias
                UNION ALL
                SELECT
                    'reposteria' AS categoria,
                    id_reposteria AS id_item,
                    clave,
                    nombre,
                    precio_base,
                    stock_unidades
                FROM public.reposteria
                ORDER BY categoria, id_item;
            """),
            conn,
        )

    # calcula los indicadores generales de inventario y valorizacion en barra
    totalArticulos = len(dfCat)
    unidadesTotales = int(dfCat["stock_unidades"].sum()) if not dfCat.empty else 0
    valorAlmacen = float((dfCat["precio_base"] * dfCat["stock_unidades"]).sum()) if not dfCat.empty else 0.0
    alertasStock = int((dfCat["stock_unidades"] < 10).sum()) if not dfCat.empty else 0

    # dibuja la franja superior estilo pizarra con el resumen rapido del almacen
    st.markdown(f"""
        <div class="franja-pizarra">
            <div class="pizarra-bloque">
                <div class="pizarra-etiqueta">Variedades en carta</div>
                <div class="pizarra-dato">{totalArticulos} productos</div>
            </div>
            <div class="pizarra-bloque">
                <div class="pizarra-etiqueta">Unidades en existencia</div>
                <div class="pizarra-dato">{unidadesTotales} uds.</div>
            </div>
            <div class="pizarra-bloque">
                <div class="pizarra-etiqueta">Valor en barra</div>
                <div class="pizarra-dato">${valorAlmacen:,.2f}</div>
            </div>
            <div class="pizarra-bloque">
                <div class="pizarra-etiqueta">Por reabastecer (&lt;10)</div>
                <div class="pizarra-dato">{alertasStock} ítems</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # divide la vista en la vitrina de tarjetas a la izquierda y el panel crud a la derecha
    colVitrina, colEstacion = st.columns([1.45, 1], gap="large")

    with colVitrina:
        st.markdown("#### Vitrina de Menú")
        catVista = st.radio(
            "Explorar carta:",
            options=["bebida_caliente", "bebida_fria", "reposteria"],
            format_func=lambda k: tablasInfo[k]["etiqueta"],
            horizontal=True,
            key="radio_vitrina_prod",
        )

        # filtra los articulos de la categoria elegida para mostrarlos en cuadricula de 2 columnas
        dfSubVitrina = dfCat[dfCat["categoria"] == catVista] if not dfCat.empty else pd.DataFrame()
        if dfSubVitrina.empty:
            st.info("No hay artículos registrados en esta sección de la carta.")
        else:
            colsGrid = st.columns(2)
            for idx, (_, prod) in enumerate(dfSubVitrina.iterrows()):
                # define el color y el porcentaje de la barra visual segun el nivel de stock
                stockActual = int(prod["stock_unidades"])
                porcentaje = min(100, int((stockActual / 40) * 100))
                if stockActual == 0:
                    colorBarra = "#C97A7E"
                    estadoTxt = "Agotado en barra"
                elif stockActual < 10:
                    colorBarra = "#D4A373"
                    estadoTxt = f"Stock bajo · {stockActual} uds."
                else:
                    colorBarra = "#6B8E6E"
                    estadoTxt = f"Disponible · {stockActual} uds."

                # busca la foto local correspondiente al producto o usa el logo por defecto
                imgProd = _buscar_imagen_producto(
                    str(prod["categoria"]),
                    prod.get("clave"),
                    int(prod["id_item"]),
                )

                with colsGrid[idx % 2]:
                    st.markdown(f"""
                        <div class="ficha-producto">
                            {_imagen_html(str(imgProd) if imgProd else None, alto=120)}
                            <div class="ficha-encabezado" style="margin-top:8px;">
                                <span class="sello-clave">{prod['clave']}</span>
                                <span class="precio-ficha">${float(prod['precio_base']):.2f}</span>
                            </div>
                            <div class="nombre-ficha">{prod['nombre']}</div>
                            <div style="font-size:12px;color:#6F4E37;font-weight:600;">{estadoTxt}</div>
                            <div class="barra-fondo">
                                <div style="background-color:{colorBarra};width:{porcentaje}%;height:100%;border-radius:999px;"></div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    # boton rapido para sumar 10 unidades directo al inventario en postgresql
                    if st.button(f"+10 uds. a {prod['clave']}", key=f"surtir_{catVista}_{prod['id_item']}", use_container_width=True):
                        info = tablasInfo[catVista]
                        try:
                            with engine.begin() as conn:
                                conn.execute(
                                    text(f"UPDATE {info['tabla']} SET stock_unidades = stock_unidades + 10 WHERE {info['col_id']} = :id;"),
                                    {"id": int(prod["id_item"])},
                                )
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error al surtir: {error_pg(e)}")

    with colEstacion:
        st.markdown("#### Estación de Catálogo")
        accion = st.radio(
            "Operación:",
            options=["Nuevo artículo", "Editar producto", "Quitar de carta"],
            horizontal=True,
            key="radio_accion_prod",
        )

        # apartado para registrar un producto nuevo calculando su id y clave automaticamente
        if accion == "Nuevo artículo":
            catN = st.selectbox(
                "Sección del menú *",
                options=["bebida_caliente", "bebida_fria", "reposteria"],
                format_func=lambda k: tablasInfo[k]["etiqueta"],
                key="sel_cat_nuevo_prod",
            )
            idAuto, claveAuto = _siguiente_id_y_clave_producto(engine, catN)

            with st.form("form_nuevo_producto", clear_on_submit=True):
                st.markdown('<div class="seccion-form">Alta en la carta</div>', unsafe_allow_html=True)

                cId, cCl = st.columns(2)
                cId.text_input("ID automático (PostgreSQL)", value=str(idAuto), disabled=True)
                cCl.text_input("Clave automática (PostgreSQL)", value=claveAuto, disabled=True)

                nomN = st.text_input("Nombre del producto *", placeholder="Ej. Moka Blanco")
                cP1, cP2 = st.columns(2)
                preN = cP1.number_input("Precio ($) *", min_value=1.0, value=48.0, step=1.0)
                stkN = cP2.number_input("Stock inicial *", min_value=0, value=25, step=1)
                st.caption("Si no tiene imagen propia en data/menu/, se asignará automáticamente data/logo.jpeg.")

                st.markdown("<br>", unsafe_allow_html=True)
                btnAlta = st.form_submit_button("Agregar a la carta", type="primary", use_container_width=True)

            if btnAlta:
                if not nomN.strip():
                    st.warning("Escribe el nombre del producto.")
                else:
                    info = tablasInfo[catN]
                    try:
                        # Volvemos a calcular id y clave al guardar por si alguien mas agrego algo antes
                        idFinal, claveFinal = _siguiente_id_y_clave_producto(engine, catN)
                        with engine.begin() as conn:
                            conn.execute(
                                text(f"""
                                    INSERT INTO {info['tabla']} ({info['col_id']}, clave, nombre, precio_base, stock_unidades)
                                    VALUES (:id_item, :clave, :nombre, :precio, :stock);
                                """),
                                {
                                    "id_item": int(idFinal),
                                    "clave": claveFinal,
                                    "nombre": nomN.strip(),
                                    "precio": float(preN),
                                    "stock": int(stkN),
                                },
                            )
                        st.success(f"'{nomN.strip()}' agregado con ID #{idFinal} y clave {claveFinal}. Ya está disponible para el cajero.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al registrar: {error_pg(e)}")

        # apartado para modificar el nombre, precio base o existencias de un articulo existente
        elif accion == "Editar producto":
            catE = st.selectbox(
                "Sección del menú:",
                options=["bebida_caliente", "bebida_fria", "reposteria"],
                format_func=lambda k: tablasInfo[k]["etiqueta"],
                key="sel_cat_edit_lat",
            )
            dfE = _catalogo(engine, catE)
            if dfE.empty:
                st.info("No hay artículos en esta sección.")
            else:
                idsE = dfE["id_item"].tolist()
                mapaE = dfE.set_index("id_item").to_dict("index")
                idE = st.selectbox(
                    "Artículo:",
                    options=idsE,
                    format_func=lambda i: f"{mapaE[i]['clave']} · {mapaE[i]['nombre']}",
                    key="sel_item_edit_lat",
                )
                actual = mapaE[idE]
                with st.form("form_editar_producto"):
                    st.markdown('<div class="seccion-form">Ajuste de precio e inventario</div>', unsafe_allow_html=True)
                    nomE = st.text_input("Nombre", value=actual["nombre"])
                    cE1, cE2 = st.columns(2)
                    preE = cE1.number_input("Precio ($)", min_value=1.0, value=float(actual["precio_base"]), step=1.0)
                    stkE = cE2.number_input("Existencias", min_value=0, value=int(actual["stock_unidades"]), step=1)

                    st.markdown("<br>", unsafe_allow_html=True)
                    btnEd = st.form_submit_button("Actualizar artículo", type="primary", use_container_width=True)

                if btnEd:
                    if not nomE.strip():
                        st.warning("El nombre no puede quedar vacío.")
                    else:
                        info = tablasInfo[catE]
                        try:
                            with engine.begin() as conn:
                                conn.execute(
                                    text(f"""
                                        UPDATE {info['tabla']}
                                        SET nombre = :nombre, precio_base = :precio, stock_unidades = :stock
                                        WHERE {info['col_id']} = :id;
                                    """),
                                    {
                                        "nombre": nomE.strip(),
                                        "precio": float(preE),
                                        "stock": int(stkE),
                                        "id": int(idE),
                                    },
                                )
                            st.success("Cambios guardados.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error al actualizar: {error_pg(e)}")

        # apartado para eliminar un producto del catalogo si aun no tiene ventas asociadas
        else:
            catD = st.selectbox(
                "Sección del menú:",
                options=["bebida_caliente", "bebida_fria", "reposteria"],
                format_func=lambda k: tablasInfo[k]["etiqueta"],
                key="sel_cat_del_lat",
            )
            dfD = _catalogo(engine, catD)
            if dfD.empty:
                st.info("No hay artículos en esta sección.")
            else:
                idsD = dfD["id_item"].tolist()
                mapaD = dfD.set_index("id_item").to_dict("index")
                idD = st.selectbox(
                    "Artículo a retirar:",
                    options=idsD,
                    format_func=lambda i: f"{mapaD[i]['clave']} · {mapaD[i]['nombre']} (${mapaD[i]['precio_base']:.2f})",
                    key="sel_item_del_lat",
                )
                st.markdown("""
                    <div class="caja-baja">
                        <div class="dato-item">
                            Si el producto ya tiene ventas registradas, deja su stock en <strong>0</strong> en la pestaña de edición para mantener intactos los tickets.
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Eliminar de la carta", type="primary", use_container_width=True, key="btn_borrar_lat"):
                    info = tablasInfo[catD]
                    try:
                        with engine.begin() as conn:
                            conn.execute(
                                text(f"DELETE FROM {info['tabla']} WHERE {info['col_id']} = :id;"),
                                {"id": int(idD)},
                            )
                        st.success("Artículo eliminado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"No se pudo eliminar: {error_pg(e)}")

def _compuesto(partes: list) -> str | None:
    """Da formato de texto con parentesis para guardar campos compuestos"""
    limpios = []
    hayDato = False
    for p in partes:
        if p is None or pd.isna(p):
            limpios.append("")
        else:
            s = str(p).strip()
            if s != "":
                hayDato = True
            s = s.replace("\\", "\\\\").replace('"', '\\"')
            if any(ch in s for ch in [",", "(", ")", '"', " "]):
                s = f'"{s}"'
            limpios.append(s)
    if not hayDato:
        return None
    return f"({','.join(limpios)})"


def _vista_empleados(engine, usuario: dict):
    """Permite registrar empleados, cambiar datos o darlos de baja"""
    st.subheader("Gestión de Personal")

    with engine.connect() as conn:
        dfEmp = pd.read_sql(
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

    totalPersonal = len(dfEmp)
    activosTotales = int(dfEmp["activo"].sum()) if not dfEmp.empty else 0
    nominaTotal = float(dfEmp.loc[dfEmp["activo"] == True, "salario"].sum()) if not dfEmp.empty else 0.0

    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(f"""
            <div class="tarjeta-kpi">
                <div class="tarjeta-kpi-titulo">Plantilla registrada</div>
                <div class="tarjeta-kpi-valor">{totalPersonal}</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
            <div class="tarjeta-kpi-matcha">
                <div class="tarjeta-kpi-titulo">Personal activo</div>
                <div class="tarjeta-kpi-valor">{activosTotales}</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="tarjeta-destacada">
                <div style="font-size:13px;opacity:0.92;margin-bottom:6px;">Nómina activa mensual</div>
                <div style="font-size:28px;font-weight:800;">${nominaTotal:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("#### Directorio de empleados")
    st.dataframe(
        _estilizar_tabla(dfEmp),
        use_container_width=True,
        hide_index=True,
        column_config={
            "id_empleado": st.column_config.NumberColumn("ID", format="%d"),
            "curp": st.column_config.TextColumn("CURP"),
            "primer_nombre": st.column_config.TextColumn("Nombre"),
            "apellidop": st.column_config.TextColumn("Apellido paterno"),
            "apellidom": st.column_config.TextColumn("Apellido materno"),
            "calle": st.column_config.TextColumn("Calle"),
            "numero": st.column_config.TextColumn("Núm."),
            "colonia": st.column_config.TextColumn("Colonia"),
            "ciudad": st.column_config.TextColumn("Ciudad"),
            "rol": st.column_config.TextColumn("Puesto"),
            "salario": st.column_config.NumberColumn("Salario", format="$%.2f"),
            "id_supervisor": st.column_config.TextColumn("CURP Supervisor"),
            "activo": st.column_config.CheckboxColumn("Activo"),
        },
    )

    st.markdown("<br>", unsafe_allow_html=True)
    tAlta, tEditar, tBaja = st.tabs(["Registrar nuevo", "Actualizar datos", "Baja o eliminación"])

    rolesDisponibles = ["cajero", "supervisor", "barista", "gerente"]

    with tAlta:
        with st.form("alta_emp", clear_on_submit=True):
            st.markdown('<div class="seccion-form">1. Identidad y datos personales</div>', unsafe_allow_html=True)
            c1, c2, c3, c4 = st.columns(4)
            curp = c1.text_input("CURP *", max_chars=18, placeholder="Ej. PERJ990101HVZRR01")
            nombre = c2.text_input("Nombre *", placeholder="Ej. Sofía")
            apellidop = c3.text_input("Apellido paterno *", placeholder="Ej. Ramírez")
            apellidom = c4.text_input("Apellido materno", placeholder="Ej. López")

            st.markdown('<div class="seccion-form">2. Puesto y compensación</div>', unsafe_allow_html=True)
            c5, c6, c7 = st.columns(3)
            rol = c5.selectbox("Puesto *", options=rolesDisponibles)
            salario = c6.number_input("Salario mensual *", min_value=0.0, value=12000.0, step=500.0)
            sup = c7.selectbox("CURP del supervisor", options=["Sin supervisor"] + dfEmp["curp"].dropna().tolist())

            st.markdown('<div class="seccion-form">3. Domicilio</div>', unsafe_allow_html=True)
            c8, c9, c10, c11 = st.columns(4)
            calle = c8.text_input("Calle", placeholder="Ej. Av. Xalapa")
            numero = c9.text_input("Número", placeholder="Ej. 120")
            colonia = c10.text_input("Colonia", placeholder="Ej. Centro")
            ciudad = c11.text_input("Ciudad", placeholder="Ej. Xalapa")

            st.markdown("<br>", unsafe_allow_html=True)
            guardar = st.form_submit_button("Guardar empleado", type="primary")

        if guardar:
            if not curp.strip() or not nombre.strip() or not apellidop.strip():
                st.warning("Completa CURP, nombre y apellido paterno.")
            else:
                try:
                    nomC = _compuesto([nombre, apellidop, apellidom])
                    dirC = _compuesto([calle, numero, colonia, ciudad])
                    supVal = sup.strip().upper() if sup != "Sin supervisor" else None
                    with engine.begin() as conn:
                        conn.execute(
                            text("INSERT INTO public.persona (curp, nombre, direccion) VALUES (:curp, :nom, :dir) ON CONFLICT (curp) DO NOTHING;"),
                            {"curp": curp.strip().upper(), "nom": nomC, "dir": dirC},
                        )
                        conn.execute(
                            text("""
                                INSERT INTO public.empleados (curp, nombre, direccion, rol, salario, id_supervisor, activo)
                                VALUES (:curp, :nom, :dir, :rol, :sal, :sup, true);
                            """),
                            {"curp": curp.strip().upper(), "nom": nomC, "dir": dirC, "rol": rol, "sal": float(salario), "sup": supVal},
                        )
                    st.success("Empleado registrado correctamente.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al agregar: {error_pg(e)}")

    with tEditar:
        if dfEmp.empty:
            st.info("No hay empleados registrados.")
        else:
            ids = dfEmp["id_empleado"].tolist()
            mapa = dfEmp.set_index("id_empleado").to_dict("index")
            idSel = st.selectbox("Selecciona empleado:", options=ids, format_func=lambda i: f"#{i} · {mapa[i]['primer_nombre']} {mapa[i]['apellidop']} ({mapa[i]['rol']})")
            emp = mapa[idSel]

            with st.form("editar_emp"):
                st.markdown('<div class="seccion-form">1. Nombre completo</div>', unsafe_allow_html=True)
                e1, e2, e3 = st.columns(3)
                n1 = e1.text_input("Nombre", value=emp["primer_nombre"] or "")
                n2 = e2.text_input("Apellido paterno", value=emp["apellidop"] or "")
                n3 = e3.text_input("Apellido materno", value=emp["apellidom"] or "")

                st.markdown('<div class="seccion-form">2. Condiciones laborales</div>', unsafe_allow_html=True)
                e4, e5, e6 = st.columns(3)
                idxRol = rolesDisponibles.index(emp["rol"]) if emp["rol"] in rolesDisponibles else 0
                rSel = e4.selectbox("Puesto", options=rolesDisponibles, index=idxRol)
                salSel = e5.number_input("Salario mensual", min_value=0.0, value=float(emp["salario"]), step=500.0)
                actSel = e6.checkbox("Empleado activo en turno", value=bool(emp["activo"]))

                st.markdown("<br>", unsafe_allow_html=True)
                actualizar = st.form_submit_button("Guardar cambios", type="primary")

            if actualizar:
                try:
                    with engine.begin() as conn:
                        conn.execute(
                            text("""
                                UPDATE public.empleados
                                SET nombre = :nom, rol = :rol, salario = :sal, activo = :act
                                WHERE id_empleado = :id;
                            """),
                            {"nom": _compuesto([n1, n2, n3]), "rol": rSel, "sal": float(salSel), "act": bool(actSel), "id": int(idSel)},
                        )
                    st.success("Datos actualizados.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al actualizar: {error_pg(e)}")

    with tBaja:
        # Evitamos que el usuario actual se borre o se desactive a si mismo por accidente
        idsBaja = [i for i in dfEmp["id_empleado"].tolist() if int(i) != int(usuario["id_empleado"])]
        if not idsBaja:
            st.info("No hay otros empleados disponibles para dar de baja.")
        else:
            mapa = dfEmp.set_index("id_empleado").to_dict("index")
            st.markdown("""
                <div class="caja-baja">
                    <div class="tarjeta-kpi-titulo">Control de bajas de personal</div>
                    <div class="dato-item">
                        Puedes <strong>desactivar el turno</strong> para conservar su historial de ventas, o <strong>eliminar definitivamente</strong> si el empleado aún no tiene pedidos registrados.
                    </div>
                </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

            idDel = st.selectbox("Selecciona empleado:", options=idsBaja, format_func=lambda i: f"#{i} · {mapa[i]['primer_nombre']} {mapa[i]['apellidop']} ({mapa[i]['curp']})")
            b1, b2 = st.columns(2)
            with b1:
                if st.button("Desactivar turno", type="secondary", use_container_width=True):
                    try:
                        with engine.begin() as conn:
                            conn.execute(text("UPDATE public.empleados SET activo = false WHERE id_empleado = :id;"), {"id": int(idDel)})
                        st.success("Empleado desactivado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al desactivar: {error_pg(e)}")
            with b2:
                if st.button("Eliminar definitivamente", type="primary", use_container_width=True):
                    try:
                        curpDel = mapa[idDel]["curp"]
                        with engine.begin() as conn:
                            conn.execute(text("DELETE FROM public.empleados WHERE id_empleado = :id;"), {"id": int(idDel)})
                            conn.execute(text("DELETE FROM public.persona WHERE curp = :curp;"), {"curp": curpDel})
                        st.success("Empleado eliminado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"No se pudo eliminar: {error_pg(e)}")


def mostrar_panel_cafeteria(engine, usuario: dict):
    """Arma la barra lateral y muestra las pestañas que le tocan segun el puesto"""
    st.markdown(estiloCafe, unsafe_allow_html=True)
    rol = str(usuario.get("rol") or "").strip().lower()
    fechaHoy = datetime.now().strftime("%d/%m/%Y")
    extrasMenu = _cargar_extras_bd(engine)

    with st.sidebar:
        if rutaLogo.exists():
            _, colImg, _ = st.columns([0.5, 9, 0.5])
            with colImg:
                st.image(str(rutaLogo), width=190)

        st.markdown(
            f"""
            <div class="tarjeta-sesion">
                <div class="badge-rol">{rol}</div>
                <div style="font-size:16px;font-weight:700;color:#3E2723;margin-bottom:6px;">
                    {usuario['nombre']}
                </div>
                <div class="dato-item"><strong>CURP:</strong> {usuario['curp']}</div>
                <div class="dato-item"><strong>ID Empleado:</strong> #{usuario['id_empleado']}</div>
                <div class="dato-item"><strong>Fecha:</strong> {fechaHoy}</div>
                <div class="dato-item"><strong>Turno:</strong> Activo</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("#### Panel Operativo")
        st.caption("• Catálogos: Calientes, Frías y Repostería")
        st.caption("• Extras y notas por unidad en MongoDB")
        st.caption("• Cobro, stock, CSV y tickets en PostgreSQL")

        st.markdown("---")
        if st.button("Cerrar sesión", use_container_width=True, key="btn_cerrar_sesion_side"):
            st.session_state.usuario_logueado = None
            st.session_state.pop("ticket_recien_cobrado", None)
            st.session_state.pop("carrito_unidades", None)
            st.rerun()

    st.title("Cafetería Aromitz")
    st.markdown(
        f"""
        <div class="cinta-usuario">
            <span class="cinta-nombre">{usuario['nombre']}</span>
            <span class="cinta-rol">{rol}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if rol == "barista":
        st.error("Acceso restringido: el rol **barista** no tiene acceso a este panel.")
        st.info("Cierra sesión o ingresa con una cuenta autorizada (cajero, supervisor o gerente).")
        return

    if rol == "cajero":
        tabPedidos, tabVentas = st.tabs(["Pedidos", "Ventas"])
        with tabPedidos:
            _apartado_pos(engine, usuario, extrasMenu)
        with tabVentas:
            _apartado_ventas(engine, usuario, extrasMenu)

    elif rol == "supervisor":
        tabPedidos, tabVentas, tabProductos = st.tabs(["Pedidos", "Ventas", "Productos"])
        with tabPedidos:
            _apartado_pos(engine, usuario, extrasMenu)
        with tabVentas:
            _apartado_ventas(engine, usuario, extrasMenu)
        with tabProductos:
            _vista_productos(engine)

    elif rol == "gerente":
        tPedidos, tVentasCajero, tVentas, tProd, tEmp = st.tabs(
            ["Pedidos", "Ventas", "Ventas e Ingresos", "Productos", "Empleados"]
        )
        with tPedidos:
            _apartado_pos(engine, usuario, extrasMenu)
        with tVentasCajero:
            _apartado_ventas(engine, usuario, extrasMenu)
        with tVentas:
            _vista_ventas(engine)
        with tProd:
            _vista_productos(engine)
        with tEmp:
            _vista_empleados(engine, usuario)

    else:
        st.warning(f"El rol '{rol}' no tiene permisos asignados en este módulo.")