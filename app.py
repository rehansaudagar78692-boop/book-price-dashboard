"""Streamlit dashboard for the scraped book data.

Run with:  streamlit run app.py
"""

import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

DB_NAME = "books.db"

st.set_page_config(page_title="Book Price Dashboard", page_icon="📚", layout="wide")
st.title("📚 Book Price Dashboard")


@st.cache_data
def load_data() -> pd.DataFrame:
    with sqlite3.connect(DB_NAME) as conn:
        return pd.read_sql("SELECT * FROM price_history", conn, parse_dates=["scraped_at"])


try:
    history = load_data()
except Exception:
    st.error("No data found. Run `python scraper.py` first to create books.db.")
    st.stop()

# Latest snapshot per book
latest = history.sort_values("scraped_at").groupby("url", as_index=False).last()

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
min_p, max_p = float(latest.price.min()), float(latest.price.max())
price_range = st.sidebar.slider("Price range (£)", min_p, max_p, (min_p, max_p))
ratings = st.sidebar.multiselect("Rating", [1, 2, 3, 4, 5], default=[1, 2, 3, 4, 5])
only_in_stock = st.sidebar.checkbox("Only in stock", value=False)
search = st.sidebar.text_input("Search title")

filtered = latest[
    latest.price.between(*price_range) & latest.rating.isin(ratings)
]
if only_in_stock:
    filtered = filtered[filtered.in_stock == 1]
if search:
    filtered = filtered[filtered.title.str.contains(search, case=False, na=False)]

# ---------- KPI cards ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Books", len(filtered))
c2.metric("Average price", f"£{filtered.price.mean():.2f}" if len(filtered) else "-")
c3.metric("Average rating", f"{filtered.rating.mean():.2f}" if len(filtered) else "-")
c4.metric("Scrape runs", history.scraped_at.nunique())

# ---------- Charts ----------
left, right = st.columns(2)
with left:
    fig = px.histogram(filtered, x="price", nbins=20, title="Price distribution")
    st.plotly_chart(fig, use_container_width=True)
with right:
    avg_by_rating = filtered.groupby("rating", as_index=False).price.mean()
    fig = px.bar(avg_by_rating, x="rating", y="price", title="Average price by rating")
    st.plotly_chart(fig, use_container_width=True)

# ---------- Price trend for one book ----------
st.subheader("Price trend")
if len(filtered):
    choice = st.selectbox("Pick a book", filtered.title.sort_values().tolist())
    book_history = history[history.title == choice].sort_values("scraped_at")
    if len(book_history) > 1:
        fig = px.line(book_history, x="scraped_at", y="price", markers=True, title=choice)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Only one scrape so far. Run scraper.py again later to see price changes.")

# ---------- Data table + download ----------
st.subheader("Data")
st.dataframe(
    filtered[["title", "price", "rating", "in_stock", "scraped_at", "url"]],
    use_container_width=True,
)
st.download_button(
    "Download CSV", filtered.to_csv(index=False).encode("utf-8"), "books.csv", "text/csv"
)
