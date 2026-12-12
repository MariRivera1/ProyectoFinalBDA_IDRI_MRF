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
from pymongo.errors import PyMongoError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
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

.card-prod-pills {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    margin-bottom: 4px;
    flex-wrap: wrap;
}

.pill-cat {
    display: inline-block;
    font-size: 11px;
    font-weight: 600;
    color: #5D4037;
    background-color: #F3EAE0;
    padding: 2px 8px;
    border-radius: 999px;
}

.pill-top-verde {
    display: inline-block;
    font-size: 10.5px;
    font-weight: 800;
    color: #1B5E20;
    background-color: #E8F5E9;
    border: 1px solid #A5D6A7;
    padding: 2px 8px;
    border-radius: 999px;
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

.resumen-extra-chip {
    font-size: 12px;
    color: #5D4037;
    background-color: #F6EFE6;
    border-left: 3px solid #C87D55;
    border-radius: 6px;
    padding: 4px 9px;
    margin: 4px 0 6px 0;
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

.podio-card-oro {
    background: linear-gradient(135deg, #FFFDFB 0%, #F7EDE0 100%);
    border: 1px solid #D9B99B;
    border-left: 5px solid #C87D55;
    border-radius: 16px;
    padding: 16px 20px;
    box-shadow: 0 4px 14px rgba(62, 39, 35, 0.05);
}

.podio-card-plata {
    background: linear-gradient(135deg, #FFFDFB 0%, #F3EFEA 100%);
    border: 1px solid #DDD2C5;
    border-left: 5px solid #8D6E63;
    border-radius: 16px;
    padding: 16px 20px;
    box-shadow: 0 4px 14px rgba(62, 39, 35, 0.04);
}

.podio-badge {
    display: inline-block;
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 3px 10px;
    border-radius: 999px;
    margin-bottom: 8px;
}

.podio-badge-oro {
    background-color: #5D4037;
    color: #FFFDFB;
}

.podio-badge-plata {
    background-color: #EFE5D8;
    color: #4E342E;
}

.podio-nombre {
    font-size: 19px;
    font-weight: 800;
    color: #3E2723;
    margin: 0 0 2px 0;
}

.podio-rol {
    font-size: 12.5px;
    color: #795548;
    text-transform: capitalize;
    margin-bottom: 10px;
}

.podio-metricas {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-top: 1px dashed #DFCBB9;
    padding-top: 8px;
    font-size: 13px;
    color: #4E342E;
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

.pill-estado-ok,
.badge-pagado {
    display: inline-block;
    background-color: #E8F5E9;
    color: #2E7D32;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}

.pill-inactivo {
    display: inline-block;
    background-color: #FBE9E7;
    color: #B71C1C;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}

.emp-board {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 16px;
    padding: 8px 16px;
    box-shadow: 0 4px 14px rgba(62, 39, 35, 0.04);
    overflow-x: auto;
}

.emp-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13.5px;
    color: #3E2723;
}

.emp-table th {
    text-align: left;
    padding: 11px 10px;
    font-size: 12px;
    font-weight: 700;
    color: #8D6E63;
    border-bottom: 2px solid #EFE5D8;
}

.emp-table td {
    padding: 11px 10px;
    border-bottom: 1px solid #F5EDE3;
    vertical-align: middle;
}

.emp-table tr:last-child td {
    border-bottom: none;
}

.emp-table tr:hover td {
    background-color: #FAF4EC;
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

.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    height: 38px;
    min-height: 38px;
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
.stFormSubmitButton > button[kind="secondary"],
.stDownloadButton > button {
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
    "bebida_caliente": "Café Caliente",
    "bebida_fria": "Café Frío",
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

tablasValidas = {"bebidas_calientes", "bebidas_frias", "reposteria", "pedidos", "detalle_pedido", "empleados"}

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


def mongo_col(solo_lectura: bool = False):
    """Abre conexion autenticada a mongo y regresa la coleccion donde guardamos extras y notas"""
    uri_defecto = (
        "mongodb://usr_reportes_mongo:Mongo_Reportes_2026!@localhost:27017/cafeteria_bd?authSource=cafeteria_bd"
        if solo_lectura
        else "mongodb://usr_cajero_mongo:Mongo_Cajero_2026!@localhost:27017/cafeteria_bd?authSource=cafeteria_bd"
    )
    bd = "cafeteria_bd"
    col = "extras_pedidos"
    try:
        cfg = st.secrets.get("mongodb", {})
        clave = "uri_reportes" if solo_lectura else "uri_cajero"
        uri = cfg.get(clave, cfg.get("uri", uri_defecto))
        bd = cfg.get("database", bd)
        col = cfg.get("collection", col)
    except Exception:
        uri = uri_defecto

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

    for kExist, vExist in list(mapa.items()):
        if vExist["nombre"].strip().lower() == nombreLimpio.lower():
            if precioVal > 0 and vExist["precio"] == 0:
                mapa.pop(kExist)
                mapa[label] = {"nombre": nombreFmt, "precio": precioVal}
            return

    mapa[label] = {"nombre": nombreFmt, "precio": precioVal}


def _extraer_extras_documento(doc: dict, mapa: dict[str, dict]) -> tuple[set[str], str]:
    """Lee extras y notas desde documentos nuevos o historicos en MongoDB"""
    encontrados = set()
    nota = str(doc.get("notas_extra") or "")

    if doc.get("detalle_extras_mongo"):
        exList, ntDet = _separar_extras_y_nota(str(doc["detalle_extras_mongo"]))
        if ntDet and not nota:
            nota = ntDet
        for parte in exList:
            parsed = _parsear_extra_texto(parte)
            if parsed:
                encontrados.add(parsed[0].strip().lower())
                _registrar_extra_en_mapa(mapa, parsed[0], parsed[1])

    for ex in doc.get("extras_detalle") or []:
        if isinstance(ex, dict) and ex.get("nombre"):
            exLim, _ = _separar_extras_y_nota(str(ex["nombre"]))
            if exLim:
                encontrados.add(exLim[0].strip().lower())
                _registrar_extra_en_mapa(mapa, exLim[0], float(ex.get("precio") or 0.0))

    for exS in doc.get("extras") or []:
        exList, ntS = _separar_extras_y_nota(str(exS))
        if ntS and not nota:
            nota = ntS
        for parte in exList:
            parsed = _parsear_extra_texto(parte)
            if parsed:
                encontrados.add(parsed[0].strip().lower())
                _registrar_extra_en_mapa(mapa, parsed[0], parsed[1])

    return encontrados, nota


@st.cache_data(ttl=45, show_spinner=False)
def _cargar_extras_bd(_engine) -> dict[str, dict]:
    """Revisa mongo, postgres y el csv para armar la lista de extras disponibles"""
    mapa: dict[str, dict] = {}

    cliente = None
    try:
        cliente, col = mongo_col()
        for doc in col.find({}, {"_id": 0, "detalle_extras_mongo": 1, "extras_detalle": 1, "extras": 1, "unidades": 1}):
            _extraer_extras_documento(doc, mapa)
            for uM in doc.get("unidades") or []:
                if isinstance(uM, dict):
                    _extraer_extras_documento(uM, mapa)
    except PyMongoError:
        pass
    finally:
        if cliente is not None:
            cliente.close()

    try:
        with _engine.connect() as conn:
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
                if tName not in tablasValidas:
                    continue
                vals = conn.execute(
                    text(f'SELECT DISTINCT "{cName}"::text FROM public."{tName}" WHERE "{cName}" IS NOT NULL LIMIT 500;')
                ).scalars().all()
                for val in vals:
                    exList, _ = _separar_extras_y_nota(str(val))
                    for parte in exList:
                        parsed = _parsear_extra_texto(parte)
                        if parsed:
                            _registrar_extra_en_mapa(mapa, parsed[0], parsed[1])
    except SQLAlchemyError:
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

    return mapa if mapa else dict(extrasRespaldo)


def _formatear_detalle_mongo(extras: list[dict], notas: str) -> str | None:
    """Serializa extras y notas en formato compacto para respaldo"""
    partes = [f"{ex['nombre'].lower()} (+{float(ex['precio']):.2f})" for ex in extras]
    if (notas or "").strip():
        partes.append(f"nota: {notas.strip()}")
    return "|".join(partes) if partes else None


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

    return rutaLogo if rutaLogo.exists() else None


@st.cache_data(show_spinner=False)
def _imagen_html(ruta_str: str | None, alto: int = 185) -> str:
    """Arma la etiqueta de imagen con tamaño parejo para que las tarjetas se vean alineadas"""
    estiloImg = (
        f"width:100%;height:{alto}px;object-fit:cover;object-position:center;"
        "border-radius:12px;border:1px solid #E5D9C9;display:block;"
    )
    if not ruta_str or not Path(ruta_str).exists():
        return (
            f"<div style='width:100%;height:{alto}px;background:#EFE8DF;border-radius:12px;"
            "border:1px solid #E5D9C9;display:flex;align-items:center;justify-content:center;"
            "color:#6D4C41;font-size:13px;'>Sin imagen</div>"
        )
    rutaImg = Path(ruta_str)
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


def _siguiente_id_y_clave_producto(conn, categoria: str) -> tuple[int, str]:
    """Calcula el siguiente id y la siguiente clave para un producto nuevo"""
    configCat = {
        "bebida_caliente": ("public.bebidas_calientes", "id_bebida_caliente", "cal"),
        "bebida_fria": ("public.bebidas_frias", "id_bebida_fria", "fri"),
        "reposteria": ("public.reposteria", "id_reposteria", "rep"),
    }
    tabla, colId, prefijo = configCat.get(
        categoria, ("public.bebidas_calientes", "id_bebida_caliente", "cal")
    )

    idDb = conn.execute(text(f"SELECT COALESCE(MAX({colId}), 0) FROM {tabla};")).scalar_one()
    maxId = int(idDb or 0)
    maxNumClave = 0

    clavesDb = conn.execute(text(f"SELECT clave FROM {tabla} WHERE clave IS NOT NULL;")).scalars().all()
    for cl in clavesDb:
        m = re.search(r"(\d+)$", str(cl).strip())
        if m:
            maxNumClave = max(maxNumClave, int(m.group(1)))

    siguienteId = maxId + 1
    siguienteNum = max(maxNumClave, maxId) + 1
    return siguienteId, f"{prefijo}-{siguienteNum:03d}"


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
                m = patronExt.match(str(rawId).strip().split("#")[0])
                if m:
                    maxNum = max(maxNum, int(m.group(1)))
    except SQLAlchemyError:
        pass

    cliente = None
    try:
        cliente, col = mongo_col()
        for doc in col.find({}, {"_id": 0, "id_mongo": 1}):
            m = patronExt.match(str(doc.get("id_mongo") or "").strip().split("#")[0])
            if m:
                maxNum = max(maxNum, int(m.group(1)))
    except PyMongoError:
        pass
    finally:
        if cliente is not None:
            cliente.close()

    return f"ext_{maxNum + 1}"


def _siguiente_folio(engine) -> str:
    """Revisa folios existentes y arma el siguiente ticket consecutivo"""
    maxNum = 0
    try:
        with engine.connect() as conn:
            foliosPg = conn.execute(text("SELECT folio FROM public.pedidos;")).scalars().all()
            for f in foliosPg:
                m = re.search(r"(\d+)$", str(f or ""))
                if m:
                    maxNum = max(maxNum, int(m.group(1)))
    except SQLAlchemyError:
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
            emp = conn.execute(
                text("""
                    SELECT
                        e.id_empleado, e.curp,
                        (e.nombre).primer_nombre AS primer_nombre,
                        (e.nombre).apellidop AS apellidop,
                        (e.nombre).apellidom AS apellidom,
                        (e.direccion).calle AS calle,
                        (e.direccion).numero AS numero,
                        (e.direccion).colonia AS colonia,
                        (e.direccion).ciudad AS ciudad,
                        e.rol, e.salario, e.id_supervisor, e.activo
                    FROM public.empleados e
                    WHERE e.id_empleado = :id_emp
                    LIMIT 1;
                """),
                {"id_emp": int(usuario["id_empleado"])},
            ).mappings().first()

            colsIdMenu = {
                "bebida_caliente": ("public.bebidas_calientes", "id_bebida_caliente"),
                "bebida_fria": ("public.bebidas_frias", "id_bebida_fria"),
                "reposteria": ("public.reposteria", "id_reposteria"),
            }

            nuevasFilas = []
            for idxU, u in enumerate(unidades, start=1):
                menu = u["menu"]
                idItem = int(u["id_item"])
                tablaSql, colIdSql = colsIdMenu[menu]
                rowP = conn.execute(
                    text(f"SELECT * FROM {tablaSql} WHERE {colIdSql} = :id;"),
                    {"id": idItem},
                ).mappings().first()
                prodMeta = dict(rowP) if rowP else {}

                pUnit = float(u["precio"])
                exUnit = round(sum(float(x["precio"]) for x in u.get("extras", [])), 2)
                subLin = round(pUnit + exUnit, 2)
                refMongoU = f"{id_mongo}#{idxU}" if id_mongo and len(unidades) > 1 else id_mongo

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
                    "cantidad": 1,
                    "precio_base_unitario": pUnit,
                    "costo_extras_unitario": exUnit,
                    "subtotal_base": pUnit,
                    "subtotal_extras": exUnit,
                    "subtotal_linea": subLin,
                    "id_mongo": refMongoU,
                    "detalle_extras_mongo": _formatear_detalle_mongo(u.get("extras", []), u.get("notas", "")),
                }
                for k, v in datosBase.items():
                    if k in fila:
                        fila[k] = v
                nuevasFilas.append(fila)

        if nuevasFilas:
            dfActualizado = pd.concat([dfCsv, pd.DataFrame(nuevasFilas)], ignore_index=True)
            dfActualizado.to_csv(rutaCsv, index=False, encoding="utf-8-sig")
    except Exception as exc:
        st.warning(f"Venta guardada en BD, pero no se pudo actualizar el CSV: {exc}")


def _sincronizar_csv_edicion_unidades(folio: str, id_mongo: str | None, ediciones_por_fila: list[dict]):
    """Actualiza extras, notas y totales en el csv cuando se edita un ticket"""
    if not rutaCsv.exists():
        return
    try:
        dfCsv = _leer_csv_seguro(rutaCsv)
        if "folio" not in dfCsv.columns:
            return

        indicesFolio = dfCsv[dfCsv["folio"].astype(str) == str(folio)].index.tolist()
        for pos, idxCsv in enumerate(indicesFolio):
            ed = ediciones_por_fila[pos] if pos < len(ediciones_por_fila) else ediciones_por_fila[-1]
            exUnit = round(sum(float(x["precio"]) for x in ed["extras_objs"]), 2)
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
                dfCsv.at[idxCsv, "id_mongo"] = f"{id_mongo}#{pos + 1}" if len(indicesFolio) > 1 else id_mongo
            if "detalle_extras_mongo" in dfCsv.columns:
                dfCsv.at[idxCsv, "detalle_extras_mongo"] = _formatear_detalle_mongo(ed["extras_objs"], ed.get("notas", ""))

        dfCsv.to_csv(rutaCsv, index=False, encoding="utf-8-sig")
    except Exception as exc:
        st.warning(f"Ticket actualizado en BD, pero falló sincronización CSV: {exc}")


def _sincronizar_csv_baja(folio: str):
    """Quita del csv los renglones que pertenecen al folio borrado"""
    if not rutaCsv.exists():
        return
    try:
        dfCsv = _leer_csv_seguro(rutaCsv)
        if "folio" in dfCsv.columns:
            dfCsv[dfCsv["folio"].astype(str) != str(folio)].to_csv(rutaCsv, index=False, encoding="utf-8-sig")
    except Exception as exc:
        st.warning(f"Ticket eliminado en BD, pero falló sincronización CSV: {exc}")


def _catalogo(engine, menu: str) -> pd.DataFrame:
    """Trae los productos de una sola seccion del menu"""
    consultas = {
        "bebida_caliente": """
            SELECT 'bebida_caliente' AS tipo_menu, id_bebida_caliente AS id_item, clave, nombre, precio_base, stock_unidades
            FROM public.bebidas_calientes ORDER BY id_bebida_caliente;
        """,
        "bebida_fria": """
            SELECT 'bebida_fria' AS tipo_menu, id_bebida_fria AS id_item, clave, nombre, precio_base, stock_unidades
            FROM public.bebidas_frias ORDER BY id_bebida_fria;
        """,
        "reposteria": """
            SELECT 'reposteria' AS tipo_menu, id_reposteria AS id_item, clave, nombre, precio_base, stock_unidades
            FROM public.reposteria ORDER BY id_reposteria;
        """,
    }
    with engine.connect() as conn:
        return pd.read_sql(text(consultas[menu]), conn)


def _catalogo_general(engine, filtro_menu: str = "todos") -> pd.DataFrame:
    """Une los catalogos si piden todos o regresa solo el que eligieron"""
    if filtro_menu in menuLabels:
        return _catalogo(engine, filtro_menu)
    return pd.concat(
        [_catalogo(engine, "bebida_caliente"), _catalogo(engine, "bebida_fria"), _catalogo(engine, "reposteria")],
        ignore_index=True,
    )


@st.cache_data(ttl=45, show_spinner=False)
def _mapa_top10_productos(_engine) -> dict[tuple[str, int], int]:
    """Consulta analitica OLAP con RANK() OVER (...) para etiquetar el Top 10 mas vendido"""
    try:
        with _engine.connect() as conn:
            filas = conn.execute(
                text("""
                    SELECT
                        d.tipo_menu,
                        d.id_item,
                        SUM(d.cantidad) AS total_vendido,
                        RANK() OVER (ORDER BY SUM(d.cantidad) DESC, SUM(d.subtotal_linea) DESC) AS posicion
                    FROM public.detalle_pedido d
                    GROUP BY d.tipo_menu, d.id_item
                    ORDER BY total_vendido DESC, SUM(d.subtotal_linea) DESC
                    LIMIT 10;
                """)
            ).fetchall()
            return {(str(r[0]), int(r[1])): idx for idx, r in enumerate(filas, start=1)}
    except SQLAlchemyError:
        return {}


def _ticket(datos: dict) -> str:
    """Arma el texto del ticket listo para verse, descargarse o imprimirse"""
    bloquesItems = []
    for it in datos["items"]:
        lineasEx = "".join(f"  + {ex['nombre']:<26} $ {ex['precio']:>6.2f}\n" for ex in it.get("extras", [])) or "  (Sin extras)\n"
        notasIt = (it.get("notas") or "").strip() or "Ninguna"
        bloquesItems.append(
            f"Producto:   {it['producto']}\n"
            f"Categoría:  {it['menu']}\n"
            f"Cantidad:   {it['cantidad']} x ${it['precio']:.2f}\n"
            f"Extras por unidad:\n"
            f"{lineasEx}"
            f"Notas:      {notasIt}"
        )

    cuerpoItems = "\n----------------------------------------\n".join(bloquesItems)
    return (
        "========================================\n"
        "      CAFETERÍA AROMITZ - TICKET        \n"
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
        <html><body style="margin:0;padding:0;background:transparent;">
            <button id="btn_imp_{key_sufijo}" style="
                box-sizing:border-box;width:100%;height:38px;background-color:#FFFDFB;
                color:#4E342E;border:1px solid #CBB9A6;border-radius:10px;
                font-family:sans-serif;font-weight:600;font-size:14px;cursor:pointer;
                display:flex;align-items:center;justify-content:center;
            ">Imprimir</button>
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
        </body></html>
        """,
        height=54,
    )


def _cobrar_unidades(engine, usuario: dict, unidades: list[dict]) -> dict:
    """Registra la venta, descuenta existencias, guarda extras y actualiza el csv"""
    folio = _siguiente_folio(engine)
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    idEmpleado = int(usuario["id_empleado"])

    cliente, col = mongo_col()
    idMongo = _siguiente_id_mongo(engine)

    try:
        unidadesDoc = [
            {
                "num_unidad": idx,
                "tipo_menu": u["menu"],
                "id_item": int(u["id_item"]),
                "nombre_producto": u["producto"],
                "precio_base": float(u["precio"]),
                "extras_detalle": u.get("extras", []),
                "notas_extra": (u.get("notas") or "").strip(),
                "detalle_extras_mongo": _formatear_detalle_mongo(u.get("extras", []), u.get("notas", "")),
            }
            for idx, u in enumerate(unidades, start=1)
        ]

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
        tablasStock = {
            "bebida_caliente": ("public.bebidas_calientes", "id_bebida_caliente"),
            "bebida_fria": ("public.bebidas_frias", "id_bebida_fria"),
            "reposteria": ("public.reposteria", "id_reposteria"),
        }

        with engine.begin() as conn:
            for u in unidades:
                menu = u["menu"]
                idItem = int(u["id_item"])
                precio = float(u["precio"])
                exUnit = round(sum(float(x["precio"]) for x in u.get("extras", [])), 2)
                tablaSql, colIdSql = tablasStock[menu]

                row = conn.execute(
                    text(f"SELECT stock_unidades FROM {tablaSql} WHERE {colIdSql} = :id FOR UPDATE;"),
                    {"id": idItem},
                ).first()
                if not row or int(row[0]) < 1:
                    raise ValueError(f"Stock insuficiente para {u['producto']}.")
                conn.execute(
                    text(f"UPDATE {tablaSql} SET stock_unidades = stock_unidades - 1 WHERE {colIdSql} = :id;"),
                    {"id": idItem},
                )

                totalBase = round(totalBase + precio, 2)
                totalExtras = round(totalExtras + exUnit, 2)

            totalFinal = round(totalBase + totalExtras, 2)
            idPedido = int(conn.execute(
                text("""
                    INSERT INTO public.pedidos (folio, id_empleado, total_base, total_extras, total_final)
                    VALUES (:folio, :id_emp, :t_base, :t_ex, :t_fin)
                    RETURNING id_pedido;
                """),
                {"folio": folio, "id_emp": idEmpleado, "t_base": totalBase, "t_ex": totalExtras, "t_fin": totalFinal},
            ).scalar_one())

            for idxU, u in enumerate(unidades, start=1):
                precio = float(u["precio"])
                exUnit = round(sum(float(x["precio"]) for x in u.get("extras", [])), 2)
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
                        "sub_lin": round(precio + exUnit, 2),
                        "id_mongo": refMongoU,
                    },
                )
    except Exception:
        try:
            col.delete_one({"id_mongo": idMongo})
        except PyMongoError:
            pass
        raise
    finally:
        cliente.close()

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
                    p.id_pedido, p.folio, p.fecha_hora,
                    d.id_detalle, d.tipo_menu, d.id_item,
                    COALESCE(bc.nombre, bf.nombre, rp.nombre, 'Ítem #' || d.id_item) AS producto,
                    d.cantidad, d.precio_base_unitario, d.costo_extras_unitario,
                    d.subtotal_base, d.subtotal_extras, d.subtotal_linea, d.id_mongo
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
        doc = col.find_one({"id_mongo": baseMongo}, {"_id": 0}) if baseMongo else None
        if not doc and folio:
            doc = col.find_one({"folio": folio}, {"_id": 0})
        return doc or {}
    except PyMongoError as exc:
        st.warning(f"No se pudo leer detalle de extras en MongoDB: {exc}")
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

    unidadesMongo = []
    for idxU, (_, row) in enumerate(df_folio.iterrows(), start=1):
        ed = ediciones_por_fila[idxU - 1]
        notaLimpia = (ed.get("notas") or "").strip()
        unidadesMongo.append({
            "num_unidad": idxU,
            "tipo_menu": str(row["tipo_menu"]),
            "id_item": int(row["id_item"]),
            "nombre_producto": str(row["producto"]),
            "precio_base": float(row["precio_base_unitario"]),
            "extras_detalle": ed["extras_objs"],
            "notas_extra": notaLimpia,
            "detalle_extras_mongo": _formatear_detalle_mongo(ed["extras_objs"], notaLimpia),
        })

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
                    SET costo_extras_unitario = :ex_u, subtotal_extras = :sub_e,
                        subtotal_linea = :sub_l, id_mongo = :id_m
                    WHERE id_detalle = :id_det;
                """),
                {"ex_u": exUnit, "sub_e": subE, "sub_l": subL, "id_m": refMongoU, "id_det": idDet},
            )

        conn.execute(
            text("""
                UPDATE public.pedidos
                SET total_base = :t_b, total_extras = :t_e, total_final = :t_f
                WHERE folio = :folio;
            """),
            {"t_b": totalBase, "t_e": totalExtras, "t_f": round(totalBase + totalExtras, 2), "folio": folio},
        )

    _sincronizar_csv_edicion_unidades(folio, baseMongo, ediciones_por_fila)
    return baseMongo


def _eliminar_venta_completa(engine, folio: str, df_folio: pd.DataFrame, id_mongo: str | None):
    """Regresa las piezas al inventario y borra la venta en todos lados"""
    tablasStock = {
        "bebida_caliente": ("public.bebidas_calientes", "id_bebida_caliente"),
        "bebida_fria": ("public.bebidas_frias", "id_bebida_fria"),
        "reposteria": ("public.reposteria", "id_reposteria"),
    }
    with engine.begin() as conn:
        for _, row in df_folio.iterrows():
            tablaSql, colIdSql = tablasStock[str(row["tipo_menu"])]
            conn.execute(
                text(f"UPDATE {tablaSql} SET stock_unidades = stock_unidades + :cant WHERE {colIdSql} = :id;"),
                {"cant": int(row["cantidad"]), "id": int(row["id_item"])},
            )
        conn.execute(text("DELETE FROM public.pedidos WHERE folio = :folio;"), {"folio": folio})

    baseMongo = id_mongo.split("#")[0] if id_mongo else None
    cliente = None
    try:
        cliente, col = mongo_col()
        filtro = {"$or": [{"id_mongo": baseMongo}, {"folio": folio}]} if baseMongo else {"folio": folio}
        col.delete_many(filtro)
    except PyMongoError as exc:
        st.warning(f"Ticket eliminado en PostgreSQL, pero no se pudo limpiar en MongoDB: {exc}")
    finally:
        if cliente is not None:
            cliente.close()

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
    if yaEnOrden + int(cantidad) > stock:
        return False, f"Stock insuficiente para {prod['nombre']} (disponible: {stock}, en orden: {yaEnOrden})."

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
    st.session_state.setdefault("carrito_unidades", [])
    st.session_state.setdefault("ticket_recien_cobrado", None)

    top10Mapa = _mapa_top10_productos(engine)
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

        colsPorFila = 3
        for inicio in range(0, len(dfCat), colsPorFila):
            filaDf = dfCat.iloc[inicio : inicio + colsPorFila]
            cols = st.columns(colsPorFila)
            for idx, (_, prod) in enumerate(filaDf.iterrows()):
                with cols[idx]:
                    uidP = prod["uid"]
                    stockP = int(prod["stock_unidades"])
                    claveProd = (str(prod["tipo_menu"]), int(prod["id_item"]))
                    rankTop = top10Mapa.get(claveProd)
                    badgeTopHtml = f'<span class="pill-top-verde">Top {rankTop} más vendido</span>' if rankTop else ""

                    imgPath = _buscar_imagen_producto(
                        str(prod["tipo_menu"]),
                        prod.get("clave"),
                        int(prod["id_item"]),
                    )
                    st.markdown(_imagen_html(str(imgPath) if imgPath else None, alto=185), unsafe_allow_html=True)

                    st.markdown(
                        f'<div class="card-prod-meta">'
                        f'<div class="card-prod-pills"><span class="pill-cat">{pillLabels[prod["tipo_menu"]]}</span>{badgeTopHtml}</div>'
                        f'<p class="card-prod-titulo">{prod["nombre"]}</p>'
                        f'<div class="card-prod-subfila">'
                        f'<p class="card-prod-precio">${float(prod["precio_base"]):,.2f}</p>'
                        f'<p class="card-prod-stock">Stock: {stockP}</p>'
                        f'</div></div>',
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

                exGrupo = sum(
                    float(extras_menu[k]["precio"])
                    for iU in idxsU
                    for k in carrito[iU].get("extras_keys", [])
                    if k in extras_menu
                )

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
                        filaMatch = dfCat[(dfCat["tipo_menu"] == claveG[0]) & (dfCat["id_item"] == claveG[1])]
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

                if cantG >= 2:
                    st.markdown(
                        '<div class="item-orden-sub">2+ unidades · Personaliza cada unidad</div>',
                        unsafe_allow_html=True,
                    )
                for nU, iU in enumerate(idxsU, start=1):
                    uniObj = carrito[iU]
                    uidU = uniObj["uid"]
                    tituloExp = f"Extras y notas · Unidad #{nU}" if cantG >= 2 else "Extras y notas"
                    with st.expander(tituloExp):
                        uniObj["extras_keys"] = st.multiselect(
                            "Extras:",
                            options=list(extras_menu.keys()),
                            default=[k for k in uniObj.get("extras_keys", []) if k in extras_menu],
                            key=f"ex_{uidU}",
                        )
                        uniObj["notas"] = st.text_input(
                            "Nota:",
                            value=uniObj.get("notas", ""),
                            placeholder="Ej. Sin azúcar, extra caliente",
                            key=f"nt_{uidU}",
                        )

                    exLista = [extras_menu[k]["nombre"] for k in uniObj.get("extras_keys", []) if k in extras_menu]
                    notaTxt = (uniObj.get("notas") or "").strip()
                    if exLista or notaTxt:
                        prefijoU = f"<strong>#{nU}:</strong> " if cantG >= 2 else ""
                        partesChip = []
                        if exLista:
                            partesChip.append(", ".join(exLista))
                        if notaTxt:
                            partesChip.append(f"Nota: {notaTxt}")
                        st.markdown(f'<div class="resumen-extra-chip">{prefijoU}{" · ".join(partesChip)}</div>', unsafe_allow_html=True)
                st.divider()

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

            if cobrarBtn:
                unidadesListas = [
                    {
                        "menu": u["menu"],
                        "id_item": int(u["id_item"]),
                        "clave": u["clave"],
                        "producto": u["producto"],
                        "precio": float(u["precio"]),
                        "extras": [extras_menu[k] for k in u.get("extras_keys", []) if k in extras_menu],
                        "notas": (u.get("notas") or "").strip(),
                    }
                    for u in carrito
                ]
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

        elif st.session_state.get("ticket_recien_cobrado"):
            tInfo = st.session_state["ticket_recien_cobrado"]
            st.success(f"Venta concluida · Folio {tInfo['folio']}")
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
    hoyStr = datetime.now().strftime("%d/%m/%Y")

    try:
        dfVentas = _consultar_ventas_cajero(engine, int(usuario["id_empleado"]))
    except Exception as e:
        st.error(f"No se pudieron consultar las ventas: {error_pg(e)}")
        return

    if dfVentas.empty:
        st.markdown("## Registros de Ventas")
        st.info("Aún no tienes ventas registradas con tu sesión actual.")
        return

    dfVentas = dfVentas.copy()
    dfVentas["fecha_dt"] = pd.to_datetime(dfVentas["fecha_hora"], dayfirst=True, format="mixed", errors="coerce")
    dfVentas["fecha_solo"] = dfVentas["fecha_dt"].dt.strftime("%d/%m/%Y")
    dfVentas["fecha_str"] = dfVentas["fecha_dt"].dt.strftime("%d/%m/%Y %H:%M")

    fechasUnicas = sorted(dfVentas["fecha_solo"].dropna().unique().tolist(), reverse=True)
    opcionesFecha = [f"Hoy: {hoyStr}", "Todas las fechas"] + [f for f in fechasUnicas if f != hoyStr]

    hCol1, hCol2 = st.columns([2.3, 1.1])
    with hCol1:
        st.markdown("## Registros de Ventas")
        st.caption(f"Historial de tickets · {usuario['nombre']}")
    with hCol2:
        fechaSel = st.selectbox("Fecha:", options=opcionesFecha, key="ventas_fecha_sel")

    dfFilt = dfVentas.copy()
    if fechaSel.startswith("Hoy: "):
        dfFilt = dfFilt[dfFilt["fecha_solo"] == hoyStr]
    elif fechaSel != "Todas las fechas":
        dfFilt = dfFilt[dfFilt["fecha_solo"] == fechaSel]

    qVenta = st.text_input(
        "Buscar por folio o producto:",
        placeholder="Buscar por folio o producto...",
        label_visibility="collapsed",
        key="ventas_buscar_q",
    )
    if qVenta and qVenta.strip():
        t = qVenta.strip().lower()
        dfFilt = dfFilt[
            dfFilt["folio"].astype(str).str.lower().str.contains(t, na=False)
            | dfFilt["producto"].astype(str).str.lower().str.contains(t, na=False)
        ]

    nTickets = int(dfFilt["folio"].nunique())
    nProductos = int(dfFilt["cantidad"].sum()) if not dfFilt.empty else 0
    totalRecaudado = float(dfFilt["subtotal_linea"].sum()) if not dfFilt.empty else 0.0

    for col, icono, val, lbl in zip(
        st.columns(3),
        ["🧾", "☕", "$"],
        [nTickets, nProductos, f"${totalRecaudado:,.2f}"],
        ["Tickets", "Productos", "Recaudado"],
    ):
        col.markdown(
            f'<div class="kpi-card"><div class="kpi-icon">{icono}</div>'
            f'<div><p class="kpi-valor">{val}</p><p class="kpi-label">{lbl}</p></div></div>',
            unsafe_allow_html=True,
        )

    if dfFilt.empty:
        st.info(f"No hay ventas para **{fechaSel}**.")
        return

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

    if st.session_state.get("ventas_folio_activo") not in foliosList:
        st.session_state["ventas_folio_activo"] = foliosList[0]
    if st.session_state.get("ventas_folio_select_widget") not in foliosList:
        st.session_state["ventas_folio_select_widget"] = st.session_state["ventas_folio_activo"]

    folioSel = st.session_state["ventas_folio_activo"]
    colTabla, colDetalle = st.columns([1.88, 1.12], gap="large")

    with colTabla:
        st.markdown(
            '<div class="ventas-board"><div class="ventas-head-row">'
            '<div>Folio</div><div>Fecha / Hora</div><div>Producto</div><div>Total</div><div>Estado</div></div>',
            unsafe_allow_html=True,
        )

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
                if st.button(
                    "Activo" if esActiva else "Ver",
                    key=f"btn_sel_fila_{idxR}_{fCod}",
                    type="primary" if esActiva else "secondary",
                    use_container_width=True,
                ):
                    st.session_state["ventas_folio_activo"] = fCod
                    st.session_state["ventas_folio_select_widget"] = fCod
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

        cSelF, cAcc1, cAcc2 = st.columns([1.55, 1.05, 1.05])
        with cSelF:
            st.selectbox(
                "Folio:",
                options=foliosList,
                key="ventas_folio_select_widget",
                on_change=lambda: st.session_state.update({"ventas_folio_activo": st.session_state["ventas_folio_select_widget"]}),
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

    folioSel = st.session_state["ventas_folio_activo"]
    dfFolio = dfFilt[dfFilt["folio"] == folioSel].reset_index(drop=True)
    validM = dfFolio["id_mongo"].dropna()
    idMongoActual = str(validM.iloc[0]).strip() if not validM.empty and str(validM.iloc[0]).strip() else None

    docMongo = _obtener_doc_mongo(idMongoActual, folioSel)
    extrasGenerales, notasGenerales = _extraer_extras_documento(docMongo, extras_menu) if docMongo else (set(), "")
    extrasPorUnidad, notasPorUnidad = {}, {}
    for uM in docMongo.get("unidades", []):
        if isinstance(uM, dict) and "num_unidad" in uM:
            numU = int(uM["num_unidad"])
            extrasPorUnidad[numU], notasPorUnidad[numU] = _extraer_extras_documento(uM, extras_menu)

    itemsTicket = []
    for idxR, (_, r) in enumerate(dfFolio.iterrows(), start=1):
        nombresExU = extrasPorUnidad.get(idxR, extrasGenerales)
        exList = [v for v in extras_menu.values() if v["nombre"].strip().lower() in nombresExU]
        notaU = notasPorUnidad.get(idxR, notasGenerales)
        itemsTicket.append({
            "producto": r["producto"],
            "menu": r["tipo_menu"],
            "cantidad": int(r["cantidad"]),
            "precio": float(r["precio_base_unitario"]),
            "extras": exList,
            "notas": (notaU or "").strip() or "Ninguna",
        })

    dtFirst = pd.to_datetime(dfFolio["fecha_hora"].iloc[0], dayfirst=True, format="mixed", errors="coerce")
    fechaFmt = dtFirst.strftime("%d/%m/%Y %H:%M:%S") if pd.notna(dtFirst) else str(dfFolio["fecha_hora"].iloc[0])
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
        lineasResumenHtml = "".join(
            f'<div class="detalle-linea">'
            f'<div><strong>{it["cantidad"]}x {it["producto"]}</strong><br>'
            f'<span style="font-size:12px;color:#795548;">{", ".join(x["nombre"] for x in it["extras"]) or "Sin extras"}'
            f'{" · Nota: " + it["notas"] if it["notas"] != "Ninguna" else ""}</span></div>'
            f'<strong>${it["precio"] * it["cantidad"] + sum(x["precio"] for x in it["extras"]) * it["cantidad"]:,.2f}</strong>'
            f'</div>'
            for it in itemsTicket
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
            st.markdown(
                f"""
                <div class="editar-panel-header">
                    <p class="editar-panel-titulo">Editar extras y notas</p>
                    <p class="editar-panel-sub">Personaliza cada producto de {folioSel}.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.form(f"form_editar_multi_{folioSel}"):
                edicionesInputs = []
                for idxR, (_, r) in enumerate(dfFolio.iterrows(), start=1):
                    nombresExU = extrasPorUnidad.get(idxR, extrasGenerales)
                    defKeysU = [k for k, v in extras_menu.items() if v["nombre"].strip().lower() in nombresExU]
                    notaDefU = notasPorUnidad.get(idxR, notasGenerales)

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
                        key=f"ed_nt_{folioSel}_{idxR}",
                    )
                    edicionesInputs.append({"ex_keys": exSelU, "notas": ntSelU})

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
                    _actualizar_venta_cajero_unidades(engine, usuario, folioSel, idMongoActual, dfFolio, edicionesListas)
                    st.session_state["ventas_modo_accion"] = "ver"
                    st.success(f"Ticket {folioSel} actualizado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al actualizar: {error_pg(e)}")

        elif modoAccion == "eliminar":
            st.markdown(
                f"""
                <div class="confirm-eliminar-box">
                    <p class="confirm-eliminar-titulo">Confirmar eliminación · {folioSel}</p>
                    <p class="confirm-eliminar-texto">Se devolverán las unidades al inventario y se borrará el ticket.</p>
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
                        st.session_state.pop("ventas_folio_select_widget", None)
                        st.success(f"Ticket {folioSel} eliminado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al eliminar: {error_pg(e)}")
            with cDelNo:
                if st.button("Cancelar", type="secondary", use_container_width=True, key=f"canc_del_{folioSel}"):
                    st.session_state["ventas_modo_accion"] = "ver"
                    st.rerun()


def _vista_ventas(engine):
    """Muestra indicadores generales, podio Top 2 empleados y Top 10 productos con consultas analiticas OLAP"""
    st.subheader("Ventas e Ingresos Generales")

    with engine.connect() as conn:
        dfPed = pd.read_sql(
            text("""
                SELECT
                    p.id_pedido,
                    p.folio,
                    TO_CHAR(p.fecha_hora, 'DD/MM/YYYY HH24:MI:SS') AS fecha_hora,
                    COALESCE(NULLIF(p.total_base, 0), det.suma_base, 0) AS total_base,
                    COALESCE(NULLIF(p.total_extras, 0), det.suma_extras, 0) AS total_extras,
                    COALESCE(NULLIF(p.total_final, 0), det.suma_total, 0) AS total_final,
                    COALESCE(
                        (e.nombre).primer_nombre || ' ' || (e.nombre).apellidop,
                        'Empleado #' || p.id_empleado
                    ) AS cajero
                FROM public.pedidos p
                LEFT JOIN (
                    SELECT
                        id_pedido,
                        SUM(subtotal_base) AS suma_base,
                        SUM(subtotal_extras) AS suma_extras,
                        SUM(subtotal_linea) AS suma_total
                    FROM public.detalle_pedido
                    GROUP BY id_pedido
                ) det ON p.id_pedido = det.id_pedido
                LEFT JOIN public.empleados e ON p.id_empleado = e.id_empleado
                ORDER BY p.fecha_hora DESC;
            """),
            conn,
        )

        # Consulta analitica OLAP: Top 2 empleados con RANK() OVER y porcentaje de participacion
        dfTopEmpleados = pd.read_sql(
            text("""
                WITH pedidos_reales AS (
                    SELECT
                        p.id_pedido,
                        p.id_empleado,
                        COALESCE(NULLIF(p.total_final, 0), SUM(d.subtotal_linea), 0) AS monto_pedido
                    FROM public.pedidos p
                    LEFT JOIN public.detalle_pedido d ON p.id_pedido = d.id_pedido
                    GROUP BY p.id_pedido, p.id_empleado, p.total_final
                )
                SELECT
                    e.id_empleado,
                    TRIM(
                        COALESCE((e.nombre).primer_nombre, '') || ' ' ||
                        COALESCE((e.nombre).apellidop, '') || ' ' ||
                        COALESCE((e.nombre).apellidom, '')
                    ) AS empleado,
                    e.rol,
                    COUNT(DISTINCT pr.id_pedido) AS tickets_atendidos,
                    COALESCE(SUM(pr.monto_pedido), 0) AS total_vendido,
                    COALESCE(
                        ROUND(
                            COALESCE(SUM(pr.monto_pedido), 0) * 100.0 /
                            NULLIF(SUM(COALESCE(SUM(pr.monto_pedido), 0)) OVER (), 0),
                            2
                        ),
                        0
                    ) AS porcentaje_ingresos,
                    RANK() OVER (
                        ORDER BY COALESCE(SUM(pr.monto_pedido), 0) DESC, COUNT(DISTINCT pr.id_pedido) DESC
                    ) AS ranking
                FROM public.empleados e
                JOIN pedidos_reales pr ON pr.id_empleado = e.id_empleado
                GROUP BY e.id_empleado, e.nombre, e.rol
                ORDER BY ranking ASC, total_vendido DESC
                LIMIT 2;
            """),
            conn,
        )

        # Consulta analitica OLAP: Top 10 productos con RANK() OVER global y DENSE_RANK() PARTITION BY tipo_menu
        dfTop10Productos = pd.read_sql(
            text("""
                SELECT
                    RANK() OVER (
                        ORDER BY SUM(d.cantidad) DESC, SUM(d.subtotal_linea) DESC
                    ) AS posicion,
                    DENSE_RANK() OVER (
                        PARTITION BY d.tipo_menu
                        ORDER BY SUM(d.cantidad) DESC, SUM(d.subtotal_linea) DESC
                    ) AS rank_categoria,
                    d.tipo_menu,
                    d.id_item,
                    COALESCE(bc.clave, bf.clave, rp.clave, 'N/A') AS clave,
                    COALESCE(bc.nombre, bf.nombre, rp.nombre, 'Ítem #' || d.id_item) AS producto,
                    SUM(d.cantidad) AS unidades_vendidas,
                    SUM(d.subtotal_base) AS ingresos_base,
                    SUM(d.subtotal_extras) AS ingresos_extras,
                    SUM(d.subtotal_linea) AS ingresos_totales
                FROM public.detalle_pedido d
                LEFT JOIN public.bebidas_calientes bc
                    ON d.tipo_menu = 'bebida_caliente' AND d.id_item = bc.id_bebida_caliente
                LEFT JOIN public.bebidas_frias bf
                    ON d.tipo_menu = 'bebida_fria' AND d.id_item = bf.id_bebida_fria
                LEFT JOIN public.reposteria rp
                    ON d.tipo_menu = 'reposteria' AND d.id_item = rp.id_reposteria
                GROUP BY d.tipo_menu, d.id_item, bc.clave, bf.clave, rp.clave, bc.nombre, bf.nombre, rp.nombre
                ORDER BY unidades_vendidas DESC, ingresos_totales DESC
                LIMIT 10;
            """),
            conn,
        )

        # Consulta analitica con ROLLUP para subtotales por categoria y total general
        dfRollupCat = pd.read_sql(
            text("""
                SELECT
                    COALESCE(d.tipo_menu, 'TOTAL GENERAL') AS categoria,
                    SUM(d.cantidad) AS unidades,
                    SUM(d.subtotal_linea) AS ingresos
                FROM public.detalle_pedido d
                GROUP BY ROLLUP (d.tipo_menu)
                ORDER BY GROUPING(d.tipo_menu) ASC, ingresos DESC;
            """),
            conn,
        )

    if dfPed.empty:
        st.info("Aún no hay ventas registradas en el sistema.")
        return

    ingresosTotales = float(dfPed["total_final"].fillna(0).sum())
    ingresosExtras = float(dfPed["total_extras"].fillna(0).sum())
    totalTickets = len(dfPed)
    ticketPromedio = ingresosTotales / totalTickets if totalTickets > 0 else 0.0

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f'<div class="tarjeta-kpi"><div class="tarjeta-kpi-titulo">Ingresos totales</div>'
            f'<div class="tarjeta-kpi-valor">${ingresosTotales:,.2f}</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f'<div class="tarjeta-kpi-matcha"><div class="tarjeta-kpi-titulo">Tickets emitidos</div>'
            f'<div class="tarjeta-kpi-valor">{totalTickets}</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="tarjeta-kpi"><div class="tarjeta-kpi-titulo">Ticket promedio</div>'
            f'<div class="tarjeta-kpi-valor">${ticketPromedio:,.2f}</div></div>',
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f'<div class="tarjeta-kpi-matcha"><div class="tarjeta-kpi-titulo">Ingresos por extras</div>'
            f'<div class="tarjeta-kpi-valor">${ingresosExtras:,.2f}</div></div>',
            unsafe_allow_html=True,
        )

    # Podio Top 2 Empleados
    st.markdown("")
    st.markdown("#### Top 2 Empleados con Mayores Ventas")
    if dfTopEmpleados.empty:
        st.info("Aún no hay ventas por empleado para mostrar el podio.")
    else:
        colsPodio = st.columns(2, gap="large")
        for idx, (_, empRow) in enumerate(dfTopEmpleados.iterrows()):
            esPrimero = idx == 0
            claseCard = "podio-card-oro" if esPrimero else "podio-card-plata"
            claseBadge = "podio-badge podio-badge-oro" if esPrimero else "podio-badge podio-badge-plata"
            etiquetaPuesto = f"#{int(empRow['ranking'])} · Mayor recaudación" if esPrimero else f"#{int(empRow['ranking'])} · Segundo lugar"
            with colsPodio[idx]:
                st.markdown(
                    f"""
                    <div class="{claseCard}">
                        <span class="{claseBadge}">{etiquetaPuesto}</span>
                        <p class="podio-nombre">{empRow['empleado']}</p>
                        <div class="podio-rol">{empRow['rol']} · ID #{int(empRow['id_empleado'])}</div>
                        <div class="podio-metricas">
                            <span><strong>{int(empRow['tickets_atendidos'])}</strong> tickets</span>
                            <span><strong>{float(empRow['porcentaje_ingresos']):.1f}%</strong> del total</span>
                            <span style="font-size:17px;font-weight:800;color:#3E2723;">${float(empRow['total_vendido']):,.2f}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # Top 10 Productos y desglose por categoria
    st.markdown("")
    st.markdown("#### Top 10 Productos Más Vendidos")
    if dfTop10Productos.empty:
        st.info("Aún no hay detalle de productos vendidos.")
    else:
        g1, g2 = st.columns([1.25, 1], gap="large")
        with g1:
            figTop10 = px.bar(
                dfTop10Productos,
                x="unidades_vendidas",
                y="producto",
                orientation="h",
                title="Ranking Top 10 por Unidades Vendidas",
                labels={"unidades_vendidas": "Unidades", "producto": "Producto"},
                color_discrete_sequence=["#C87D55"],
            )
            figTop10.update_layout(
                yaxis={"categoryorder": "total ascending"},
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(figTop10, use_container_width=True)

        with g2:
            dfCatSolo = dfRollupCat[dfRollupCat["categoria"] != "TOTAL GENERAL"].copy()
            if not dfCatSolo.empty:
                dfCatSolo["Categoría"] = dfCatSolo["categoria"].map(lambda m: menuLabels.get(m, m))
                figCat = px.bar(
                    dfCatSolo,
                    x="Categoría",
                    y="ingresos",
                    title="Ingresos por Categoría (ROLLUP)",
                    labels={"ingresos": "Ingresos ($)"},
                    color_discrete_sequence=["#6F4E37"],
                )
                figCat.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(figCat, use_container_width=True)

        dfTopShow = dfTop10Productos.copy()
        dfTopShow["tipo_menu"] = dfTopShow["tipo_menu"].map(lambda m: menuLabels.get(m, m))
        st.dataframe(
            _estilizar_tabla(
                dfTopShow[[
                    "posicion", "clave", "producto", "tipo_menu",
                    "rank_categoria", "unidades_vendidas", "ingresos_base",
                    "ingresos_extras", "ingresos_totales",
                ]].rename(
                    columns={
                        "posicion": "Top",
                        "clave": "Clave",
                        "producto": "Producto",
                        "tipo_menu": "Categoría",
                        "rank_categoria": "Pos. en Categoría",
                        "unidades_vendidas": "Unidades",
                        "ingresos_base": "Base ($)",
                        "ingresos_extras": "Extras ($)",
                        "ingresos_totales": "Total ($)",
                    }
                )
            ),
            use_container_width=True,
            hide_index=True,
        )

    st.markdown("#### Historial de Pedidos")
    st.dataframe(
        _estilizar_tabla(
            dfPed[["folio", "fecha_hora", "cajero", "total_base", "total_extras", "total_final"]].rename(
                columns={
                    "folio": "Folio",
                    "fecha_hora": "Fecha y Hora",
                    "cajero": "Atendió",
                    "total_base": "Base ($)",
                    "total_extras": "Extras ($)",
                    "total_final": "Total ($)",
                }
            )
        ),
        use_container_width=True,
        hide_index=True,
    )


def _vista_productos(engine):
    """Muestra los productos y deja agregar, editar, surtir o quitar cosas del menu"""
    st.subheader("Carta de Productos y Almacén")

    tablasInfo = {
        "bebida_caliente": {"tabla": "public.bebidas_calientes", "col_id": "id_bebida_caliente", "etiqueta": "Café Caliente"},
        "bebida_fria": {"tabla": "public.bebidas_frias", "col_id": "id_bebida_fria", "etiqueta": "Café Frío"},
        "reposteria": {"tabla": "public.reposteria", "col_id": "id_reposteria", "etiqueta": "Repostería"},
    }

    dfCat = _catalogo_general(engine, "todos")

    totalArticulos = len(dfCat)
    unidadesTotales = int(dfCat["stock_unidades"].fillna(0).sum()) if not dfCat.empty else 0
    valorAlmacen = float((dfCat["precio_base"].fillna(0) * dfCat["stock_unidades"].fillna(0)).sum()) if not dfCat.empty else 0.0
    alertasStock = int((dfCat["stock_unidades"].fillna(0) < 10).sum()) if not dfCat.empty else 0

    st.markdown(f"""
        <div class="franja-pizarra">
            <div class="pizarra-bloque">
                <div class="pizarra-etiqueta">Variedades</div>
                <div class="pizarra-dato">{totalArticulos} productos</div>
            </div>
            <div class="pizarra-bloque">
                <div class="pizarra-etiqueta">Existencias</div>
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

        dfSubVitrina = dfCat[dfCat["tipo_menu"] == catVista] if not dfCat.empty else pd.DataFrame()
        if dfSubVitrina.empty:
            st.info("No hay artículos en esta sección.")
        else:
            colsGrid = st.columns(2)
            for idx, (_, prod) in enumerate(dfSubVitrina.iterrows()):
                stockActual = int(prod["stock_unidades"] or 0)
                porcentaje = min(100, int((stockActual / 40) * 100))
                if stockActual == 0:
                    colorBarra = "#C97A7E"
                    estadoTxt = "Agotado"
                elif stockActual < 10:
                    colorBarra = "#D4A373"
                    estadoTxt = f"Stock bajo · {stockActual} uds."
                else:
                    colorBarra = "#6B8E6E"
                    estadoTxt = f"Disponible · {stockActual} uds."

                imgProd = _buscar_imagen_producto(str(prod["tipo_menu"]), prod.get("clave"), int(prod["id_item"]))
                with colsGrid[idx % 2]:
                    st.markdown(f"""
                        <div class="ficha-producto">
                            {_imagen_html(str(imgProd) if imgProd else None, alto=120)}
                            <div class="ficha-encabezado" style="margin-top:8px;">
                                <span class="sello-clave">{prod['clave']}</span>
                                <span class="precio-ficha">${float(prod['precio_base'] or 0):.2f}</span>
                            </div>
                            <div class="nombre-ficha">{prod['nombre']}</div>
                            <div style="font-size:12px;color:#6F4E37;font-weight:600;">{estadoTxt}</div>
                            <div class="barra-fondo">
                                <div style="background-color:{colorBarra};width:{porcentaje}%;height:100%;border-radius:999px;"></div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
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

        actualizadoOk = st.session_state.pop("prod_actualizado_ok", False)
        if actualizadoOk:
            st.session_state["radio_accion_prod"] = "Nuevo artículo"

        accion = st.radio(
            "Operación:",
            options=["Nuevo artículo", "Editar producto", "Quitar de carta"],
            horizontal=True,
            key="radio_accion_prod",
        )

        if accion == "Nuevo artículo":
            catN = st.selectbox(
                "Sección *",
                options=["bebida_caliente", "bebida_fria", "reposteria"],
                format_func=lambda k: tablasInfo[k]["etiqueta"],
                key="sel_cat_nuevo_prod",
            )
            with engine.connect() as conn:
                idAuto, claveAuto = _siguiente_id_y_clave_producto(conn, catN)

            with st.form("form_nuevo_producto", clear_on_submit=True):
                st.markdown('<div class="seccion-form">Alta en la carta</div>', unsafe_allow_html=True)
                cId, cCl = st.columns(2)
                cId.text_input("ID automático", value=str(idAuto), disabled=True)
                cCl.text_input("Clave automática", value=claveAuto, disabled=True)
                nomN = st.text_input("Nombre del producto *", placeholder="Ej. Moka Blanco")
                cP1, cP2 = st.columns(2)
                preN = cP1.number_input("Precio ($) *", min_value=1.0, value=48.0, step=1.0)
                stkN = cP2.number_input("Stock inicial *", min_value=0, value=25, step=1)
                btnAlta = st.form_submit_button("Agregar a la carta", type="primary", use_container_width=True)

            if actualizadoOk:
                st.success("Artículo actualizado correctamente.")

            if btnAlta:
                if not nomN.strip():
                    st.warning("Escribe el nombre del producto.")
                else:
                    info = tablasInfo[catN]
                    try:
                        with engine.begin() as conn:
                            idFinal, claveFinal = _siguiente_id_y_clave_producto(conn, catN)
                            conn.execute(
                                text(f"""
                                    INSERT INTO {info['tabla']} ({info['col_id']}, clave, nombre, precio_base, stock_unidades)
                                    VALUES (:id_item, :clave, :nombre, :precio, :stock);
                                """),
                                {"id_item": int(idFinal), "clave": claveFinal, "nombre": nomN.strip(), "precio": float(preN), "stock": int(stkN)},
                            )
                        st.success(f"'{nomN.strip()}' agregado ({claveFinal}).")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al registrar: {error_pg(e)}")

        elif accion == "Editar producto":
            catE = st.selectbox(
                "Sección:",
                options=["bebida_caliente", "bebida_fria", "reposteria"],
                format_func=lambda k: tablasInfo[k]["etiqueta"],
                key="sel_cat_edit_lat",
            )
            dfE = dfCat[dfCat["tipo_menu"] == catE] if not dfCat.empty else pd.DataFrame()
            if dfE.empty:
                st.info("No hay artículos en esta sección.")
            else:
                mapaE = {int(k): v for k, v in dfE.set_index("id_item").to_dict("index").items()}
                idE = int(st.selectbox(
                    "Artículo:",
                    options=list(mapaE.keys()),
                    format_func=lambda i: f"{mapaE[i]['clave']} · {mapaE[i]['nombre']}",
                    key="sel_item_edit_lat",
                ))
                actual = mapaE[idE]
                with st.form("form_editar_producto"):
                    nomE = st.text_input("Nombre", value=str(actual["nombre"]))
                    cE1, cE2 = st.columns(2)
                    preE = cE1.number_input("Precio ($)", min_value=1.0, value=float(actual["precio_base"] or 1.0), step=1.0)
                    stkE = cE2.number_input("Existencias", min_value=0, value=int(actual["stock_unidades"] or 0), step=1)
                    btnEd = st.form_submit_button("Actualizar artículo", type="primary", use_container_width=True)

                if btnEd:
                    if not nomE.strip():
                        st.warning("El nombre no puede estar vacío.")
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
                                    {"nombre": nomE.strip(), "precio": float(preE), "stock": int(stkE), "id": int(idE)},
                                )
                            st.session_state["prod_actualizado_ok"] = True
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error al actualizar: {error_pg(e)}")

        else:
            catD = st.selectbox(
                "Sección:",
                options=["bebida_caliente", "bebida_fria", "reposteria"],
                format_func=lambda k: tablasInfo[k]["etiqueta"],
                key="sel_cat_del_lat",
            )
            dfD = dfCat[dfCat["tipo_menu"] == catD] if not dfCat.empty else pd.DataFrame()
            if dfD.empty:
                st.info("No hay artículos en esta sección.")
            else:
                mapaD = {int(k): v for k, v in dfD.set_index("id_item").to_dict("index").items()}
                idD = int(st.selectbox(
                    "Artículo a retirar:",
                    options=list(mapaD.keys()),
                    format_func=lambda i: f"{mapaD[i]['clave']} · {mapaD[i]['nombre']}",
                    key="sel_item_del_lat",
                ))
                st.markdown("""
                    <div class="caja-baja">
                        <div class="dato-item">
                            Si el producto tiene ventas registradas, deja su stock en <strong>0</strong> en edición para no afectar tickets históricos.
                        </div>
                    </div><br>
                """, unsafe_allow_html=True)
                if st.button("Eliminar de la carta", type="primary", use_container_width=True, key="btn_borrar_lat"):
                    info = tablasInfo[catD]
                    try:
                        with engine.begin() as conn:
                            conn.execute(text(f"DELETE FROM {info['tabla']} WHERE {info['col_id']} = :id;"), {"id": int(idD)})
                        st.session_state["prod_eliminado_ok"] = True
                        st.rerun()
                    except Exception as e:
                        st.error(f"No se pudo eliminar: {error_pg(e)}")

            if st.session_state.pop("prod_eliminado_ok", False):
                st.success("Producto eliminado correctamente.")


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
    return f"({','.join(limpios)})" if hayDato else None


def _vista_empleados(engine, usuario: dict):
    """Permite registrar empleados, cambiar datos o darlos de baja"""
    st.subheader("Gestión de Personal")

    with engine.connect() as conn:
        dfEmp = pd.read_sql(
            text("""
                SELECT
                    id_empleado, curp,
                    (nombre).primer_nombre AS primer_nombre,
                    (nombre).apellidop AS apellidop,
                    (nombre).apellidom AS apellidom,
                    (direccion).calle AS calle,
                    (direccion).numero AS numero,
                    (direccion).colonia AS colonia,
                    (direccion).ciudad AS ciudad,
                    rol, salario, id_supervisor, activo
                FROM public.empleados
                ORDER BY id_empleado;
            """),
            conn,
        )

    totalPersonal = len(dfEmp)
    activosMask = dfEmp["activo"].fillna(False).astype(bool) if not dfEmp.empty else pd.Series(dtype=bool)
    activosTotales = int(activosMask.sum())
    nominaTotal = float(dfEmp.loc[activosMask, "salario"].fillna(0).sum()) if not dfEmp.empty else 0.0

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
                <div style="font-size:13px;opacity:0.92;margin-bottom:6px;">Nómina activa</div>
                <div style="font-size:28px;font-weight:800;">${nominaTotal:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("")
    st.markdown("#### Directorio de empleados")

    filasEmpHtml = []
    for _, r in dfEmp.iterrows():
        nomCompleto = " ".join(x for x in [str(r["primer_nombre"] or ""), str(r["apellidop"] or ""), str(r["apellidom"] or "")] if x.strip())
        dirParts = [str(r["calle"] or "").strip(), f"#{r['numero']}" if str(r["numero"] or "").strip() else "", str(r["colonia"] or "").strip(), str(r["ciudad"] or "").strip()]
        domicilio = ", ".join(p for p in dirParts if p) or "Sin domicilio"
        estadoPill = '<span class="pill-estado-ok">Activo</span>' if bool(r["activo"]) else '<span class="pill-inactivo">Inactivo</span>'
        supTxt = str(r["id_supervisor"]).strip() if pd.notna(r["id_supervisor"]) and str(r["id_supervisor"]).strip() else "—"
        filasEmpHtml.append(
            f'<tr>'
            f'<td style="font-weight:700;">#{int(r["id_empleado"])}</td>'
            f'<td style="font-family:monospace;font-size:12.5px;">{r["curp"]}</td>'
            f'<td style="font-weight:700;">{nomCompleto}</td>'
            f'<td><span class="pill-cat" style="text-transform:capitalize;">{r["rol"]}</span></td>'
            f'<td style="font-weight:700;color:#5D4037;">${float(r["salario"] or 0):,.2f}</td>'
            f'<td style="font-size:12.5px;color:#6D4C41;">{domicilio}</td>'
            f'<td style="font-family:monospace;font-size:12px;color:#795548;">{supTxt}</td>'
            f'<td>{estadoPill}</td>'
            f'</tr>'
        )

    tablaEmpHtml = (
        '<div class="emp-board">'
        '<table class="emp-table">'
        '<thead><tr>'
        '<th>ID</th><th>CURP</th><th>Nombre completo</th><th>Puesto</th>'
        '<th>Salario</th><th>Domicilio</th><th>Supervisor</th><th>Estado</th>'
        '</tr></thead>'
        f'<tbody>{"".join(filasEmpHtml)}</tbody>'
        '</table>'
        '</div>'
    )
    st.markdown(tablaEmpHtml, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    tAlta, tEditar, tBaja = st.tabs(["Registrar nuevo", "Actualizar datos", "Baja o eliminación"])
    rolesDisponibles = ["cajero", "barista", "gerente"]

    with tAlta:
        with st.form("alta_emp", clear_on_submit=True):
            st.markdown('<div class="seccion-form">1. Identidad</div>', unsafe_allow_html=True)
            c1, c2, c3, c4 = st.columns(4)
            curp = c1.text_input("CURP *", max_chars=18)
            nombre = c2.text_input("Nombre *")
            apellidop = c3.text_input("Apellido paterno *")
            apellidom = c4.text_input("Apellido materno")

            st.markdown('<div class="seccion-form">2. Puesto y salario</div>', unsafe_allow_html=True)
            c5, c6, c7 = st.columns(3)
            rol = c5.selectbox("Puesto *", options=rolesDisponibles)
            salario = c6.number_input("Salario mensual *", min_value=0.0, value=12000.0, step=500.0)
            sup = c7.selectbox("CURP supervisor", options=["Sin supervisor"] + dfEmp["curp"].dropna().tolist())

            st.markdown('<div class="seccion-form">3. Domicilio</div>', unsafe_allow_html=True)
            c8, c9, c10, c11 = st.columns(4)
            calle = c8.text_input("Calle")
            numero = c9.text_input("Número")
            colonia = c10.text_input("Colonia")
            ciudad = c11.text_input("Ciudad")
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
                    st.success("Empleado registrado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al agregar: {error_pg(e)}")

    with tEditar:
        if dfEmp.empty:
            st.info("No hay empleados registrados.")
        else:
            mapa = {int(k): v for k, v in dfEmp.set_index("id_empleado").to_dict("index").items()}
            idSel = int(st.selectbox("Empleado:", options=list(mapa.keys()), format_func=lambda i: f"#{i} · {mapa[i]['primer_nombre']} {mapa[i]['apellidop']} ({mapa[i]['rol']})"))
            emp = mapa[idSel]

            with st.form("editar_emp"):
                e1, e2, e3 = st.columns(3)
                n1 = e1.text_input("Nombre", value=str(emp["primer_nombre"] or ""))
                n2 = e2.text_input("Apellido paterno", value=str(emp["apellidop"] or ""))
                n3 = e3.text_input("Apellido materno", value=str(emp["apellidom"] or ""))

                e4, e5, e6 = st.columns(3)
                idxRol = rolesDisponibles.index(emp["rol"]) if emp["rol"] in rolesDisponibles else 0
                rSel = e4.selectbox("Puesto", options=rolesDisponibles, index=idxRol)
                salSel = e5.number_input("Salario mensual", min_value=0.0, value=float(emp["salario"] or 0.0), step=500.0)
                actSel = e6.checkbox("Activo en turno", value=bool(emp["activo"]))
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
        idsBaja = [int(i) for i in dfEmp["id_empleado"].tolist() if int(i) != int(usuario["id_empleado"])]
        if not idsBaja:
            st.info("No hay otros empleados disponibles.")
        else:
            mapa = {int(k): v for k, v in dfEmp.set_index("id_empleado").to_dict("index").items()}
            idDel = int(st.selectbox("Empleado:", options=idsBaja, format_func=lambda i: f"#{i} · {mapa[i]['primer_nombre']} {mapa[i]['apellidop']} ({mapa[i]['curp']})"))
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
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("Persistencia Políglota")
        st.caption("• PostgreSQL: Transacciones, tipos compuestos y stock")
        st.caption("• MongoDB: Extras y notas embebidas por unidad")

        st.markdown("---")
        if st.button("Cerrar sesión", use_container_width=True, key="btn_cerrar_sesion_side"):
            st.session_state.usuario_logueado = None
            for k in ("ticket_recien_cobrado", "carrito_unidades", "ventas_folio_activo", "ventas_folio_select_widget", "ventas_modo_accion"):
                st.session_state.pop(k, None)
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
        return

    if rol == "cajero":
        tabPedidos, tabVentas = st.tabs(["Pedidos", "Ventas"])
        with tabPedidos:
            _apartado_pos(engine, usuario, extrasMenu)
        with tabVentas:
            _apartado_ventas(engine, usuario, extrasMenu)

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
        st.warning(f"El rol '{rol}' no tiene permisos asignados.")