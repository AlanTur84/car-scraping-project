
import time
import shutil

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service


WEBSITES = {

    "Dakar-Auto": {

        "url_template":
            "https://dakar-auto.com/senegal/voitures-4?page={page}",

        "container": "div.listings-cards__list-item",

        "selectors": {

            "title":
                ".listing-card__header__title a",

            "condition":
                "small.badge.badge-pill.badge-primary.ml-2",

            "price":
                "h3.listing-card__header__price.font-weight-bold.text-uppercase.mb-0",

            "mileage":
                "li:nth-of-type(2)",

            "transmission":
                "li:nth-of-type(3)",

            "fuel_type":
                "li:nth-of-type(4)",

            "seller":
                ".time-author a",

            "image":
                "img",

            "vehicle_category":
                "h4.listing-card__header__category.font-weight-lighter.mb-1"
        }
    },


    "Gaaraas": {

        "url_template":
            "https://www.gaaraas.com/fr/users/dakar-auto?page={page}",

        "container": "div.ad-specification",

        "selectors": {

            "title":
                ".specification-section h4",

            "price":
                "span.price",

            "mileage":
                ".title div",

            "gearbox_type":
                ".transmission span",

            "region":
                "div.location"
        }
    }
}


# Create Chrome browser
def create_driver():

    options = Options()

    browser_path = (
        shutil.which("chromium")
        or shutil.which("chromium-browser")
        or shutil.which("google-chrome")
        or "/usr/bin/chromium"
    )

    options.binary_location = browser_path

    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-background-networking")

    driver_path = (
        shutil.which("chromedriver")
        or "/usr/bin/chromedriver"
    )

    if not shutil.which("chromedriver"):

        raise RuntimeError(
            "ChromeDriver was not found. "
            "Check packages.txt."
        )

    service = Service(driver_path)

    driver = webdriver.Chrome(
        service=service,
        options=options
    )

    return driver


# Extract text from an element
def get_text(element, selector):

    try:

        return element.find_element(
            By.CSS_SELECTOR,
            selector
        ).text.strip()

    except Exception:

        return None


# Extract an attribute from an element
def get_attribute(element, selector, attribute):

    try:

        return element.find_element(
            By.CSS_SELECTOR,
            selector
        ).get_attribute(attribute)

    except Exception:

        return None


# Split vehicle title into brand, model and year
def split_vehicle_title(title):

    if not title:
        return None, None, None

    parts = title.strip().split()

    if not parts:
        return None, None, None

    brand = parts[0]
    year = None

    if parts[-1].isdigit() and len(parts[-1]) == 4:

        year = int(parts[-1])
        model = " ".join(parts[1:-1]) or None

    else:

        model = " ".join(parts[1:]) or None

    return brand, model, year


# Main scraping function
def scrape_website(source, limit, max_pages):

    if source not in WEBSITES:

        raise ValueError(
            f"Unknown website: {source}"
        )

    config = WEBSITES[source]

    driver = create_driver()

    records = []

    try:

        for page in range(1, max_pages + 1):

            if len(records) >= limit:
                break

            url = config["url_template"].format(
                page=page
            )

            driver.get(url)

            time.sleep(2)

            containers = driver.find_elements(
                By.CSS_SELECTOR,
                config["container"]
            )

            if not containers:
                break

            for container in containers:

                if len(records) >= limit:
                    break

                selectors = config["selectors"]

                title = get_text(
                    container,
                    selectors["title"]
                )

                brand, model, year = split_vehicle_title(title)

                if source == "Dakar-Auto":

                    record = {

                        "brand": brand,
                        "model": model,
                        "year": year,

                        "condition": get_text(
                            container,
                            selectors["condition"]
                        ),

                        "price": get_text(
                            container,
                            selectors["price"]
                        ),

                        "mileage": get_text(
                            container,
                            selectors["mileage"]
                        ),

                        "transmission": get_text(
                            container,
                            selectors["transmission"]
                        ),

                        "fuel_type": get_text(
                            container,
                            selectors["fuel_type"]
                        ),

                        "seller": get_text(
                            container,
                            selectors["seller"]
                        ),

                        "image_url": get_attribute(
                            container,
                            selectors["image"],
                            "src"
                        ),

                        "vehicle_category": get_text(
                            container,
                            selectors["vehicle_category"]
                        )
                    }

                else:

                    record = {

                        "brand": brand,
                        "model": model,
                        "year": year,

                        "price": get_text(
                            container,
                            selectors["price"]
                        ),

                        "mileage": get_text(
                            container,
                            selectors["mileage"]
                        ),

                        "gearbox_type": get_text(
                            container,
                            selectors["gearbox_type"]
                        ),

                        "region": get_text(
                            container,
                            selectors["region"]
                        )
                    }

                if any(
                    value not in (None, "")
                    for value in record.values()
                ):

                    records.append(record)

        return records

    finally:

        driver.quit()
