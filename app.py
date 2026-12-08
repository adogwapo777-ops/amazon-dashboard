import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Amazon India Product Dashboard", page_icon="🛒", layout="wide")

PALETTE = {"Electronics": "#1f77b4", "Home&Kitchen": "#ff7f0e",
           "Computers&Accessories": "#2ca02c", "Other": "#7f7f7f"}

# ---------- Load data ----------
@st.cache_data
def load_data():
    df = pd.read_csv("amazon_clean.csv")
    top3 = df["main_category"].value_counts().nlargest(3).index
    df["category_group"] = np.where(df["main_category"].isin(top3), df["main_category"], "Other")
    return df

df = load_data()

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
cats = st.sidebar.multiselect("Product category", sorted(df["category_group"].unique()),
                              default=sorted(df["category_group"].unique()))
pmin, pmax = int(df["discounted_price"].min()), int(df["discounted_price"].max())
price = st.sidebar.slider("Discounted price (₹)", pmin, pmax, (pmin, pmax), step=50)
min_rating = st.sidebar.slider("Minimum rating (stars)", 2.0, 5.0, 2.0, step=0.1)
disc = st.sidebar.slider("Discount (%)", 0, 100, (0, 100))
method = st.sidebar.radio("Correlation method", ["pearson", "spearman"],
                          help="Spearman is robust to the heavy skew in price and rating count.")

f = df[(df["category_group"].isin(cats))
       & df["discounted_price"].between(*price)
       & (df["rating"] >= min_rating)
       & df["discount_percentage"].between(*disc)]

# ---------- Header ----------
st.title("🛒 Amazon India Product Pricing, Discounts & Ratings")
st.caption("Source: Kaggle – Amazon Sales Dataset (karkavelrajaj). Cleaned: 1,348 unique products.")

with st.expander("Guiding questions this dashboard answers"):
    st.markdown(
        "1. Which categories offer the deepest discounts and the best-rated products?\n"
        "2. Do bigger discounts go with better or worse ratings?\n"
        "3. Which numeric metrics have the strongest positive or negative correlations?\n"
        "4. How are prices and customer attention distributed, and where are the premium products?")

if f.empty:
    st.warning("No products match the current filters. Please widen your selection.")
    st.stop()

# ---------- KPI cards ----------
k1, k2, k3, k4 = st.columns(4)
k1.metric("Products shown", f"{len(f):,}", f"{len(f)/len(df):.0%} of {len(df):,}", delta_color="off")
k2.metric("Average discount", f"{f['discount_percentage'].mean():.1f}%")
k3.metric("Average rating", f"{f['rating'].mean():.2f} ★")
k4.metric("Total customer ratings", f"{f['rating_count'].sum():,.0f}")

st.divider()

def style(fig, h=380):
    fig.update_layout(template="plotly_white", height=h, margin=dict(l=10, r=10, t=60, b=10),
                      title_font_size=16, legend_title_text="Category")
    return fig

# ---------- Row 1: Q1 ----------
c1, c2 = st.columns(2)
with c1:
    g = (f.groupby("category_group")["discount_percentage"].mean()
         .sort_values().reset_index())
    fig = px.bar(g, x="discount_percentage", y="category_group", orientation="h",
                 color="category_group", color_discrete_map=PALETTE, text_auto=".1f",
                 labels={"discount_percentage": "Average discount (%)", "category_group": "Category"},
                 title="Average Discount by Product Category (%)")
    fig.update_xaxes(range=[0, 100]).update_layout(showlegend=False)
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Q1 · Categorical comparison → sorted horizontal bar, axis starts at zero.")

with c2:
    order = f.groupby("category_group")["rating"].median().sort_values(ascending=False).index
    fig = px.box(f, x="category_group", y="rating", color="category_group",
                 color_discrete_map=PALETTE, category_orders={"category_group": list(order)},
                 hover_data=["product_name"],
                 labels={"rating": "Customer rating (1–5 stars)", "category_group": "Category"},
                 title="Rating Spread and Median by Category (stars)")
    fig.update_layout(showlegend=False)
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Q1 · Numeric distribution across groups → box plot compares medians and outliers.")

# ---------- Row 2: Q2, Q3 ----------
c3, c4 = st.columns(2)
with c3:
    fig = px.scatter(f, x="discount_percentage", y="rating", color="category_group",
                     color_discrete_map=PALETTE, opacity=0.55,
                     hover_data={"product_name": True, "discounted_price": ":,.0f"},
                     labels={"discount_percentage": "Discount (%)", "rating": "Rating (stars)"},
                     title="Discount (%) vs. Customer Rating (stars)")
    if len(f) > 2:
        m, b = np.polyfit(f["discount_percentage"], f["rating"], 1)
        xs = np.array([f["discount_percentage"].min(), f["discount_percentage"].max()])
        fig.add_trace(go.Scatter(x=xs, y=m * xs + b, mode="lines", name="Linear trend",
                                 line=dict(color="black", dash="dash")))
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Q2 · Two numeric variables → scatter plot with trendline.")

with c4:
    num = ["discounted_price", "actual_price", "discount_amount",
           "discount_percentage", "rating", "rating_count"]
    names = {"discounted_price": "Discounted price", "actual_price": "Actual price",
             "discount_amount": "Discount amount", "discount_percentage": "Discount %",
             "rating": "Rating", "rating_count": "Rating count"}
    corr = f[num].corr(method=method).rename(index=names, columns=names)
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1, aspect="auto",
                    title=f"Correlation Heatmap of Numeric Metrics ({method.title()} r)")
    fig.update_coloraxes(colorbar_title="r (−1 to +1)")
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Q3 · Multi-variable correlation → numeric fields only, diverging scale centered at 0.")

# ---------- Row 3: Q4 ----------
c5, c6 = st.columns(2)
with c5:
    lp = f.assign(log_price=np.log10(f["discounted_price"]))
    fig = px.histogram(lp, x="log_price", nbins=30, color_discrete_sequence=["#1f77b4"],
                       labels={"log_price": "Discounted price (₹, log scale)"},
                       title="Distribution of Discounted Prices (₹, log scale)")
    fig.update_xaxes(tickvals=[2, 3, 4, 5], ticktext=["₹100", "₹1,000", "₹10,000", "₹100,000"])
    fig.update_yaxes(title_text="Number of products")
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Q4 · Numeric distribution → histogram; log scale because prices are heavily right-skewed.")

with c6:
    t = (f.groupby(["category_group", "sub_category"]).size().reset_index(name="products"))
    t = t.sort_values("products", ascending=False).head(25)
    fig = px.treemap(t, path=["category_group", "sub_category"], values="products",
                     color="category_group", color_discrete_map=PALETTE,
                     title="Product Mix: Top 25 Sub-categories (count of products)")
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Q4 · Part-to-whole with many segments → treemap (a pie would exceed 5 categories).")

st.divider()
with st.expander("View filtered data"):
    st.dataframe(f.drop(columns=["category_group"]), width="stretch")
