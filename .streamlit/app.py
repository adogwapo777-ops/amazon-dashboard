import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Amazon India Product Dashboard", page_icon="🛒", layout="wide")

# ---------- Professional, colour-blind-friendly palette ----------
NAVY, TEAL, AMBER, SLATE = "#1F4E79", "#2A9D8F", "#E9A23B", "#8D99AE"
INK, MUTED, CARD_BORDER = "#1B2430", "#5B6676", "#E1E6EE"
PALETTE = {"Electronics": NAVY, "Home&Kitchen": TEAL,
           "Computers&Accessories": AMBER, "Other": SLATE}

st.markdown(f"""
<style>
  .block-container {{ padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1400px; }}
  header[data-testid="stHeader"] {{ background: transparent; }}
  .hero {{ background: linear-gradient(120deg, {NAVY} 0%, #2C6A9E 100%);
           padding: 22px 28px; border-radius: 12px; color: #fff; margin-bottom: 18px; }}
  .hero h1 {{ color: #fff; font-size: 1.7rem; margin: 0 0 4px 0; padding: 0; }}
  .hero p  {{ color: #D6E4F0; margin: 0; font-size: 0.92rem; }}
  div[data-testid="stMetric"] {{ background: #fff; border: 1px solid {CARD_BORDER};
           border-left: 5px solid {NAVY}; border-radius: 10px; padding: 14px 18px;
           box-shadow: 0 1px 3px rgba(16,24,40,.06); }}
  div[data-testid="stMetricLabel"] p {{ color: {MUTED}; font-size: 0.85rem; font-weight: 600;
           text-transform: uppercase; letter-spacing: .03em; }}
  div[data-testid="stMetricValue"] {{ color: {INK}; font-weight: 700; }}
  div[data-testid="stVerticalBlockBorderWrapper"] {{ background: #fff; border-radius: 10px;
           border-color: {CARD_BORDER}; box-shadow: 0 1px 3px rgba(16,24,40,.05); }}
  section[data-testid="stSidebar"] {{ background: #fff; border-right: 1px solid {CARD_BORDER}; }}
  .chart-note {{ color: {MUTED}; font-size: 0.8rem; margin-top: -6px; }}
</style>
""", unsafe_allow_html=True)

# ---------- Load data ----------
@st.cache_data
def load_data():
    df = pd.read_csv("amazon_clean.csv")
    top3 = df["main_category"].value_counts().nlargest(3).index
    df["category_group"] = np.where(df["main_category"].isin(top3), df["main_category"], "Other")
    return df

df = load_data()

# ---------- Sidebar filters ----------
st.sidebar.markdown("### Filters")
cats = st.sidebar.multiselect("Product category", sorted(df["category_group"].unique()),
                              default=sorted(df["category_group"].unique()))
pmin, pmax = int(df["discounted_price"].min()), int(df["discounted_price"].max())
price = st.sidebar.slider("Discounted price (₹)", pmin, pmax, (pmin, pmax), step=50)
min_rating = st.sidebar.slider("Minimum rating (stars)", 2.0, 5.0, 2.0, step=0.1)
disc = st.sidebar.slider("Discount (%)", 0, 100, (0, 100))
st.sidebar.markdown("### Correlation settings")
method = st.sidebar.radio("Method", ["pearson", "spearman"],
                          help="Spearman is robust to the heavy skew in price and rating count.")

f = df[(df["category_group"].isin(cats))
       & df["discounted_price"].between(*price)
       & (df["rating"] >= min_rating)
       & df["discount_percentage"].between(*disc)]

# ---------- Header ----------
st.markdown("""
<div class="hero">
  <h1>Amazon India: Pricing, Discounts &amp; Ratings</h1>
  <p>Source: Kaggle – Amazon Sales Dataset · 1,348 unique products after cleaning</p>
</div>
""", unsafe_allow_html=True)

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
k1.metric("Products shown", f"{len(f):,}", help=f"{len(f)/len(df):.0%} of all {len(df):,} cleaned products")
k2.metric("Average discount", f"{f['discount_percentage'].mean():.1f}%")
k3.metric("Average rating", f"{f['rating'].mean():.2f} ★")
k4.metric("Total customer ratings", f"{f['rating_count'].sum():,.0f}")

st.write("")

