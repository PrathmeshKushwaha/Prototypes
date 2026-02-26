import streamlit as st
import psycopg2
import pandas as pd
import time

# ---------------------------
# PAGE CONFIG & CUSTOM CSS
# ---------------------------
st.set_page_config(
    page_title="Real-Time Sales Dashboard",
    page_icon="💰",
    layout="wide"
)

# Custom CSS for a sleek look
st.markdown("""
    <style>
    /* Metric Card Styling */
    div[data-testid="stMetric"] {
        background-color: #1e2130;
        border: 1px solid #3e4256;
        padding: 15px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        transition: transform 0.2s;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        border-color: #00ffcc;
    }
    /* App Background */
    .stApp {
        background: linear-gradient(to bottom right, #0e1117, #1c1c1c);
    }
    </style>
    """, unsafe_allow_html=True)

# ---------------------------
# DATABASE CONNECTION
# ---------------------------
@st.cache_resource
def connect_db():
    return psycopg2.connect(
        dbname="salesdb",
        user="postgres",
        password="sirius",
        host="localhost",
        port="5432"
    )

conn = connect_db()

def load_data():
    query = """
    SELECT product, 
           SUM(price*quantity) AS revenue, 
           SUM(quantity) AS units 
    FROM sales_raw 
    GROUP BY product 
    ORDER BY revenue DESC;
    """
    return pd.read_sql(query, conn)

# ---------------------------
# SIDEBAR DESIGN
# ---------------------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3222/3222672.png", width=100)
    st.title("Control Panel")
    st.markdown("---")
    auto_refresh = st.toggle("🛰️ Live Stream", value=True)
    refresh_rate = st.select_slider(
        "Update Frequency",
        options=[1, 2, 5, 10, 30],
        value=2
    )
    st.info("The dashboard updates automatically fetching data from PostgreSQL via Kafka sink.")

# ---------------------------
# MAIN DASHBOARD LOOP
# ---------------------------
st.markdown("# 🚀 **Real-Time Sales Analytics**")
st.caption("Monitoring active sales data streams from PostgreSQL")
st.divider()

placeholder = st.empty()

while True:
    df = load_data()

    with placeholder.container():
        # KPI METRICS
        m1, m2, m3 = st.columns(3)
        
        if not df.empty:
            total_revenue = df["revenue"].sum()
            total_units = df["units"].sum()
            top_product = df.iloc[0]["product"]
            
            m1.metric("💰 Total Revenue", f"₹{total_revenue:,.0f}", delta="Live")
            m2.metric("📦 Units Sold", f"{total_units:,.0f}", delta="Live")
            m3.metric("🏆 Top Seller", top_product)
        else:
            st.warning("Waiting for data from Kafka...")

        st.markdown("###") # Vertical Spacing

        # CHARTS SECTION
        col_left, col_right = st.columns([2, 1])

        with col_left:
            st.markdown("#### 📈 Revenue Performance")
            # Using st.area_chart for a more "flowing" look than bar charts
            st.area_chart(df.set_index("product")["revenue"], color="#00ffcc")

        with col_right:
            st.markdown("#### 📊 Unit Distribution")
            st.bar_chart(df.set_index("product")["units"], color="#ff4b4b")

        # DATA TABLE SECTION
        with st.expander("🔍 View Detailed Raw Records"):
            st.dataframe(
                df.style.background_gradient(cmap='Greens', subset=['revenue']),
                use_container_width=True
            )

    if not auto_refresh:
        st.toast("Auto-refresh paused")
        break

    time.sleep(refresh_rate)