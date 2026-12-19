# Book Price Scraper and Dashboard

A Python project that scrapes book data from [books.toscrape.com](https://books.toscrape.com) (a practice site built for scraping), stores every run in SQLite, and visualizes it in an interactive Streamlit dashboard.

![Dashboard](screenshots/dashboard.png)

## Features

- Scrapes title, price, rating and stock status across multiple pages
- Stores each run with a timestamp, so price changes can be tracked over time
- Interactive dashboard: filters, KPIs, price distribution, average price by rating, per-book price trend
- CSV export of filtered data

## Tech stack

Python, Requests, BeautifulSoup, SQLite, Pandas, Plotly, Streamlit

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python scraper.py --pages 10    # scrape data into books.db
streamlit run app.py            # open the dashboard
```

Run the scraper again on another day to build price history.

## Project structure

```
scraper.py        # scraping + SQLite storage
app.py            # Streamlit dashboard
requirements.txt
```

## Future improvements

- Scheduled scraping (cron / GitHub Actions)
- Category-level scraping from detail pages
- Price-drop email alerts
