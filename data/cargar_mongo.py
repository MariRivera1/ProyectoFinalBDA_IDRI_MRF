from pathlib import Path
import pandas as pd
from pymongo import MongoClient

ruta_csv=Path("dataset_cafeteria.csv")
if not ruta_csv.exists():
    ruta_csv=Path("data/dataset_cafeteria.csv")

df=pd.read_csv(ruta_csv)
df_extras=df[
    df["id_mongo"].notna()&(df["id_mongo"].astype(str).str.strip()!="")
].copy()

# conservamos solo campos de enlace del pedido y el detalle de extras en mongo
cols_mongo=[c for c in ["id_mongo","folio","fecha_hora","detalle_extras_mongo"] if c in df_extras.columns]
docs_extras=df_extras[cols_mongo].where(pd.notna(df_extras[cols_mongo]),None).to_dict(orient="records")

client=MongoClient("mongodb://localhost:27017/")
try:
    col=client["cafeteria_bd"]["extras_pedidos"]
    col.delete_many({})
    if docs_extras:
        col.insert_many(docs_extras)
    print("Documentos cargados:",col.count_documents({}))
finally:
    client.close()