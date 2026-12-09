
from selenium import webdriver
from selenium.webdriver.common.by import By
import time


WEBSITES = {
    "Dakar-Auto": {
        "url_template": "https://dakar-auto.com/senegal/voitures-4?page={page}",
        "container": "div.listings-cards__list-item",
        "selectors": {
            "title": ".listing-card__header__title a",
            "condition": "small.badge.badge-pill.badge-primary.ml-2",
            "price": "h3.listing-card__header__price.font-weight-bold.text-uppercase.mb-0",
            "mileage": "li:nth-of-type(2)",
            "transmission": "li:nth-of-type(3)",
            "fuel_type": "li:nth-of-type(4)",
            "seller": ".time-author a",
            "image_url": "img",
            "vehicle_category": "h4.listing-card__header__category.font-weight-lighter.mb-1"
        }
    },

    "Gaaraas": {
        "url_template": "https://www.gaaraas.com/fr/users/dakar-auto?page={page}",
        "container": "div.ad-specification",
        "selectors": {
            "brand": ".specification-section h4",
            "model": ".specification-section h4",
            "year": ".specification-section h4",
            "price": "span.price",
            "mileage": ".title div",
            "gearbox_type": ".transmission span",
            "region": "div.location"
        }
    }
}


def create_driver():

    options = webdriver.ChromeOptions()

    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)

    return driver


def scrape_website(source, limit, max_pages):

    results = []

    website = WEBSITES[source]

    driver = create_driver()

    try:

        for index_page in range(1, max_pages + 1):

            url = website["url_template"].format(page=index_page)

            driver.get(url)

            time.sleep(2)

            containers = driver.find_elements(
                By.CSS_SELECTOR,
                website["container"]
            )

            if len(containers) == 0:
                break

            for container in containers:

                try:

                    row = {}

                    if source == "Dakar-Auto":

                        title = container.find_element(
                            By.CSS_SELECTOR,
                            website["selectors"]["title"]
                        ).text.strip()

                        # Separate brand, model and year
                        parts = title.split()

                        brand = parts[0] if len(parts) > 0 else None

                        if len(parts) > 1 and parts[-1].isdigit():
                            year = parts[-1]
                            model = " ".join(parts[1:-1])
                        else:
                            year = None
                            model = " ".join(parts[1:])

                        row["brand"] = brand
                        row["model"] = model
                        row["year"] = year

                        try:
                            row["condition"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["condition"]
                            ).text.strip()
                        except:
                            row["condition"] = None

                        try:
                            row["price"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["price"]
                            ).text.strip()
                        except:
                            row["price"] = None

                        try:
                            row["mileage"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["mileage"]
                            ).text.strip()
                        except:
                            row["mileage"] = None

                        try:
                            row["transmission"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["transmission"]
                            ).text.strip()
                        except:
                            row["transmission"] = None

                        try:
                            row["fuel_type"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["fuel_type"]
                            ).text.strip()
                        except:
                            row["fuel_type"] = None

                        try:
                            row["seller"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["seller"]
                            ).text.strip()
                        except:
                            row["seller"] = None

                        try:
                            row["image_url"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["image_url"]
                            ).get_attribute("src")
                        except:
                            row["image_url"] = None

                        try:
                            row["vehicle_category"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["vehicle_category"]
                            ).text.strip()
                        except:
                            row["vehicle_category"] = None

                    else:

                        try:
                            row["brand"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["brand"]
                            ).text.strip()
                        except:
                            row["brand"] = None

                        try:
                            row["model"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["model"]
                            ).text.strip()
                        except:
                            row["model"] = None

                        try:
                            row["year"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["year"]
                            ).text.strip()
                        except:
                            row["year"] = None

                        try:
                            row["price"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["price"]
                            ).text.strip()
                        except:
                            row["price"] = None

                        try:
                            row["mileage"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["mileage"]
                            ).text.strip()
                        except:
                            row["mileage"] = None

                        try:
                            row["gearbox_type"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["gearbox_type"]
                            ).text.strip()
                        except:
                            row["gearbox_type"] = None

                        try:
                            row["region"] = container.find_element(
                                By.CSS_SELECTOR,
                                website["selectors"]["region"]
                            ).text.strip()
                        except:
                            row["region"] = None

                    results.append(row)

                    if len(results) >= limit:
                        break

                except Exception as e:
                    print("Error extracting vehicle:", e)
                    continue

            if len(results) >= limit:
                break

    finally:
        driver.quit()

    return results
