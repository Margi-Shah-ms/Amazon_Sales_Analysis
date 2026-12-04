import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Amazon Sales EDA Dashboard",
    page_icon="🛒",
    layout="wide",
)


def read_csv_safely(file_path: str) -> pd.DataFrame:
    """Reads a CSV file safely across common encodings and delimiters."""
    errors = []
    for encoding in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
        for sep in (",", "\t"):
            try:
                df = pd.read_csv(file_path, sep=sep, encoding=encoding)
                if df.shape[1] > 1:
                    return df
            except Exception as exc:
                errors.append(f"{encoding} (sep={sep!r}): {exc}")

    raise ValueError(
        f"Could not parse '{file_path}'. Please ensure it is a valid CSV file. "
        f"Details: {' | '.join(errors[:4])}"
    )


@st.cache_data
def load_and_clean_data(file_path: str) -> tuple[pd.DataFrame, int]:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"'{file_path}' was not found in the project directory.")

    df = read_csv_safely(file_path)
    raw_row_count = len(df)

    # Drop rows with missing rating_count
    df = df.dropna(subset=["rating_count"]).copy()

    # Clean discounted_price
    df["discounted_price"] = (
        df["discounted_price"]
        .astype(str)
        .str.strip()
        .str.replace("\u20b9", "", regex=False)
        .str.replace("â‚¹", "", regex=False)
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
        .str.replace("â‚¹", "", regex=False)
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

    return df_eda, raw_row_count


st.title("🛒 Amazon Sales Exploratory Data Analysis")
st.markdown(
    "Interactive exploration of sales listings, pricing, discounts, and ratings across Amazon categories."
)

# Sidebar data source selector
st.sidebar.header("Data Source")
source_choice = st.sidebar.radio(
    "Select CSV File",
    options=["amazon_cleaned.csv (Pre-cleaned)", "amazon.csv (Raw)"],
    index=0,
)

selected_file = (
    "amazon_cleaned.csv"
    if source_choice.startswith("amazon_cleaned.csv")
    else "amazon.csv"
)

try:
    data_eda, raw_rows = load_and_clean_data(selected_file)
except (FileNotFoundError, ValueError) as e:
    st.error(str(e))
    st.stop()

st.sidebar.caption(
    f"Loaded: `{selected_file}` ({raw_rows:,} file rows -> {len(data_eda):,} cleaned rows)"
)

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
    st.warning("No records match the selected filters. Adjust the filter criteria in the sidebar.")
    st.stop()

# KPI row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Listings", f"{len(filtered_df):,}")
col2.metric("Avg. Actual Price", f"INR {filtered_df['actual_price'].mean():,.2f}")
col3.metric("Avg. Discounted Price", f"INR {filtered_df['discounted_price'].mean():,.2f}")
col4.metric("Avg. Discount (%)", f"{filtered_df['discount_percentage'].mean():.1f}%")

st.divider()

# Row 1: Bar Chart + Pie Chart for Category Distribution
category_counts = filtered_df["main_category"].value_counts().reset_index()
category_counts.columns = ["Category", "Item_Count"]

row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    fig_dist = px.bar(
        category_counts,
        x="Category",
        y="Item_Count",
        title="Sales Distribution by Main Category",
        text="Item_Count",
        labels={"Category": "Category", "Item_Count": "Number of Listings"},
    )
    fig_dist.update_traces(textposition="auto")
    fig_dist.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_dist, use_container_width=True)

with row1_col2:
    fig_pie = px.pie(
        category_counts,
        names="Category",
        values="Item_Count",
        title="Category Share (%)",
        hole=0.35,
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig_pie, use_container_width=True)

# Row 2: Average Actual Price by Category + Discount Percentage Distribution
count_col = "product_id" if "product_id" in filtered_df.columns else "main_category"
price_summary = (
    filtered_df.groupby("main_category")
    .agg(
        Item_Count=(count_col, "count"),
        Average_Price=("actual_price", "mean"),
    )
    .sort_values(by="Average_Price", ascending=False)
    .reset_index()
)
price_summary["Average_Price"] = price_summary["Average_Price"].round(2)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    fig_price = px.bar(
        price_summary,
        x="main_category",
        y="Average_Price",
        title="Average Price by Category",
        text="Average_Price",
        labels={"main_category": "Category", "Average_Price": "Average Actual Price (INR)"},
    )
    fig_price.update_traces(textposition="auto")
    fig_price.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_price, use_container_width=True)

with row2_col2:
    fig_disc = px.histogram(
        filtered_df,
        x="discount_percentage",
        nbins=20,
        title="Discount Percentage Distribution",
        labels={"discount_percentage": "Discount (%)", "count": "Number of Listings"},
    )
    st.plotly_chart(fig_disc, use_container_width=True)

# Row 3: Rating vs. Discounted Price Scatter
fig_scatter = px.scatter(
    filtered_df,
    x="rating",
    y="discounted_price",
    color="main_category",
    hover_data=["product_name", "actual_price", "discount_percentage"]
    if "product_name" in filtered_df.columns
    else ["actual_price", "discount_percentage"],
    title="Customer Rating vs. Discounted Price",
    labels={"rating": "Rating", "discounted_price": "Discounted Price (INR)"},
)
st.plotly_chart(fig_scatter, use_container_width=True)

st.subheader("Category Price Summary")
st.dataframe(price_summary, use_container_width=True, hide_index=True)

st.subheader("Cleaned Sales Dataset Preview")
st.dataframe(filtered_df, use_container_width=True, hide_index=True)
