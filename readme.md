# Sistema de Gestión y Cobro de Cafetería — Cafetería Aromitz

Aplicación web desarrollada en Python con **Streamlit** conectada a **PostgreSQL** y **MongoDB** (persistencia políglota) para gestionar el catálogo dividido (bebidas calientes, bebidas frías y repostería), el registro y cobro transaccional de pedidos, el control de inventario, el ranking de productos y el análisis de ingresos base vs. extras, implementando control de acceso basado en roles en ambos motores.

## Integrantes

- Itzia Dayanna Rayón Illescas
- Mariana Rivera Felipe


## Estructura del Repositorio

- `src/` : Código fuente de la aplicación en Streamlit (`app.py`, `cafeteria.py`) y gestión de conexiones por rol.
- `scripts/` : Scripts SQL para la creación de la base de datos `bd_cafeteria`, tablas, procedimientos, roles y permisos en PostgreSQL.
- `data/` : Dataset inicial (`dataset_cafeteria.csv`), script de carga inicial NoSQL (`cargar_mongo.py`), logotipo e imágenes del catálogo (`menu/`).
- `doc/` : Archivos finales de documentación técnica, diagramas y evidencias.


## Clonación

```bash
git clone [https://github.com/MariRivera1/ProyectoFinalBDA_IDRI_MRF.git]
cd ProyectoFinalBDA_IDRI_MRF
```

## Dependencias y Entorno

Instalar las librerías necesarias:
```bash
pip install streamlit psycopg2-binary sqlalchemy pymongo pandas plotly
```

### Configuración de Bases de Datos y Seguridad 

### 1. PostgreSQL
1. Crear la base de datos 
2. Ejecutar los scripts SQL ubicados en `scripts/` para generar el esquema relacional y los usuarios por rol.

### 2. MongoDB (`cafeteria_bd`)
1. Cargar los datos iniciales desde `data/` (o mediante el botón **Cargar CSV** en la interfaz) y configurar los usuarios por rol (`usr_cajero_mongo` con permiso `readWrite` y `usr_reportes_mongo` con permiso `read`) sobre la colección `extras_pedidos`.

### 3. Credenciales en Streamlit
Crear el archivo `.streamlit/secrets.toml` en la raíz del proyecto con las URLs de conexión por rol:

```toml
[connections.postgresql]
url_login   = "postgresql://usr_login_aromitz:<PASSWORD_LOGIN>@localhost:5432/bd_cafeteria?client_encoding=utf8"
url_cajero  = "postgresql://usr_cajero_aromitz:<PASSWORD_CAJERO>@localhost:5432/bd_cafeteria?client_encoding=utf8"
url_gerente = "postgresql://usr_gerente_aromitz:<PASSWORD_GERENTE>@localhost:5432/bd_cafeteria?client_encoding=utf8"

[mongodb]
uri_cajero   = "mongodb://usr_cajero_mongo:<PASSWORD_MONGO_CAJERO>@localhost:27017/cafeteria_bd?authSource=cafeteria_bd"
uri_reportes = "mongodb://usr_reportes_mongo:<PASSWORD_MONGO_REPORTES>@localhost:27017/cafeteria_bd?authSource=cafeteria_bd"
database     = "cafeteria_bd"
collection   = "extras_pedidos"
```

## Ejecución

Desde la raíz del proyecto, ejecutar:

```bash
python -m streamlit run src/app.py
```

## Evidencias

En la carpeta `doc/` se encuentran el documento técnico en PDF, los diagramas de arquitectura y modelado, el diccionario de datos y las capturas de ejecución, pruebas de errores/transacciones y consultas analíticas.
