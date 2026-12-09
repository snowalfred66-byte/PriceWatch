import requests
import logging
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib.parse import urljoin

URL = "https://books.toscrape.com/"

logging.basicConfig(
    level=logging.INFO,
    filename="scraper.log",
    format= "%(asctime)s | %(levelname)s | %(message)s")

session = requests.session()
retry_settings = Retry(
    total=3,
    connect=3,
    backoff_factor=2,
    status=3,
    status_forcelist=[429,502,503],
    allowed_methods=['GET']
)
adapter = HTTPAdapter(max_retries=retry_settings)
session.mount("https://", adapter)
session.mount("http://", adapter)

def fetch_page(current_url):
    TIMEOUT = 10
    HEADERS = {"user-agent" : "Mozilla/5.0"}
    try:
        response = session.get(current_url,headers=HEADERS,timeout=TIMEOUT)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        return soup

    except requests.ConnectionError:
        logging.error("Error please check you internet connection!")

    except requests.ConnectTimeout:
        logging.error("Timeout error connection took too long!")

    except requests.RequestException as error:
        logging.error(f"Error : {error}")

def parse_product(soup,seen_products : set,current_url, products: list):

    item_card = soup.select("article.product_pod")
    for item in item_card:
        name_tag = item.select_one("h3 > a")
        price_tag = item.select_one("p.price_color")
        availability_tag = item.select_one("p.availability")
        link_tag = item.select_one("div.image_container a")
        image_tag = item.select_one("div.image_container img")

        name = name_tag.get_text(strip=True) if name_tag else "Name is missing!"
        price = price_tag.get_text(strip=True) if price_tag else "Price tag is missing!"
        availability = availability_tag.get_text(strip=True) if availability_tag else "Availability is unknown!"
        image = image_tag.get("src") if image_tag else None
        link = link_tag.get("href") if link_tag else None
        link = urljoin(current_url, link) if link else None
        image = urljoin(current_url,image) if image else None

        if not link:
            logging.warning("Product has no valid link: %s", name)
            continue

        if link in seen_products:
            logging.warning("Duplicate product found: %s", name)
            continue

        product = {
            "name" : name,
            "price" : price,
            "availability" : availability,
            "image" : image,
            "link" : link}

        seen_products.add(link)
        products.append(product)
        
    return products

def get_product_details(soup,url,seen_products,products):
    if soup is None:
        return []
    
    return parse_product(soup,seen_products,url,products)
    
def get_all_products(url):
    products = []
    seen_products = set()
    current_url = url
    while True:
        soup = fetch_page(current_url)

        if soup is None:
            logging.error("Could not retrieve page: %s", current_url)
            break

        products = get_product_details(soup,current_url, seen_products,products)

        print(f"current page: {current_url}")
        next_page = soup.select_one("li.next a")
        if next_page:
            current_url = urljoin(current_url, next_page.get("href"))
        else:
            logging.info(f"The scraper is done, {len(products)} items were scraped!")
            return products

def clean_price(price):
    price = "".join(char for char in price if char.isdigit() or char == ".")
    return float(price) if price else None
