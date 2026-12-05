# Sistema de Combate de Incendios Forestales y brigadas

Aplicación en Python con Streamlit conectada a PostgreSQL y MongoDB para gestionar frentes de incendio, brigadas, despachos y reportes de campo.

## Estructura del Repositorio

* `src/` : Código de la aplicación en Streamlit y conexión a las bases de datos.
* `scripts/` : Scripts de creación de tablas/colecciones, datos, roles/privilegios y consultas.
* `data/` : Datos de muestra o generadores de datos.
* `doc/` : Documento técnico final en PDF, diagramas y diccionario de datos.
* `README.md` : Guía rápida del proyecto.

## Clonación

```bash
git clone https://github.com/MariRivera1/ProyectoFinalBDA_IDRI_MRF.git
cd ProyectoFinalBDA_IDRI_MRF
```

## Dependencias y Entorno

Instalar las librerías necesarias:
```bash
pip install streamlit psycopg2-binary sqlalchemy pymongo pandas plotly
```

## Configuración de Bases de Datos

1. **PostgreSQL:** Crear la base de datos y ejecuta los scripts de tablas, roles/privilegios, transacciones y consultas ubicados en `scripts/`.
2. **MongoDB:** Iniciar el servicio o clúster y cargar las colecciones y datos de muestra desde `scripts/` o `data/`.
3. Configurar con las credenciales de conexión en `.streamlit/secrets.toml` por ejemplo:
```toml
[connections.postgresql]
dialect = "postgresql"
host = "localhost"
port = 5432
database = "incendios_bda"
username = "usuario"
password = "password"

[mongodb]
uri = "mongodb://localhost:27017/"
database = "rescate_incendios"
```

## Ejecución

Desde la raíz del proyecto, ejecutar:

```bash
streamlit run src/app.py
```

## Evidencias

En la carpeta `doc/` y en la carpeta `Recursos/` se encuentran las capturas de ejecución, pruebas de errores y transacciones, consultas avanzadas y el documento técnico final en PDF.