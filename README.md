# 🛒 Amazon Product EDA & Interactive Streamlit Dashboard



<p align="center">
  <img src="https://img.shields.io/badge/Amazon-Product%20EDA-FF9900?style=for-the-badge&logo=amazon&logoColor=white" />
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/Plotly-Visualization-3F4F75?style=for-the-badge&logo=plotly&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
</p>

<p align="center">
  <b>Exploring E-Commerce Data Through Python & Interactive Visualizations</b>
</p>



---

## 📌 1. Project Overview

This project focuses on performing **Exploratory Data Analysis (EDA)** on an Amazon product dataset to understand product pricing, discount strategies, category distribution, and customer ratings.

Using Python, Pandas, and Plotly, the raw dataset is cleaned, transformed, and analyzed to identify meaningful patterns and business insights.

An interactive **Streamlit Dashboard** is also developed to present the analysis through a user-friendly interface.

### 🎯 Project Objectives

- Understand and explore Amazon product data.
- Clean and prepare raw data for analysis.
- Analyze product pricing and discount patterns.
- Explore customer ratings and review counts.
- Identify category-wise product distribution.
- Detect potential outliers.
- Present analytical findings through visualizations and an interactive dashboard.

---

## 📊 2. Dataset Information

**Dataset:** `amazon.csv`

The dataset contains Amazon product information, including pricing, discounts, customer ratings, reviews, and product categories.

**Dataset Overview:**

| Attribute           | Description                      |
| ------------------- | -------------------------------- |
| Product ID          | Unique product identifier        |
| Product Name        | Name of the product              |
| Category            | Product category and subcategory |
| Actual Price        | Original product price           |
| Discounted Price    | Price after discount             |
| Discount Percentage | Discount offered on the product  |
| Rating              | Average customer rating          |
| Rating Count        | Number of customer ratings       |
| About Product       | Product description              |
| Review Details      | Customer review information      |
| Product Links       | Product and image URLs           |

The original dataset contains **1,465 records and 16 columns**.

---

## 🧹 3. Data Cleaning & Preparation

Data cleaning was performed using Pandas to make the dataset suitable for analysis.

The following operations were performed:

- **Data Inspection:** Examined dataset structure, dimensions, column names, data types, and missing values.
- **Missing Value Handling:** Identified missing values and removed records with missing rating counts and invalid ratings.
- **Price Cleaning:** Removed ₹ symbols, commas, and unnecessary spaces from actual and discounted prices.
- **Discount Conversion:** Removed percentage symbols and converted discount values into numeric format.
- **Rating Cleaning:** Removed inconsistent characters and converted ratings into numeric values.
- **Rating Count Conversion:** Removed thousand separators and converted rating counts into numeric format.
- **Duplicate Management:** Checked duplicate records and removed duplicate product listings using `product_id`.
- **Feature Engineering:** Created `main_category` by extracting the primary product category.
- **Discount Calculation:** Created `discount_amount` using actual price minus discounted price.
- **Data Validation:** Verified the final dataset structure, data types, and missing values.

---

## 🔍 4. Business Problems & EDA

The project explores the following business questions to understand Amazon's product-level data:

| No. | Business Question                                                       |
| --- | ----------------------------------------------------------------------- |
| 01  | Which product category has the highest number of listed products?       |
| 02  | Which categories have the highest and lowest average product prices?    |
| 03  | Which product categories offer the highest average discounts?           |
| 04  | Which products have the highest and lowest customer ratings?            |
| 05  | Which categories receive the highest number of customer ratings?        |
| 06  | Is there a relationship between product ratings and rating counts?      |
| 07  | Is there a relationship between actual prices and discount percentages? |
| 08  | What is the distribution of discount amounts across products?           |
| 09  | Are there potential outliers in product prices and discount amounts?    |
| 10  | How are products distributed across different categories?               |

### 📈 Analysis & Visualization Techniques

- Category-wise product distribution
- Average price and discount comparison
- Top-rated and lowest-rated product analysis
- Customer rating distribution
- Scatter plots for relationship analysis
- Histograms for numerical distributions
- Box plots for outlier detection
- IQR (Interquartile Range) method

---

## 💡 5. Key Business Insights

Some important findings from the analysis include:

- **Category Dominance:** Electronics has the highest product count with 490 products, followed by Home & Kitchen with 447 and Computers & Accessories with 373.
- **Product Pricing:** Electronics has the highest average actual price among the major categories at approximately ₹10,418.
- **Discount Strategy:** Home Improvement has the highest average discount percentage at 57.50%.
- **Customer Engagement:** Electronics leads in total customer ratings with more than 14.2 million ratings.
- **Rating Analysis:** A higher number of customer ratings does not necessarily indicate a higher product rating.
- **Discount Distribution:** Approximately 87.46% of products have discount amounts between ₹0 and ₹5,000.
- **Outlier Detection:** A few products have exceptionally high prices, rating counts, and discount amounts.

These findings help understand product distribution, pricing variations, discount patterns, and customer engagement across Amazon product categories.

---

## 🛠️ 6. Technologies Used

| Technology       | Purpose                        |
| ---------------- | ------------------------------ |
| Python           | Programming and analysis       |
| Pandas           | Data cleaning and manipulation |
| NumPy            | Numerical operations           |
| Plotly           | Interactive visualizations     |
| Seaborn          | Statistical visualization      |
| Streamlit        | Interactive dashboard          |
| Jupyter Notebook | Exploratory Data Analysis      |

---
## output: 

<img width="1300" height="398" alt="image" src="https://github.com/user-attachments/assets/0750cb64-beed-4337-a18a-4a747625fe8e" />
<img width="1297" height="434" alt="image" src="https://github.com/user-attachments/assets/fdd4775a-e57e-473b-9056-3297818d3266" />
<img width="1306" height="390" alt="image" src="https://github.com/user-attachments/assets/c50a90cf-620c-4529-97b6-464d3f1842c0" />
<img width="1318" height="361" alt="image" src="https://github.com/user-attachments/assets/b8768ce4-53c9-4ad2-aa55-80fc0551e37e" />
