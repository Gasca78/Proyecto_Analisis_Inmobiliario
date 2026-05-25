# 🏙️ Real Estate Data Pipeline: Web Scraping, MongoDB Atlas & EDA

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas_NoSQL-green?logo=mongodb)
![Pandas](https://img.shields.io/badge/Pandas-Data_Cleaning-purple?logo=pandas)
![Data Engineering](https://img.shields.io/badge/Pipeline-ELT-orange)

## 📌 Descripción del Proyecto
Este proyecto es un pipeline de datos **ELT (Extract, Load, Transform)** automatizado, diseñado para analizar el mercado inmobiliario a partir de listados web (Inmuebles24). El sistema extrae datos no estructurados de propiedades en venta/renta, centraliza la información en un clúster de base de datos NoSQL en la nube y ejecuta un análisis exploratorio (EDA) para descubrir tendencias de precios y características del mercado.

El proyecto demuestra habilidades fundamentales de Ingeniería de Datos, incluyendo orquestación modular, manejo seguro de credenciales y diseño de esquemas flexibles para la ingesta de datos web.

## 🏗️ Arquitectura del Flujo de Datos
El proyecto está estructurado de manera modular para garantizar la escalabilidad y el mantenimiento del código:

1. **Extracción Automática (`scraper.py`):** Navegación por paginación y parseo del DOM HTML utilizando `BeautifulSoup4`. Extrae atributos clave como título, ubicación, precio, características (habitaciones, m2) y descripción.
2. **Carga NoSQL (`database.py`):** Ingesta masiva de los diccionarios (documentos JSON) directamente hacia un clúster en la nube de **MongoDB Atlas** mediante `pymongo`.
3. **Orquestación (`main.py`):** Script controlador que maneja el ciclo de vida de la aplicación y protege la cadena de conexión mediante variables de entorno (`dotenv`).
4. **Transformación y Análisis (`01_eda_inmobiliario.ipynb`):** Conexión a la base de datos para extraer los registros en crudo, limpieza de texto mediante expresiones regulares con `pandas` (conversión de precios y metros cuadrados a tipos numéricos) y visualización estadística con `seaborn` y `matplotlib`.

## 🚀 Desafíos Técnicos Resueltos
* **Arquitectura Modular (Separation of Concerns):** Desacoplamiento total entre la lógica de extracción web y las transacciones de base de datos, lo que permite cambiar la fuente de datos o el motor de almacenamiento sin romper el sistema.
* **Resiliencia en el Scraping:** Implementación de manejo de excepciones (`try-except`) campo por campo para evitar que el pipeline colapse ante etiquetas HTML faltantes o estructuras de página inconsistentes.
* **Esquemas Dinámicos (NoSQL):** Aprovechamiento de la flexibilidad de MongoDB para almacenar arrays de características inmobiliarias de longitud variable sin necesidad de alterar un esquema rígido relacional.

## ⚙️ Configuración y Ejecución local

1. Clonar el repositorio:
   ```bash
   git clone [https://github.com/](https://github.com/)[Tu-Usuario]/[Tu-Repositorio].git
   cd [Tu-Repositorio]
2. Instalar las dependencias necesarias:
   ```bash
   pip install -r requirements.txt
3. Crear un archivo .env en la raíz del proyecto para alojar la cadena de conexión de forma segura: 
   ```bash
   MONGO_URI=mongodb+srv://<usuario>:<password>@cluster0.mongodb.net/?retryWrites=true&w=majority
4. Ejecutar el pipeline de extracción y carga:
   ```bash
   python main.py
6. Explorar los datos limpios y las visualizaciones abriendo el notebook:
   ```bash
   jupyter notebook 01_eda_inmobiliario.ipynb
