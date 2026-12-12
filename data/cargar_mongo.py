from pathlib import Path
import tomllib
import pandas as pd
from pymongo import MongoClient

ruta_csv = Path("dataset_cafeteria.csv")
if not ruta_csv.exists():
    ruta_csv = Path("data/dataset_cafeteria.csv")

try:
    df = pd.read_csv(ruta_csv, encoding="utf-8-sig")
except UnicodeDecodeError:
    df = pd.read_csv(ruta_csv, encoding="latin-1")
df_extras = df[
    df["id_mongo"].notna() & (df["id_mongo"].astype(str).str.strip() != "")
].copy()

# conservamos solo campos de enlace del pedido y el detalle de extras en mongo
cols_mongo = [c for c in ["id_mongo", "folio", "fecha_hora", "detalle_extras_mongo"] if c in df_extras.columns]
docs_extras = df_extras[cols_mongo].where(pd.notna(df_extras[cols_mongo]), None).to_dict(orient="records")

# leemos la uri autenticada desde secrets.toml o usamos la credencial operativa del cajero
uri_mongo = "mongodb://usr_cajero_mongo:Mongo_Cajero_2026!@localhost:27017/cafeteria_bd?authSource=cafeteria_bd"
bd_nombre = "cafeteria_bd"
col_nombre = "extras_pedidos"

for ruta_secrets in [Path(".streamlit/secrets.toml"), Path("../.streamlit/secrets.toml")]:
    if ruta_secrets.exists():
        with open(ruta_secrets, "rb") as f:
            cfg = tomllib.load(f).get("mongodb", {})
            uri_mongo = cfg.get("uri_cajero", uri_mongo)
            bd_nombre = cfg.get("database", bd_nombre)
            col_nombre = cfg.get("collection", col_nombre)
        break

client = MongoClient(uri_mongo)
try:
    col = client[bd_nombre][col_nombre]
    col.delete_many({})
    if docs_extras:
        col.insert_many(docs_extras)
    print("Documentos cargados:", col.count_documents({}))
finally:
    client.close()