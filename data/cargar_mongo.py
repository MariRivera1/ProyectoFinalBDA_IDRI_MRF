from pathlib import Path
import pandas as pd
from pymongo import MongoClient

ruta_csv=Path("dataset_cafeteria.csv")
if not ruta_csv.exists():
    ruta_csv=Path("data/dataset_cafeteria.csv")

df=pd.read_csv(ruta_csv)
df_extras=df[
    df["id_mongo"].notna() & (df["id_mongo"].astype(str).str.strip() != "")
].copy()

client=MongoClient("mongodb://localhost:27017/")
col=client["cafeteria_bd"]["extras_pedidos"]
col.delete_many({})
col.insert_many(df_extras.to_dict(orient="records"))

print("Documentos cargados:", col.count_documents({}))
client.close()