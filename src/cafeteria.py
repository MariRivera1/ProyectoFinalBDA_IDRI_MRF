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

[data-testid="stExpander"] {
    background-color: #FFFDFB;
    border: 1px solid #E5D9C9;
    border-radius: 10px;
    margin-bottom: 6px;
}

.fila-resumen {
    display: flex;
    justify-content: space-between;
    font-size: 14px;
    color: #5D4037;
    margin: 6px 0;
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