import json
import re
from collections import Counter
from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st
import docx
import pdfplumber
from PIL import Image

st.set_page_config(page_title="InsightIQ", layout="wide")
TEAL, NONE = "#2DD4BF", "(none)"

def read(source, name):
    if name.lower().endswith(("xlsx", "xls")):
        return pd.read_excel(source)
    first = source.readline()
    source.seek(0)
    sep = max([",", ";", "\t", "|"], key=lambda d: first.count(d.encode()))
    try:
        return pd.read_csv(source, sep=sep, encoding="utf-8-sig")
    except UnicodeDecodeError:
        source.seek(0)
        return pd.read_csv(source, sep=sep, encoding="cp1252")

def to_number(s):
    if pd.api.types.is_numeric_dtype(s):
        return s
    return pd.to_numeric(s.astype(str).str.replace(r"[₹$€£,%\s]|Rs\.?", "", regex=True), errors="coerce")

def to_date(s):
    if pd.api.types.is_datetime64_any_dtype(s):
        return s
    text = s.astype(str).str.strip()
    if text.str.match(r"\d{4}-").mean() > 0.8:
        return pd.to_datetime(text, errors="coerce", format="mixed")
    second = pd.to_numeric(text.str.extract(r"^\d{1,2}[-/](\d{1,2})[-/]")[0], errors="coerce")
    return pd.to_datetime(text, errors="coerce", format="mixed", dayfirst=not (second > 12).any())

STOP = set("the a an and or of to in is are was for on with this that it as be by at from".split())

def show_text(text):
    words = re.findall(r"[^\W\d_]{3,}", text.lower())
    a, b, c = st.columns(3)
    a.metric("Words", f"{len(text.split()):,}", border=True)
    b.metric("Characters", f"{len(text):,}", border=True)
    c.metric("Lines", f"{len(text.splitlines()):,}", border=True)
    top = pd.DataFrame(Counter(w for w in words if w not in STOP).most_common(15), columns=["Word", "Count"])
    if len(top):
        st.subheader("Most frequent words")
        st.altair_chart(alt.Chart(top).mark_bar(color=TEAL).encode(x="Count:Q", y=alt.Y("Word:N", sort="-x")))
    st.text_area("Text preview", text[:3000], height=250)

def other_file(file):
    ext = file.name.lower().rsplit(".", 1)[-1]
    if ext == "json":
        data = json.load(file)
        if isinstance(data, dict):
            data = next((v for v in data.values() if isinstance(v, list)), data)
        flat = pd.json_normalize(data)
        return flat.apply(lambda s: s.map(lambda v: str(v) if isinstance(v, (list, dict)) else v))
    if ext == "pdf":
        with pdfplumber.open(file) as pdf:
            tables = [t for p in pdf.pages for t in p.extract_tables() if len(t) > 1]
            text = "\n".join(p.extract_text() or "" for p in pdf.pages)
        if tables:
            t = max(tables, key=len)
            head = [f"{h or 'column'}_{i}" for i, h in enumerate(t[0])]
            return pd.DataFrame(t[1:], columns=head)
        show_text(text)
    elif ext == "docx":
        show_text("\n".join(p.text for p in docx.Document(file).paragraphs))
    elif ext in ("png", "jpg", "jpeg"):
        image = Image.open(file)
        st.image(image)
        a, b, c = st.columns(3)
        a.metric("Width", image.width, border=True)
        b.metric("Height", image.height, border=True)
        c.metric("Format", image.format, border=True)
        hist = image.convert("RGB").histogram()
        st.subheader("Colour distribution")
        st.line_chart(pd.DataFrame({"Red": hist[:256], "Green": hist[256:512], "Blue": hist[512:]}),
                      color=["#F87171", "#2DD4BF", "#60A5FA"])
    else:
        show_text(file.read().decode("utf-8", errors="replace"))
    st.stop()

def chart_counts(series, title):
    g = series.astype(str)[series.notna()].value_counts().head(10).reset_index()
    g.columns = ["Group", "Records"]
    st.subheader(title)
    st.altair_chart(alt.Chart(g).mark_bar(color=TEAL).encode(
        x="Records:Q", y=alt.Y("Group:N", sort="-x", title=None), tooltip=["Group:N", "Records:Q"]))

