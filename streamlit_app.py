from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="InsightIQ", layout="wide")
TEAL = "#2DD4BF"

@st.cache_data
def load():
    df = pd.read_csv(Path(__file__).parent / "Data/Global_Superstore2.csv", encoding="cp1252")
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%d-%m-%Y")
    df["Year"] = df["Order Date"].dt.year
    df["Order Key"] = df["Order ID"] + "|" + df["Customer ID"]
    return df

data = load()
st.title("InsightIQ | Sales & Profit Overview")
a, b = st.columns(2)
years = a.multiselect("Year", sorted(data["Year"].unique()), placeholder="All years")
markets = b.multiselect("Market", sorted(data["Market"].unique()), placeholder="All markets")
base = data[data["Market"].isin(markets)] if markets else data
df = base[base["Year"].isin(years)] if years else base
if df.empty:
    st.info("No data for this selection.")
    st.stop()

sales, profit = df["Sales"].sum(), df["Profit"].sum()
latest = df["Year"].max()
previous = base.loc[base["Year"] == latest - 1, "Sales"].sum()
current = base.loc[base["Year"] == latest, "Sales"].sum()
kpis = {
    "Total Sales": f"${sales/1e6:.2f}M",
    "Total Profit": f"${profit/1e6:.2f}M",
    "Profit Margin": f"{profit/sales:.2%}",
    "Orders": f"{df['Order Key'].nunique():,}",
    "Customers": f"{df['Customer Name'].nunique():,}",
    f"Sales YoY ({latest})": f"{current/previous-1:.1%}" if previous else "n/a",
}
for col, (name, value) in zip(st.columns(6), kpis.items()):
    col.metric(name, value, border=True)

def bars(column):
    g = df.groupby(column, as_index=False)[["Sales", "Profit"]].sum()
    return alt.Chart(g).mark_bar(color=TEAL).encode(
        x=alt.X("Sales:Q", title="Sales (USD)"),
        y=alt.Y(f"{column}:N", sort="-x", title=None),
        tooltip=[column, alt.Tooltip("Sales:Q", format=",.0f"), alt.Tooltip("Profit:Q", format=",.0f")])

left, right = st.columns([3, 2])
left.subheader("Monthly Sales Trend")
month = df.groupby(df["Order Date"].dt.to_period("M").dt.to_timestamp())["Sales"].sum().reset_index()
left.altair_chart(alt.Chart(month).mark_line(color=TEAL).encode(
    x=alt.X("Order Date:T", title=None), y=alt.Y("Sales:Q", title="Sales (USD)"),
    tooltip=[alt.Tooltip("Order Date:T", format="%b %Y"), alt.Tooltip("Sales:Q", format=",.0f")]))
right.subheader("Sales by Category")
right.altair_chart(bars("Category"))

left, right = st.columns([2, 3])
left.subheader("Sales by Region")
left.altair_chart(bars("Region"))
right.subheader("Profit by Sub-Category")
table = df.groupby("Sub-Category")[["Sales", "Profit"]].sum()
table["Margin %"] = table["Profit"] / table["Sales"] * 100
right.dataframe(table.sort_values("Profit").style
    .format({"Sales": "{:,.0f}", "Profit": "{:,.0f}", "Margin %": "{:.2f}"})
    .map(lambda v: "color: #F87171" if v < 0 else "", subset=["Profit", "Margin %"]), height=460)

st.subheader("Key Insights (all years, all markets)")
st.markdown("""- 2014 sales: \\$4.30M, up 26% vs 2013
- Tables is the only loss-making sub-category (-\\$64K)
- Order lines discounted above 20% lose about \\$815K
- Action: review discounts above 20% and Tables pricing""")
st.caption("Source: Global Superstore sample dataset, 2011 to 2014. Amounts assumed to be USD.")
