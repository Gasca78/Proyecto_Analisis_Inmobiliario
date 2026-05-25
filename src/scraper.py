import re, requests
from bs4 import BeautifulSoup
import time
import logging

# # Basic logger settings
# logging.basicConfig(
#     filename='scraping.txt',
#     level=logging.INFO,
#     format='%(asctime)s - %(levelname)s - %(message)s'
# )

# Initial configuration (The mask)
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36 OPR/130.0.0.0',
    'Accept-Language': 'es-Es, es;q=0.9,en;q=0.8'
}

def get_soup(url: str) -> BeautifulSoup:
    """
    Do HTTP request to the url 
    Return a BautifulSoup object
    """
    try:
        # GET function
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        return BeautifulSoup(response.text, 'html.parser')
    except Exception as e:
        logging.error(f'Error al obtener la página {url}: {e}')
        return None
    
def get_property_links(soup: BeautifulSoup) -> list:
    """
    Get the HTML page and return an URLs list
    whit their properties
    """
    links = []
    products = soup.select('a.pcom-property-card-body-main-info-street')
    for product in products:
        link = product.get('href')
        if link:
            links.append(link)
    return links

def extract_data(pattern, text):
    """
    Extract the string in the pattern
    """
    result = re.search(pattern, text, re.IGNORECASE)
    if result:
        return result.group(1)
    return None
        
def extract_details(soup: BeautifulSoup, url: str) -> dict:
    '''
    Get an individual product and extract their data in a dictionary
    '''
    house_properties = {
        'url': url,
        'id': None,
        'precio': None,
        'direccion': None,
        'cp': None,
        'edad_inmueble': None,
        'area_terreno': None,
        'area_construida': None,
        'banos': None,
        'recamaras': None,
        'estacionamiento': None,
        'operacion': None
    }
    try:
        description = soup.select_one('meta[name="description"]')
        if description:
            # Description with id, venta o renta, bathrooms, rooms and price
            content = description['content']
            # Extract if it's in venta or in renta
            house_properties['operacion'] = extract_data(r'(Venta|Renta)', content)
            # Extract price
            raw_price = extract_data(r'\$([\d\.]+)', content)
            house_properties['precio'] = int(raw_price.replace('.','')) if raw_price else None
            # Extract rooms
            raw_rooms = extract_data(r'(\d+)\s*recámaras', content)
            house_properties['recamaras'] = int(raw_rooms) if raw_rooms else None
            # Extract bathrooms
            raw_bathrooms = extract_data(r'(\d+)\s*baños', content)
            house_properties['banos'] = int(raw_bathrooms) if raw_bathrooms else None
            # Extract ID
            raw_id = extract_data(r'ID (\d+)', content)
            house_properties['id'] = int(raw_id) if raw_id else None
            # Extract contruct area
            raw_area = extract_data(r'(\d+)\s*m2', content)
            house_properties['area_construida'] = int(raw_area) if raw_area else None
        # Extract CP
        cp = soup.select_one('span[itemprop="postalCode"]').text
        house_properties['cp'] = int(cp) if cp else None 
        # Extract Address
        address = soup.select_one('em[itemprop="streetAddress"]').text
        add_sub = soup.select_one('h1[class="sc-4f0a237b-3 hIMzae"]').text
        suburb = extract_data(r'(Colonia[^,]+)', add_sub)
        house_properties['direccion'] = address+' '+suburb
        # Extract age property, land_area, parking
        characteristics = soup.select('div[class="characteristic"]')
        for characteristic in characteristics:
            c_text = characteristic.select_one('div[class="description-text"]').text
            if 'Edad del inmueble' in c_text:
                raw_age = characteristic.select_one('div[class="description-number"]').text
                age = extract_data(r'(\d+)', raw_age)
                age = 0 if age == 'Nuevo' else age
                house_properties['edad_inmueble'] = int(age) if age else None
            elif 'ÁREA CONSTRUIDA' in c_text:
                raw_land = characteristic.select_one('div[class="description-number"]').text
                land = extract_data(r'(\d+)', raw_land)
                house_properties['area_terreno'] = int(land) if land else None
            elif 'ESTACIONAMIENTOS' in c_text:
                parking = characteristic.select_one('div[class="description-number"]').text
                house_properties['estacionamiento'] = int(parking) if parking else None
        return house_properties
            
            
    except AttributeError as e:
        # AttributeError it's from bs4, if not found the label, return None
        logging.warning(f'Faltó un dato en la propiedad {url}: {e}') 
    
    return house_properties

