# Car Data Collection and Analysis Project

## Project Overview

This project focuses on collecting, cleaning, storing, and analyzing car listing data from two Senegalese automotive websites: Dakar Auto and Gaaraas.

It combines two data collection approaches:
- **Coding approach:** Automated web scraping using Selenium.
- **No-Code approach:** Data extraction using the Web Scraper browser extension.

## Data Sources

- Dakar Auto
- Gaaraas

## Technologies Used

- Python
- Selenium
- Streamlit
- SQLite
- Pandas
- Web Scraper Extension

## Project Structure

```text
car-scraping-project/
├── app.py
├── database.py
├── cleaning.py
├── requirements.txt
├── scrapers/
│   ├── __init__.py
│   └── selenium_scraper.py
└── data/
    ├── dakar_auto.csv
    └── gaaraas.csv
```

## Application Features

- Live Selenium-based scraping.
- No-Code data access and download.
- Data cleaning and storage using SQLite.
- Interactive dashboard for data exploration and analysis.
- Application evaluation forms.

## How to Run Locally

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the Streamlit application:

```bash
streamlit run app.py
```

## Author

Developed as part of the Data Collection course at AIMS Senegal.
