import os
import logging
from database import db_connection, insert_data
from scraper import run_scraping
from dotenv import load_dotenv

logging.basicConfig(
    filename='main.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    logging.info('--- Start properties pipeline ---')
    
    # 1. Parameters
    BASE = 'https://propiedades.com'
    URL = f'{BASE}/jardines-alcalde-guadalajara&guadalajara-centro-guadalajara&americana-guadalajara&colomos-providencia-guadalajara&chapalita-guadalajara/casas#remates=2'
    
    #. 2 Run scraping
    logging.info('Phase 1. Extract data...')
    data_houses = run_scraping(URL=URL, limit_pages=45) 

    if not data_houses:
        logging.error("Data wasn't take it. Cancel DB operations")
        
    logging.info(f'Extraction success. {len(data_houses)} properties ready')
    
    # 3. Save in database 
    logging.info('Phase 2. Load in database...')
    load_dotenv()
    # Extract variables
    USERNAME = os.getenv('MONGO_USERNAME')
    PASSWORD = os.getenv('MONGO_PASSWORD')
    URI = f"mongodb+srv://{USERNAME}:{PASSWORD}@cluster0.vvjwfaj.mongodb.net/?appName=Cluster0"
    
    collection_houses = db_connection(uri=URI, db_name='inmobiliaria', collection='casas')
    
    if collection_houses is not None:
        insert_data(collection_houses, data_houses)
    else:
        logging.error("Connection failed. Data wasn't complete")
    
    logging.info('--- End Pipeline ---')
    
if __name__ == '__main__':
    main()