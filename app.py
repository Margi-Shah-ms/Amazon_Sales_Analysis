import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Amazon Product EDA Dashboard",
    page_icon="🛒",
    layout="wide",
)


def read_excel_safely(file_path: str) -> pd.DataFrame:
    """Reads a spreadsheet file across Excel, CSV/TSV, and HTML formats safely."""
    errors = []

    for engine in ("openpyxl", "xlrd"):
        try:
            return pd.read_excel(file_path, engine=engine)
        except Exception as exc:
            errors.append(f"{engine}: {exc}")

    for sep in ("\t", ","):
        try:
            df_text = pd.read_csv(file_path, sep=sep)
            if df_text.shape[1] > 1:
                return df_text
        except Exception as exc:
            errors.append(f"read_csv(sep={sep!r}): {exc}")

    try:
        tables = pd.read_html(file_path)
        if tables:
            return tables[0]
    except Exception as exc:
        errors.append(f"read_html: {exc}")

    raise ValueError(
        f"Could not parse '{file_path}'. The file may be corrupted or not a valid spreadsheet. "
        f"Details: {' | '.join(errors)}"
    )


@st.cache_data
def load_and_clean_data(
    raw_xls_path: str = "amazon.xls",
    cleaned_xls_path: str = "amazon_cleaned.xls",
) -> pd.DataFrame:
    if os.path.exists(cleaned_xls_path):
        df = read_excel_safely(cleaned_xls_path)
    elif os.path.exists(raw_xls_path):
        df = read_excel_safely(raw_xls_path)
    else:
        raise FileNotFoundError(
            f"Neither '{cleaned_xls_path}' nor '{raw_xls_path}' was found in the project directory."
        )

    # Drop rows with missing rating_count
    df = df.dropna(subset=["rating_count"]).copy()

    # Clean discounted_price
    df["discounted_price"] = (
        df["discounted_price"]
        .astype(str)
        .str.strip()
        .str.replace("\u20b9", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df["discounted_price"] = (
        pd.to_numeric(df["discounted_price"], errors="coerce").round().astype("Int64")
    )

    # Clean actual_price
    df["actual_price"] = (
        df["actual_price"]
        .astype(str)
        .str.strip()
        .str.replace("\u20b9", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df["actual_price"] = pd.to_numeric(df["actual_price"], errors="coerce")
    df = df.dropna(subset=["actual_price"]).copy()
    df["actual_price"] = df["actual_price"].round().astype(int)

    # Clean discount_percentage
    df["discount_percentage"] = (
        df["discount_percentage"]
        .astype(str)
        .str.replace("%", "", regex=False)
        .str.strip()
    )
    df["discount_percentage"] = pd.to_numeric(df["discount_percentage"], errors="coerce")
    df = df.dropna(subset=["discount_percentage"]).copy()
    df["discount_percentage"] = df["discount_percentage"].round().astype(int)

    # Clean rating (remove '|' and non-numeric entries)
    df["rating"] = df["rating"].astype(str).str.replace("|", "", regex=False).str.strip()
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df = df.dropna(subset=["rating"]).copy()

    # Clean rating_count
    df["rating_count"] = (
        df["rating_count"].astype(str).str.replace(",", "", regex=False).str.strip()
    )
    df["rating_count"] = pd.to_numeric(df["rating_count"], errors="coerce")
    df = df.dropna(subset=["rating_count"]).copy()
    df["rating_count"] = df["rating_count"].round().astype(int)

    # Deduplicate by product_id
    if "product_id" in df.columns:
        df = df.drop_duplicates(subset=["product_id"], keep="first").copy()

    # Feature engineering
    if "main_category" not in df.columns and "category" in df.columns:
        df["main_category"] = df["category"].astype(str).str.split("|").str[0].str.strip()

    if "discount_amount" not in df.columns:
        df["discount_amount"] = df["actual_price"] - df["discounted_price"]

    df = df[df["discount_amount"] >= 0].copy()

    cols_to_drop = ["img_link", "product_link", "user_id", "user_name", "review_id"]
    existing_drop_cols = [c for c in cols_to_drop if c in df.columns]
    df_eda = df.drop(columns=existing_drop_cols).reset_index(drop=True)

    return df_eda


st.title("🛒 Amazon Product Exploratory Data Analysis")
st.markdown(
    "Interactive exploration of product counts, pricing, discounts, and ratings across Amazon categories."
)

# Sidebar data source selector
st.sidebar.header("Data Source")
source_choice = st.sidebar.radio(
    "Select Excel File",
    options=["amazon_cleaned.xls (Pre-cleaned)", "amazon.xls (Raw)"],
    index=0,
)

try:
    if source_choice.startswith("amazon_cleaned.xls"):
        data_eda = load_and_clean_data(
            raw_xls_path="amazon.xls", cleaned_xls_path="amazon_cleaned.xls"
        )
    else:
        data_eda = load_and_clean_data(
            raw_xls_path="amazon.xls", cleaned_xls_path="__non_existent__"
        )
except (FileNotFoundError, ValueError) as e:
    st.error(str(e))
    st.stop()

# Sidebar filters
st.sidebar.header("Filters")
all_categories = sorted(data_eda["main_category"].unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Main Category",
    options=all_categories,
    default=all_categories,
)

min_price = int(data_eda["actual_price"].min())
max_price = int(data_eda["actual_price"].max())
price_range = st.sidebar.slider(
    "Actual Price Range (INR)",
    min_value=min_price,
    max_value=max_price,
    value=(min_price, max_price),
)

min_rating = st.sidebar.slider(
    "Minimum Rating",
    min_value=float(data_eda["rating"].min()),
    max_value=float(data_eda["rating"].max()),
    value=float(data_eda["rating"].min()),
    step=0.1,
)

filtered_df = data_eda[
    (data_eda["main_category"].isin(selected_categories))
    & (data_eda["actual_price"].between(price_range[0], price_range[1]))
    & (data_eda["rating"] >= min_rating)
].copy()

if filtered_df.empty:
    st.warning("No products match the selected filters. Adjust the filter criteria in the sidebar.")
    st.stop()

# KPI row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Products", f"{len(filtered_df):,}")
col2.metric("Avg. Actual Price", f"INR {filtered_df['actual_price'].mean():,.2f}")
col3.metric("Avg. Discounted Price", f"INR {filtered_df['discounted_price'].mean():,.2f}")
col4.metric("Avg. Discount (%)", f"{filtered_df['discount_percentage'].mean():.1f}%")

st.divider()

# Chart 1: Product Distribution by Main Category
category_counts = filtered_df["main_category"].value_counts().reset_index()
category_counts.columns = ["Category", "Product_Count"]

fig_dist = px.bar(
    category_counts,
    x="Category",
    y="Product_Count",
    title="Product Distribution by Main Category",
    text="Product_Count",
    labels={"Category": "Product Category", "Product_Count": "Number of Products"},
)
fig_dist.update_traces(textposition="auto")
fig_dist.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_dist, use_container_width=True)

# Chart 2 & Summary Table: Average Actual Price by Category
count_col = "product_id" if "product_id" in filtered_df.columns else "main_category"
price_summary = (
    filtered_df.groupby("main_category")
    .agg(
        Product_Count=(count_col, "count"),
        Average_Price=("actual_price", "mean"),
    )
    .sort_values(by="Average_Price", ascending=False)
    .reset_index()
)
price_summary["Average_Price"] = price_summary["Average_Price"].round(2)

fig_price = px.bar(
    price_summary,
    x="main_category",
    y="Average_Price",
    title="Average Product Price by Category",
    text="Average_Price",
    labels={"main_category": "Product Category", "Average_Price": "Average Actual Price (INR)"},
)
fig_price.update_traces(textposition="auto")
fig_price.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_price, use_container_width=True)

st.subheader("Category Price Summary")
st.dataframe(price_summary, use_container_width=True, hide_index=True)

st.subheader("Cleaned Dataset Preview")
st.dataframe(filtered_df, use_container_width=True, hide_index=True)