def overview(df):
    nums, dates, cats = [], [], []
    for c in df.columns:
        s = df[c].dropna()
        if s.empty:
            continue
        is_id = re.search(r"(^|[ _])(id|no|code)$", str(c).lower())
        if to_number(s).notna().mean() > 0.8 and not is_id:
            nums.append(c)
        elif not pd.api.types.is_numeric_dtype(s) and to_date(s.head(200)).notna().mean() > 0.8:
            dates.append(c)
        elif not is_id and 1 < s.astype(str).nunique() <= max(50, len(s) // 2):
            cats.append(c)
    values = {"Rows": len(df), "Columns": df.shape[1], "Missing values": int(df.isna().sum().sum()),
              "Duplicate rows": int(df.duplicated().sum())}
    for col, (label, value) in zip(st.columns(4), values.items()):
        col.metric(label, f"{value:,}", border=True)
    notes = [f"{len(nums)} numeric, {len(cats)} category and {len(dates)} date columns detected."]
    if len(df) and df.isna().sum().max() > 0:
        worst = df.isna().sum().idxmax()
        notes.append(f"Most missing values: {worst} ({df[worst].isna().mean():.0%}).")
    if dates:
        d = to_date(df[dates[0]]).dropna()
        month = d.dt.to_period("M").dt.to_timestamp().value_counts().sort_index()
        st.subheader(f"Records over time ({dates[0]})")
        st.line_chart(month, color=TEAL)
    for col, c in zip(st.columns(2), cats[:2]):
        with col:
            chart_counts(df[c], f"Records by {c}")
        notes.append(f"Most common {c}: {df[c].astype(str)[df[c].notna()].mode().iloc[0]}.")
    if nums:
        pick = st.selectbox("Numeric column to explore", nums)
        x = to_number(df[pick]).dropna()
        a, b, c, d = st.columns(4)
        a.metric("Average", f"{x.mean():,.2f}", border=True)
        b.metric("Median", f"{x.median():,.2f}", border=True)
        c.metric("Min", f"{x.min():,.2f}", border=True)
        d.metric("Max", f"{x.max():,.2f}", border=True)
        hist = pd.cut(x, 20).value_counts(sort=False)
        st.altair_chart(alt.Chart(pd.DataFrame({"Range": [f"{i.left:,.1f}" for i in hist.index], "Records": hist.values}))
                        .mark_bar(color=TEAL).encode(x=alt.X("Range:N", sort=None), y="Records:Q"))
    if len(nums) > 1:
        st.subheader("Correlation between numeric columns")
        st.dataframe(pd.DataFrame({c: to_number(df[c]) for c in nums}).corr().round(2))
    st.subheader("Key Insights")
    st.markdown("\n".join(f"- {n}" for n in notes))
    st.subheader("Data preview")
    st.dataframe(df.head(100).astype(str))

def clean(df, dedupe, fill):
    log = []
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].map(lambda v: (v.strip() or None) if isinstance(v, str) else v)
    rows, columns = df.shape
    df = df.dropna(how="all").dropna(axis=1, how="all")
    if rows - len(df):
        log.append(f"Removed {rows - len(df):,} empty rows.")
    if columns - df.shape[1]:
        log.append(f"Removed {columns - df.shape[1]} empty columns.")
    if dedupe:
        before = len(df)
        df = df.drop_duplicates()
        if before - len(df):
            log.append(f"Removed {before - len(df):,} duplicate rows.")
    for c in df.select_dtypes(include=["object", "string"]).columns:
        s = df[c].dropna()
        if s.empty or s.astype(str).str.match(r"0\d").any():
            continue
        if to_number(s).notna().all():
            df[c] = to_number(df[c])
            log.append(f"Converted '{c}' from text to number.")
    if fill:
        for c in df.columns:
            n = int(df[c].isna().sum())
            if not n:
                continue
            if pd.api.types.is_numeric_dtype(df[c]):
                df[c] = df[c].fillna(df[c].median())
                log.append(f"Filled {n:,} missing values in '{c}' with the median.")
            else:
                df[c] = df[c].fillna("Unknown")
                log.append(f"Filled {n:,} missing values in '{c}' with 'Unknown'.")
    return df.reset_index(drop=True), log

def guess(columns, words):
    for word in words:
        for c in columns:
            if word in str(c).lower().replace("_", " "):
                return c
    return NONE

st.title("InsightIQ | Auto Dashboard")
file = st.sidebar.file_uploader("Upload your data (CSV or Excel)", type=["csv", "tsv", "xlsx", "xls", "json", "txt", "pdf", "docx", "png", "jpg", "jpeg"])
try:
    if file:
        name = file.name
        if name.lower().endswith(("csv", "tsv", "xlsx", "xls")):
            raw = read(file, name)
        else:
            raw = other_file(file)
    else:
        name = "Global_Superstore2.csv"
        with open(Path(__file__).parent / "Data" / name, "rb") as f:
            raw = read(f, name)
except Exception as error:
    st.error(f"This file could not be read: {error}")
    st.stop()
if raw.empty:
    st.warning("The file has no rows.")
    st.stop()
st.caption(f"Showing: {name} ({len(raw):,} rows, {raw.shape[1]} columns)")

st.sidebar.subheader("Data cleaning")
dedupe = st.sidebar.checkbox("Remove duplicate rows", value=True)
fill = st.sidebar.checkbox("Fill missing values", value=False)
try:
    raw, log = clean(raw, dedupe, fill)
except TypeError:
    log = ["Cleaning was skipped: this data has nested values."]
if raw.empty:
    st.warning("No data is left after cleaning.")
    st.stop()
