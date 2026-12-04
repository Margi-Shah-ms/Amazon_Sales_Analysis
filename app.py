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
    "Actual Price Range (
