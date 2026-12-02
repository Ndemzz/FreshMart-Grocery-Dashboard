
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="FreshMart Analytics",
    page_icon="🛒",
    layout="wide"
)

# CUSTOM STYLING
st.markdown("""
<style>
    .main {background-color: #F7F9F7;}
    h1 {color: #176B45;}
    h2, h3 {color: #245C43;}
    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #E2E8E3;
        padding: 15px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# 1. GENERATE SAMPLE DATA
@st.cache_data
def generate_data():
    rng = np.random.default_rng(42)

    products = {
        "Food Staples": {
            "Rice": 420,
            "Sugar": 170,
            "Maize Flour": 150,
            "Cooking Oil": 290
        },
        "Dairy": {
            "Milk": 75,
            "Yoghurt": 130,
            "Butter": 260
        },
        "Bakery": {
            "Bread": 70,
            "Buns": 100,
            "Mandazi": 80
        },
        "Beverages": {
            "Soda": 70,
            "Water": 60,
            "Fruit Juice": 180
        },
        "Fruits & Vegetables": {
            "Tomatoes": 100,
            "Onions": 120,
            "Potatoes": 180,
            "Bananas": 100
        },
        "Household": {
            "Soap": 90,
            "Detergent": 250,
            "Toilet Paper": 180
        }
    }

    rows = []
    dates = pd.date_range(
        start="2025-01-01",
        end="2025-12-31"
    )

    categories = list(products.keys())

    for i in range(1500):
        category = rng.choice(categories)
        product = rng.choice(list(products[category].keys()))

        quantity = int(rng.integers(1, 6))
        unit_price = products[category][product]
        unit_cost = round(unit_price * 0.75, 2)

        discount = float(rng.choice([0, 0, 0.05, 0.10]))
        revenue = round(
            quantity * unit_price * (1 - discount), 2
        )

        total_cost = round(quantity * unit_cost, 2)
        profit = round(revenue - total_cost, 2)

        rows.append({
            "Transaction_ID": f"FM{i+1:05d}",
            "Date": pd.Timestamp(rng.choice(dates)),
            "Product": product,
            "Category": category,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Discount": discount,
            "Revenue": revenue,
            "Cost": total_cost,
            "Profit": profit,
            "Payment_Method": rng.choice(
                ["M-Pesa", "Cash", "Card"],
                p=[0.62, 0.30, 0.08]
            ),
            "Customer_Type": rng.choice(
                ["Regular", "Walk-in"],
                p=[0.38, 0.62]
            )
        })

    return pd.DataFrame(rows).sort_values("Date")


df = generate_data()


# 2. SIDEBAR FILTERS
st.sidebar.title("🛒 FreshMart")
st.sidebar.caption("Mini Supermarket Analytics")
st.sidebar.divider()

st.sidebar.subheader("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Select date range",
    value=(
        df["Date"].min().date(),
        df["Date"].max().date()
    ),
    min_value=df["Date"].min().date(),
    max_value=df["Date"].max().date()
)

categories = st.sidebar.multiselect(
    "Product categories",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

payments = st.sidebar.multiselect(
    "Payment methods",
    options=sorted(df["Payment_Method"].unique()),
    default=sorted(df["Payment_Method"].unique())
)


# 3. FILTER DATA
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = date_range

if start_date > end_date:
    st.error("Please select a valid date range.")
    st.stop()

filtered = df[
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date) &
    (df["Category"].isin(categories)) &
    (df["Payment_Method"].isin(payments))
].copy()


# 4. DASHBOARD HEADER
st.title("🛒 FreshMart Grocery Store Dashboard")
st.markdown(
    "### Sales and Business Performance Analytics"
)

st.caption(
    "Fictional Kenyan mini supermarket | "
    "Sample data | Currency: KES"
)

if filtered.empty:
    st.warning("No records match your selected filters.")
    st.stop()


# 5. KEY PERFORMANCE INDICATORS
revenue = filtered["Revenue"].sum()
transactions = filtered["Transaction_ID"].nunique()
units = filtered["Quantity"].sum()
profit = filtered["Profit"].sum()

average_sale = revenue / transactions
profit_margin = (profit / revenue * 100) if revenue else 0

st.subheader("Business Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"KES {revenue:,.0f}")
c2.metric("Transactions", f"{transactions:,}")
c3.metric("Units Sold", f"{units:,}")
c4.metric("Gross Profit", f"KES {profit:,.0f}")

c5, c6 = st.columns(2)

c5.metric("Average Transaction", f"KES {average_sale:,.0f}")
c6.metric("Gross Profit Margin", f"{profit_margin:.1f}%")

st.divider()


# 6. MONTHLY SALES TREND
st.subheader("Monthly Revenue Trend")

filtered["Month"] = filtered["Date"].dt.to_period("M").astype(str)

monthly = filtered.groupby(
    "Month", as_index=False
)["Revenue"].sum()

fig = px.line(
    monthly,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Performance",
    labels={
        "Month": "Month",
        "Revenue": "Revenue (KES)"
    }
)

st.plotly_chart(fig, use_container_width=True)


# 7. CATEGORY AND PAYMENT ANALYSIS
col1, col2 = st.columns(2)

with col1:
    st.subheader("Revenue by Category")

    category_sales = filtered.groupby(
        "Category", as_index=False
    )["Revenue"].sum().sort_values(
        "Revenue", ascending=False
    )

    fig = px.bar(
        category_sales,
        x="Category",
        y="Revenue",
        color="Category",
        title="Product Category Performance"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Payment Methods")

    payment_sales = filtered.groupby(
        "Payment_Method", as_index=False
    )["Revenue"].sum()

    fig = px.pie(
        payment_sales,
        names="Payment_Method",
        values="Revenue",
        hole=0.45,
        title="Revenue by Payment Method"
    )

    st.plotly_chart(fig, use_container_width=True)


# 8. TOP SELLING PRODUCTS
st.subheader("Top 10 Best-Selling Products")

top_products = (
    filtered.groupby("Product", as_index=False)["Quantity"]
    .sum()
    .sort_values("Quantity", ascending=False)
    .head(10)
    .sort_values("Quantity")
)

fig = px.bar(
    top_products,
    x="Quantity",
    y="Product",
    orientation="h",
    title="Products Ranked by Units Sold",
    labels={"Quantity": "Units Sold"}
)

st.plotly_chart(fig, use_container_width=True)


# 9. CUSTOMER ANALYSIS
col1, col2 = st.columns(2)

with col1:
    st.subheader("Customer Analysis")

    customer_sales = filtered.groupby(
        "Customer_Type", as_index=False
    )["Revenue"].sum()

    fig = px.bar(
        customer_sales,
        x="Customer_Type",
        y="Revenue",
        color="Customer_Type",
        title="Revenue by Customer Type"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Sales by Day of Week")

    weekday_order = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    filtered["Day"] = filtered["Date"].dt.day_name()

    weekday_sales = filtered.groupby(
        "Day", as_index=False
    )["Revenue"].sum()

    weekday_sales["Day"] = pd.Categorical(
        weekday_sales["Day"],
        categories=weekday_order,
        ordered=True
    )

    weekday_sales = weekday_sales.sort_values("Day")

    fig = px.bar(
        weekday_sales,
        x="Day",
        y="Revenue",
        title="Revenue by Shopping Day"
    )

    st.plotly_chart(fig, use_container_width=True)


# 10. TRANSACTION RECORDS
st.divider()
st.subheader("Sales Transaction Records")

st.dataframe(
    filtered.drop(columns=["Month", "Day"], errors="ignore"),
    use_container_width=True,
    hide_index=True
)

# DOWNLOAD DATA
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Sales Data",
    data=csv,
    file_name="FreshMart_Sales_Data.csv",
    mime="text/csv"
)

st.caption(
    "FreshMart Grocery Analytics | "
    "MSc Data Science – Module 6 | "
    "Educational sample dataset"
)