with st.expander(f"Cleaning report ({len(log)} changes)"):
    st.markdown("\n".join(f"- {line}" for line in log) or "No cleaning was needed.")
    st.download_button("Download cleaned data", raw.to_csv(index=False), "cleaned_data.csv", "text/csv")

sales_like = any(w in str(c).lower() for c in raw.columns for w in ["sales", "revenue"])
if not sales_like:
    overview(raw)
    st.stop()

cols = list(raw.columns)
numeric = [c for c in cols if to_number(raw[c]).notna().mean() > 0.8]
st.sidebar.subheader("Column mapping")
st.sidebar.caption("Auto-detected. Change any that look wrong.")

def pick(label, words, options):
    options = [NONE] + options
    found = guess(options[1:], words)
    return st.sidebar.selectbox(label, options, index=options.index(found), key=f"{name}-{label}")

date = pick("Date", ["order date", "invoice date", "date"], cols)
sales = pick("Sales / Revenue", ["sales", "revenue", "amount", "total"], numeric)
profit = pick("Profit", ["profit"], numeric)
category = pick("Category", ["category", "product line", "product", "item"], cols)
region = pick("Region", ["region", "state", "city", "country", "market"], cols)
order = pick("Order ID", ["order id", "invoice", "transaction", "order no"], cols)
customer = pick("Customer", ["customer name", "customer id", "customer", "client"], cols)
discount = pick("Discount", ["discount"], numeric)

df = raw.copy()
for c in {sales, profit, discount} - {NONE}:
    df[c] = to_number(df[c])
if date != NONE:
    df["_date"] = to_date(df[date])
    years = sorted(df["_date"].dt.year.dropna().astype(int).unique())
    chosen = st.sidebar.multiselect("Year filter", years, key=f"{name}-years")
    if chosen:
        df = df[df["_date"].dt.year.isin(chosen)]

def bars(column, value):
    g = df.groupby(column)[value].sum().nlargest(10).reset_index()
    g.columns = ["Group", "Value"]
    return alt.Chart(g).mark_bar(color=TEAL).encode(
        x=alt.X("Value:Q", title=str(value)), y=alt.Y("Group:N", sort="-x", title=None),
        tooltip=["Group:N", alt.Tooltip("Value:Q", format=",.0f")])

if sales == NONE:
    overview(raw)
    st.stop()

total = df[sales].sum()
kpis = {"Total Sales": f"{total:,.0f}"}
if profit != NONE:
    kpis["Total Profit"] = f"{df[profit].sum():,.0f}"
    if total:
        kpis["Profit Margin"] = f"{df[profit].sum() / total:.2%}"
if order != NONE:
    keys = [order] + ([customer] if customer != NONE else [])
    kpis["Orders"] = f"{len(df[keys].drop_duplicates()):,}"
if customer != NONE:
    kpis["Customers"] = f"{df[customer].nunique():,}"
for col, (label, value) in zip(st.columns(len(kpis)), kpis.items()):
    col.metric(label, value, border=True)

insights = []
if date != NONE and df["_date"].notna().any():
    month = df.dropna(subset=["_date"]).groupby(df["_date"].dt.to_period("M"))[sales].sum()
    insights.append(f"Best month: {month.idxmax().strftime('%b %Y')} with sales of {month.max():,.0f}.")
    month = month.rename_axis("Month").reset_index(name="Sales")
    month["Month"] = month["Month"].dt.to_timestamp()
    st.subheader("Monthly Sales Trend")
    st.altair_chart(alt.Chart(month).mark_line(color=TEAL, point=True).encode(
        x=alt.X("Month:T", title=None), y="Sales:Q",
        tooltip=[alt.Tooltip("Month:T", format="%b %Y"), alt.Tooltip("Sales:Q", format=",.0f")]))

shown = [(c, t) for c, t in [(category, "Category"), (region, "Region")] if c != NONE]
if shown:
    for col, (field, title) in zip(st.columns(len(shown)), shown):
        col.subheader(f"Sales by {title} (top 10)")
        col.altair_chart(bars(field, sales))
        group = df.groupby(field)[sales].sum()
        if len(group) and total:
            insights.append(f"Top {title.lower()}: {group.idxmax()} ({group.max() / total:.0%} of sales).")

if profit != NONE and category != NONE:
    table = df.groupby(category)[[sales, profit]].sum().sort_values(profit)
    st.subheader("Profit by Category")
    st.dataframe(table.head(20))
    loss = table[table[profit] < 0]
    if len(loss):
        insights.append(f"{len(loss)} loss-making group(s); the biggest is {loss.index[0]} ({loss[profit].iloc[0]:,.0f}).")

if profit != NONE and discount != NONE:
    rate = df[discount] / 100 if df[discount].max() > 1 else df[discount]
    deep = df.loc[rate > 0.2, profit].sum()
    if deep < 0:
        insights.append(f"Rows discounted above 20% lose {-deep:,.0f} in total.")

if insights:
    st.subheader("Key Insights")
    st.markdown("\n".join(f"- {i}" for i in insights))
with st.expander("Preview data"):
    st.dataframe(raw.head(100))
