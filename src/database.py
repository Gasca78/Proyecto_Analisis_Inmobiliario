import logging
import os
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv

# logging.basicConfig(
#     filename='database.txt',
#     level=logging.INFO,
#     format='%(asctime)s - %(levelname)s - %(message)s'
# )

# Load enviroment variables
load_dotenv()
# Extract variablesCon
USERNAME = os.getenv('MONGO_USERNAME')
PASSWORD = os.getenv('MONGO_PASSWORD')

def db_connection(uri, db_name, collection):
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        db = client[db_name]
        logging.info('Conection was success correctly')
        return db[collection]
    except PyMongoError as e:
        logging.error(f'Error al conectar a MongoDB: {e}')
        
def insert_data(collection, data_list):
    """
    Get the MongoDB collection and data list (dictionary) to insert in MongoDB
    """
    try:
        if data_list:
            result = collection.insert_many(data_list)
            logging.info(f'Success, inserted {len(result.inserted_ids)} in the DB')
            return True
        else:
            logging.warning("Data list is empty, wasn't inserted data")
            return False
    except Exception as e:
        logging.error(f'Error trying insert data: {e}')
        return False
        
if __name__=="__main__":
    uri = f"mongodb+srv://{USERNAME}:{PASSWORD}@cluster0.vvjwfaj.mongodb.net/?appName=Cluster0"
    
    collection_houses = db_connection(uri, 'inmobiliaria', 'casas')
    
    if collection_houses is not None:
        print('Conexión exitosa')
    