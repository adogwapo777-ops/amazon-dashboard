import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Amazon India Product Dashboard", page_icon="🛒",
                   layout="wide", initial_sidebar_state="collapsed")

# ---------- Palette (purple / pink / green, inspired by the reference dashboard) ----------
INDIGO, PINK, VIOLET, MINT = "#35207A", "#D4688A", "#9A8AD8", "#7CC6A4"
PURPLE_TXT, LAVENDER, INK, MUTED = "#4B3A9B", "#DAD3F2", "#2A2540", "#6B6685"
GREEN_BORDER, PINK_BORDER, CARD_BORDER = "#8FD3B6", "#E08AA5", "#E4E1F0"
PALETTE = {"Electronics": INDIGO, "Home&Kitchen": PINK,
           "Computers&Accessories": VIOLET, "Other": MINT}

st.markdown(f"""
<style>
  :root {{ color-scheme: light; }}
  .stApp {{ background: #F3F4F6; color: {INK}; }}
  [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none; }}
  header[data-testid="stHeader"] {{ background: transparent; }}
  .block-container {{ padding-top: 0.8rem; padding-bottom: 2rem; max-width: 1400px; }}

  .hero {{ background: {INDIGO}; padding: 18px 28px; border-radius: 12px; margin-bottom: 22px;
           display: flex; justify-content: space-between; align-items: center; }}
  .hero .brand {{ color: #FFFFFF; font-size: 1.6rem; font-weight: 800; }}
  .hero .sub {{ color: #E4DEFA; font-size: 0.88rem; margin-top: 2px; }}
  .hero .pill {{ background: #fff; color: {INK}; padding: 8px 18px; border-radius: 10px;
           font-size: 0.85rem; font-weight: 500; }}
  .sec {{ color: {INDIGO}; font-weight: 800; font-size: 1.55rem; margin: 4px 0 10px 0; }}

  /* white rounded cards (filters + charts) */
  [class*="st-key-card"], [class*="st-key-fcard"] {{ background: #fff; border-radius: 10px;
           border: 1px solid {CARD_BORDER}; box-shadow: 0 1px 3px rgba(16,24,40,.05); overflow: hidden; }}
  [class*="st-key-card"] {{ padding: 0 !important; gap: 0 !important; }}
  [class*="st-key-fcard"] {{ padding: 10px 14px; }}

  /* KPI cards: white, centred, coloured outline */
  div[data-testid="stMetric"] {{ background: #fff; border: 2px solid {GREEN_BORDER};
           border-radius: 10px; padding: 16px 12px; text-align: center;
           display: flex; flex-direction: column; align-items: center; justify-content: center; }}
  [data-testid="stColumn"]:nth-child(n+3) div[data-testid="stMetric"],
  [data-testid="column"]:nth-child(n+3) div[data-testid="stMetric"] {{ border-color: {PINK_BORDER}; }}
  div[data-testid="stMetricLabel"], div[data-testid="stMetricValue"], div[data-testid="stMetricDelta"] {{
           justify-content: center; text-align: center; width: 100%; }}
  div[data-testid="stMetricLabel"] p {{ color: {MUTED}; font-size: 0.9rem; font-weight: 500; }}
  div[data-testid="stMetricValue"] {{ color: {INK}; font-weight: 500; font-size: 2rem; }}

  .chart-note {{ color: {MUTED}; font-size: 0.78rem; padding: 0 14px 10px 14px; }}
  /* ---- readable text: always dark text on light surfaces ---- */
  .stApp p, .stApp li, .stApp label, .stApp summary, .stApp span {{ color: {INK}; }}
  [data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label p,
  [data-testid="stExpander"] summary p, [data-testid="stExpander"] p, [data-testid="stExpander"] li {{ color: {INK} !important; }}
  [data-testid="stExpander"] {{ background: #fff; border: 1px solid {CARD_BORDER}; border-radius: 10px; }}
  [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] {{ color: {INK} !important; }}
  [data-testid="stThumbValue"] {{ color: {INDIGO} !important; font-weight: 600; }}
  div[data-baseweb="select"] > div {{ background: #fff !important; border: 1px solid #CFCADF; }}
  div[data-baseweb="select"] input, div[data-baseweb="select"] div {{ color: {INK}; }}
  div[data-baseweb="select"] div {{ background-color: #FFFFFF !important; }}
  span[data-baseweb="tag"] {{ background: {INDIGO} !important; }}
  span[data-baseweb="tag"], span[data-baseweb="tag"] span, span[data-baseweb="tag"] svg {{ color: #FFFFFF !important; fill: #FFFFFF !important; }}
  [data-baseweb="popover"] li, [data-baseweb="popover"] ul {{ background: #fff !important; color: {INK} !important; }}
  div[data-testid="stMetricDelta"] {{ background: #EEF0F4 !important; border-radius: 12px; padding: 1px 10px; }}
  div[data-testid="stMetricDelta"], div[data-testid="stMetricDelta"] * {{ color: {MUTED} !important; }}
  div[data-testid="stMetricLabel"] p {{ color: {MUTED} !important; }}
  div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] * {{ color: {INK} !important; }}
  .sec {{ color: {INDIGO} !important; }}
  .hero .brand {{ color: #FFFFFF !important; }}
  .hero .sub {{ color: #E4DEFA !important; }}
  .hero .pill {{ color: {INK} !important; }}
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

# ---------- Header ----------
st.markdown(f"""
<div class="hero">
  <div><div class="brand">🛒 Amazon India Insights</div>
       <div class="sub">Pricing, discounts &amp; customer ratings</div></div>
  <div class="pill">Kaggle · Amazon Sales Dataset · {len(df):,} unique products</div>
</div>
""", unsafe_allow_html=True)

# ---------- Filters (top row) ----------
st.markdown('<div class="sec">Product general information</div>', unsafe_allow_html=True)
fc1, fc2, fc3, fc4, fc5 = st.columns([1.5, 1.3, 1.1, 1.1, 0.9])
with fc1, st.container(border=True, key="fcard1"):
    cats = st.multiselect("Product category", sorted(df["category_group"].unique()),
                          default=sorted(df["category_group"].unique()))
with fc2, st.container(border=True, key="fcard2"):
    pmin, pmax = int(df["discounted_price"].min()), int(df["discounted_price"].max())
    price = st.slider("Discounted price (₹)", pmin, pmax, (pmin, pmax), step=50)
with fc3, st.container(border=True, key="fcard3"):
    min_rating = st.slider("Minimum rating (stars)", 2.0, 5.0, 2.0, step=0.1)
with fc4, st.container(border=True, key="fcard4"):
    disc = st.slider("Discount (%)", 0, 100, (0, 100))
with fc5, st.container(border=True, key="fcard5"):
    method = st.radio("Correlation method", ["pearson", "spearman"],
                      help="Spearman is robust to the heavy skew in price and rating count.")

f = df[(df["category_group"].isin(cats))
       & df["discounted_price"].between(*price)
       & (df["rating"] >= min_rating)
       & df["discount_percentage"].between(*disc)]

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
k1.metric("Products shown", f"{len(f):,}", f"{len(f)/len(df):.0%} of all products", delta_color="off", delta_arrow="off")
k2.metric("Average discount", f"{f['discount_percentage'].mean():.1f}%",
          f"{f['discount_percentage'].mean() - df['discount_percentage'].mean():+.1f} pts vs all", delta_color="off", delta_arrow="off")
k3.metric("Average rating", f"{f['rating'].mean():.2f} ★",
          f"{f['rating'].mean() - df['rating'].mean():+.2f} vs all", delta_color="off", delta_arrow="off")
k4.metric("Total customer ratings", f"{f['rating_count'].sum():,.0f}",
          f"{f['rating_count'].sum()/df['rating_count'].sum():.0%} of all ratings", delta_color="off", delta_arrow="off")

st.write("")

def style(fig, title, h=380):
    """Plotly figure with a lavender title band, like the reference dashboard."""
    mt, mb = 54, 14
    ph = h - mt - mb
    fig.update_layout(
        template="plotly_white", height=h, margin=dict(l=12, r=12, t=mt, b=mb),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK, size=12),
        title=dict(text=f"<b>{title}</b>", x=0.5, xanchor="center", yref="container",
                   y=1 - (mt / 2) / h, yanchor="middle", font=dict(size=15, color=PURPLE_TXT)),
        shapes=[dict(type="rect", xref="paper", yref="paper", x0=-1, x1=2, y0=1, y1=1 + mt / ph,
                     fillcolor=LAVENDER, line_width=0, layer="below")],
        legend_title_text="Category", paper_bgcolor="#fff", plot_bgcolor="#fff",
        hoverlabel=dict(bgcolor="#fff", font_size=12))
    fig.update_xaxes(gridcolor="#EEF1F6", linecolor="#C9D1DC")
    fig.update_yaxes(gridcolor="#EEF1F6", linecolor="#C9D1DC")
    return fig

_n = [0]
def card(fig, note):
    _n[0] += 1
    with st.container(border=True, key=f"card{_n[0]}"):
        st.plotly_chart(fig, width="stretch", theme=None)
        st.markdown(f'<div class="chart-note">{note}</div>', unsafe_allow_html=True)

# ---------- Row 1: Q1 ----------
c1, c2 = st.columns(2)
with c1:
    share = f.groupby("category_group").size().reset_index(name="products")
    fig = px.pie(share, names="category_group", values="products", hole=0.55,
                 color="category_group", color_discrete_map=PALETTE)
    fig.update_traces(textinfo="percent", sort=False,
                      marker=dict(line=dict(color="#fff", width=2)))
    fig.update_layout(uniformtext_minsize=11, uniformtext_mode="hide")
    card(style(fig, "Share of Products by Category (%)"),
         "Q1/Q4 · Part-to-whole with only 4 categories → donut chart.")

with c2:
    g = f.groupby("category_group")["discount_percentage"].mean().sort_values().reset_index()
    fig = px.bar(g, x="discount_percentage", y="category_group", orientation="h",
                 color="category_group", color_discrete_map=PALETTE, text_auto=".1f",
                 labels={"discount_percentage": "Average discount (%)", "category_group": "Category"})
    fig.update_xaxes(range=[0, 100]).update_layout(showlegend=False)
    fig.update_traces(textposition="outside", cliponaxis=False)
    card(style(fig, "Average Discount by Product Category (%)"),
         "Q1 · Categorical comparison → sorted horizontal bar, axis starts at zero.")

# ---------- Row 2: Q1, Q2 ----------
c3, c4 = st.columns(2)
with c3:
    order = f.groupby("category_group")["rating"].median().sort_values(ascending=False).index
    fig = px.box(f, x="category_group", y="rating", color="category_group",
                 color_discrete_map=PALETTE, category_orders={"category_group": list(order)},
                 hover_data=["product_name"],
                 labels={"rating": "Customer rating (1–5 stars)", "category_group": "Category"})
    fig.update_layout(showlegend=False)
    card(style(fig, "Rating Spread and Median by Category (stars)"),
         "Q1 · Numeric distribution across groups → box plot compares medians and outliers.")

with c4:
    fig = px.scatter(f, x="discount_percentage", y="rating", color="category_group",
                     color_discrete_map=PALETTE, opacity=0.65,
                     hover_data={"product_name": True, "discounted_price": ":,.0f"},
                     labels={"discount_percentage": "Discount (%)", "rating": "Rating (stars)"})
    if len(f) > 2:
        m, b = np.polyfit(f["discount_percentage"], f["rating"], 1)
        xs = np.array([f["discount_percentage"].min(), f["discount_percentage"].max()])
        fig.add_trace(go.Scatter(x=xs, y=m * xs + b, mode="lines", name="Linear trend",
                                 line=dict(color=INK, dash="dash", width=2)))
    card(style(fig, "Discount (%) vs. Customer Rating (stars)"),
         "Q2 · Two numeric variables → scatter plot with trendline.")

# ---------- Row 3: Q3, Q4 ----------
c5, c6 = st.columns(2)
with c5:
    num = ["discounted_price", "actual_price", "discount_amount",
           "discount_percentage", "rating", "rating_count"]
    names = {"discounted_price": "Discounted price", "actual_price": "Actual price",
             "discount_amount": "Discount amount", "discount_percentage": "Discount %",
             "rating": "Rating", "rating_count": "Rating count"}
    corr = f[num].corr(method=method).rename(index=names, columns=names)
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1, aspect="auto")
    fig.update_coloraxes(colorbar_title="r (−1 to +1)")
    card(style(fig, f"Correlation Heatmap of Numeric Metrics ({method.title()} r)"),
         "Q3 · Multi-variable correlation → numeric fields only, diverging scale centered at 0.")

with c6:
    lp = f.assign(log_price=np.log10(f["discounted_price"]))
    fig = px.histogram(lp, x="log_price", nbins=30, color_discrete_sequence=[INDIGO],
                       labels={"log_price": "Discounted price (₹, log scale)"})
    fig.update_xaxes(tickvals=[2, 3, 4, 5], ticktext=["₹100", "₹1,000", "₹10,000", "₹100,000"])
    fig.update_yaxes(title_text="Number of products")
    fig.update_traces(marker_line_color="#fff", marker_line_width=1)
    card(style(fig, "Distribution of Discounted Prices (₹, log scale)"),
         "Q4 · Numeric distribution → histogram; log scale because prices are heavily right-skewed.")

# ---------- Row 4: Q4 ----------
t = f.groupby(["category_group", "sub_category"]).size().reset_index(name="products")
t = t.sort_values("products", ascending=False).head(25)
fig = px.treemap(t, path=["category_group", "sub_category"], values="products",
                 color="category_group", color_discrete_map=PALETTE)
fig.update_traces(marker_line_color="#fff", marker_line_width=2)
card(style(fig, "Product Mix: Top 25 Sub-categories (count of products)", h=420),
     "Q4 · Part-to-whole with many segments → treemap (a pie would exceed 5 categories).")

st.write("")
with st.expander("View filtered data"):
    st.dataframe(f.drop(columns=["category_group"]), width="stretch")
