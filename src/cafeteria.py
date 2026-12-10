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

#colores y estilos visuales de la pantalla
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

menuLabels={
    "bebida_caliente": "Bebidas Calientes",
    "bebida_fria": "Bebidas Frías",
    "reposteria": "Repostería",
}

pillLabels = {
    "bebida_caliente": "Caliente",
    "bebida_fria": "Fría",
    "reposteria": "Repostería",
}

tablaPorMenu = {
    "bebida_caliente": "bebidas_calientes",
    "bebida_fria": "bebidas_frias",
    "reposteria": "reposteria",
}

# Nombres de fotos que coinciden con cada clave de producto
imagenesPorClave ={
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
        cfg=st.secrets.get("mongodb", {})
        uri = cfg.get("uri", uri)
        bd=cfg.get("database", bd)
        col=cfg.get("collection", col)
    except Exception:
        pass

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
    if not s or re.fullmatch(r"[\$+\-\s]*[0-9]+(?:[.,][0-9]+)?", s):
        return None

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