def run_scraping(URL: str, limit_pages: int = 10) -> list:
    """
    Do the entire extraction of data
    """
    total_data = []
    scraping_pages = 0
    
    while URL and scraping_pages < limit_pages:
        
        logging.info(f'Starting scraper page: {URL}')
        
        try:
            # Get main page
            soup = get_soup(URL)
            if not soup:
                break
            
            # Extract all the links
            houses_links = get_property_links(soup)
            logging.info(f'Houses found {len(houses_links)}')
            
            # Extract information link per link
            for link in houses_links:
                url = BASE + link if link.startswith('/') else link
                
                logging.info(f'Scraping details of: {url}')
                details_soup = get_soup(url)
                
                if details_soup:
                    house_data = extract_details(details_soup, url)
                    total_data.append(house_data)
                    print(f"Extracted: {house_data['direccion']} - ${house_data['precio']}")

                time.sleep(2)
            
            # Search the next page
            next_button = soup.select_one('a[class="sc-54ad6bc1-3 dqWrrx arrow"]')
            if next_button and next_button.get('href'):
                new_link = next_button.get('href')
                URL = BASE + next_button if new_link.startswith('/') else new_link
                scraping_pages += 1
                time.sleep(3)
            else:
                logging.info(f'There are not more pages. Pages visited: {scraping_pages}')
                URL = None
            
            logging.info(f'Page: {scraping_pages}. All the data ({len(total_data)} products) was extracted correctly')
        except Exception as e:
            logging.error(f'Error occurred trying to scraping: {e}')
    
    logging.info(f'Extracted data: Pages - {scraping_pages}, Files - {len(total_data)}')
    logging.info('End of the scraping')
    
    return total_data

if __name__ == "__main__":
    # url
    BASE = 'https://propiedades.com'
    URL = f'{BASE}/jardines-alcalde-guadalajara&guadalajara-centro-guadalajara&americana-guadalajara&colomos-providencia-guadalajara&chapalita-guadalajara/casas#remates=2'
    
    scraping_pages = 0
    limit_pages = 3
    
    total_data = []
    
    while URL and scraping_pages < limit_pages:
        
        logging.info(f'Starting scraper page: {URL}')
        
        try:
            # Get main page
            soup = get_soup(URL)
            if not soup:
                break
            
            # Extract all the links
            houses_links = get_property_links(soup)
            logging.info(f'Houses found {len(houses_links)}')
            
            # Extract information link per link
            for link in houses_links:
                url = BASE + link if link.startswith('/') else link
                
                logging.info(f'Scraping details of: {url}')
                details_soup = get_soup(url)
                
                if details_soup:
                    house_data = extract_details(details_soup, url)
                    total_data.append(house_data)
                    print(f"Extracted: {house_data['direccion']} - ${house_data['precio']}")

                time.sleep(2)
            
            # Search the next page
            next_button = soup.select_one('a[class="sc-54ad6bc1-3 dqWrrx arrow"]')
            if next_button and next_button.get('href'):
                new_link = next_button.get('href')
                URL = BASE + next_button if new_link.startswith('/') else new_link
                scraping_pages += 1
                time.sleep(3)
            else:
                logging.info(f'There are not more pages. Pages visited: {scraping_pages}')
                URL = None
            
            logging.info(f'Page: {scraping_pages}. All the data ({len(total_data)} products) was extracted correctly')
        except Exception as e:
            logging.error(f'Error occurred trying to scraping: {e}')
    
    logging.info(f'Extracted data: Pages - {scraping_pages}, Files - {len(total_data)}')
    logging.info('End of the scraping')
        