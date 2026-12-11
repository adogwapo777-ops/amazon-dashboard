# 🛒 Amazon India Insights: Pricing, Discounts & Ratings Dashboard

An interactive Streamlit dashboard that explores how Amazon India products are priced, discounted, and rated.

**🔗 Live dashboard:** https://amazon-dashboard-123.streamlit.app/
**📦 Dataset:** [Amazon Sales Dataset on Kaggle](https://www.kaggle.com/datasets/karkavelrajaj/amazon-sales-dataset)

---

## 📌 Project Overview

This is a final project for a Data Analytics & Visualization course. It takes a real-world e-commerce dataset, cleans it, and presents it as a live dashboard with KPI cards, filters, and charts that answer four guiding questions.

## ❓ Guiding Questions

1. Which categories offer the deepest discounts and the best-rated products?
2. Do bigger discounts go with better or worse ratings?
3. Which numeric metrics have the strongest positive or negative correlations?
4. How are prices and customer attention distributed, and where are the premium products?

## ✨ Dashboard Features

**KPI cards:** products shown, average discount, average rating, total customer ratings.

**Interactive filters:** product category, discounted price range, minimum rating, discount range, and a Pearson / Spearman toggle for the correlation heatmap.

**Charts**

| Chart | Type | Question |
|---|---|---|
| Share of products by category | Donut | Q1 / Q4 |
| Average discount by category | Sorted horizontal bar | Q1 |
| Rating spread by category | Box plot | Q1 |
| Discount % vs. rating | Scatter with trendline | Q2 |
| Correlation heatmap | Heatmap (diverging scale, −1 to +1) | Q3 |
| Distribution of discounted prices | Histogram (log scale) | Q4 |
| Product mix by sub-category | Treemap | Q4 |

The filtered data can also be viewed in a scrollable table and downloaded as a CSV file.

## 🧹 Data Cleaning

The raw file has 1,465 rows and 16 columns. After cleaning, the dashboard uses **1,348 unique products** and 10 columns with no missing values.

| Problem found | Decision |
|---|---|
| Prices stored as text with "₹" and commas | Removed the symbols and converted to numbers |
| Discount stored as text with "%" | Removed "%" and converted to a number |
| `rating_count` stored as text with commas | Removed commas and converted to a number |
| One invalid rating ("\|") and two missing rating counts | Dropped these 3 rows (under 0.3%) |
| 114 repeated product IDs | Kept one row per product |
| Category stored as one long path | Split into main category and sub-category |
| No column for the amount saved | Added `discount_amount` = actual price − discounted price |

Extreme prices (up to ₹77,990) are real products such as televisions, so they were **kept**. The dashboard uses a log scale for price and offers a Spearman correlation option to handle the skew.

The full process is in [`clean_data.py`](clean_data.py).

## 🔍 Key Findings

- Computers & Accessories have the deepest average discount (53.1%), followed by Electronics (49.9%) and Home & Kitchen (40.2%).
- Discount and rating have a weak negative relationship (r = −0.16). Heavy discounting does not go with better ratings.
- Discounted price and actual price are almost perfectly related (r = 0.96) because one is calculated from the other.
- Prices are heavily skewed: the median is ₹899 but the mean is ₹3,310.
- About 95% of products are rated between 3.5 and 4.5 stars.

## 🗂️ Repository Structure

```
amazon-dashboard/
├── app.py                 # Streamlit dashboard
├── amazon_clean.csv       # Cleaned dataset used by the app
├── clean_data.py          # Data cleaning script (raw CSV → clean CSV)
├── requirements.txt       # Python packages
├── .streamlit/
│   └── config.toml        # Theme settings
└── README.md
```

## ▶️ Run It Locally

1. Install Python 3.9 or newer.
2. Download or clone this repository.
3. Open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The dashboard opens in your browser.

To rebuild the clean data yourself, download `amazon.csv` from the Kaggle link above, place it in the project folder, and run `python clean_data.py`.

## 🛠️ Built With

- [Python](https://www.python.org/)
- [Streamlit](https://streamlit.io/) for the dashboard
- [Plotly](https://plotly.com/python/) for the charts
- [pandas](https://pandas.pydata.org/) and [NumPy](https://numpy.org/) for data handling

## 👥 Authors

- Aldren Quezon
- Mark Angelo Soco
- Xyron Obnimaga Magdolot
- Mark Lejanio

## 📄 License and Data Credit

The data belongs to its original author on Kaggle (karkavelrajaj). This project is for educational use.