def style(fig, h=380):
    fig.update_layout(
        template="plotly_white", height=h, margin=dict(l=10, r=10, t=55, b=10),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK, size=12),
        title=dict(font=dict(size=15, color=INK), x=0.0, xanchor="left"),
        legend_title_text="Category", paper_bgcolor="#fff", plot_bgcolor="#fff",
        hoverlabel=dict(bgcolor="#fff", font_size=12))
    fig.update_xaxes(gridcolor="#EEF1F6", linecolor="#C9D1DC")
    fig.update_yaxes(gridcolor="#EEF1F6", linecolor="#C9D1DC")
    return fig

def card(fig, note):
    with st.container(border=True):
        st.plotly_chart(fig, width="stretch")
        st.markdown(f'<div class="chart-note">{note}</div>', unsafe_allow_html=True)

# ---------- Row 1: Q1 ----------
c1, c2 = st.columns(2)
with c1:
    g = (f.groupby("category_group")["discount_percentage"].mean().sort_values().reset_index())
    fig = px.bar(g, x="discount_percentage", y="category_group", orientation="h",
                 color="category_group", color_discrete_map=PALETTE, text_auto=".1f",
                 labels={"discount_percentage": "Average discount (%)", "category_group": "Category"},
                 title="Average Discount by Product Category (%)")
    fig.update_xaxes(range=[0, 100]).update_layout(showlegend=False)
    fig.update_traces(textposition="outside", cliponaxis=False)
    card(style(fig), "Q1 · Categorical comparison → sorted horizontal bar, axis starts at zero.")

with c2:
    order = f.groupby("category_group")["rating"].median().sort_values(ascending=False).index
    fig = px.box(f, x="category_group", y="rating", color="category_group",
                 color_discrete_map=PALETTE, category_orders={"category_group": list(order)},
                 hover_data=["product_name"],
                 labels={"rating": "Customer rating (1–5 stars)", "category_group": "Category"},
                 title="Rating Spread and Median by Category (stars)")
    fig.update_layout(showlegend=False)
    card(style(fig), "Q1 · Numeric distribution across groups → box plot compares medians and outliers.")

# ---------- Row 2: Q2, Q3 ----------
c3, c4 = st.columns(2)
with c3:
    fig = px.scatter(f, x="discount_percentage", y="rating", color="category_group",
                     color_discrete_map=PALETTE, opacity=0.6,
                     hover_data={"product_name": True, "discounted_price": ":,.0f"},
                     labels={"discount_percentage": "Discount (%)", "rating": "Rating (stars)"},
                     title="Discount (%) vs. Customer Rating (stars)")
    if len(f) > 2:
        m, b = np.polyfit(f["discount_percentage"], f["rating"], 1)
        xs = np.array([f["discount_percentage"].min(), f["discount_percentage"].max()])
        fig.add_trace(go.Scatter(x=xs, y=m * xs + b, mode="lines", name="Linear trend",
                                 line=dict(color=INK, dash="dash", width=2)))
    card(style(fig), "Q2 · Two numeric variables → scatter plot with trendline.")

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
    card(style(fig), "Q3 · Multi-variable correlation → numeric fields only, diverging scale centered at 0.")

# ---------- Row 3: Q4 ----------
c5, c6 = st.columns(2)
with c5:
    lp = f.assign(log_price=np.log10(f["discounted_price"]))
    fig = px.histogram(lp, x="log_price", nbins=30, color_discrete_sequence=[NAVY],
                       labels={"log_price": "Discounted price (₹, log scale)"},
                       title="Distribution of Discounted Prices (₹, log scale)")
    fig.update_xaxes(tickvals=[2, 3, 4, 5], ticktext=["₹100", "₹1,000", "₹10,000", "₹100,000"])
    fig.update_yaxes(title_text="Number of products")
    fig.update_traces(marker_line_color="#fff", marker_line_width=1)
    card(style(fig), "Q4 · Numeric distribution → histogram; log scale because prices are heavily right-skewed.")

with c6:
    t = f.groupby(["category_group", "sub_category"]).size().reset_index(name="products")
    t = t.sort_values("products", ascending=False).head(25)
    fig = px.treemap(t, path=["category_group", "sub_category"], values="products",
                     color="category_group", color_discrete_map=PALETTE,
                     title="Product Mix: Top 25 Sub-categories (count of products)")
    fig.update_traces(marker_line_color="#fff", marker_line_width=2)
    card(style(fig), "Q4 · Part-to-whole with many segments → treemap (a pie would exceed 5 categories).")

st.write("")
with st.expander("View filtered data"):
    st.dataframe(f.drop(columns=["category_group"]), width="stretch")
