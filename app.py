import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px

# DATABASE
engine = create_engine("mysql+mysqlconnector://root:Prinsh%40778399@localhost:3306/marketing_db")

@st.cache_data
def run_query(query):
    return pd.read_sql(query, engine)

# PAGE CONFIG
st.set_page_config(page_title="Marketing Analytics", layout="wide")

st.title("📊 Marketing Analytics Dashboard")

# KPI
kpi = run_query("""
SELECT 
    COUNT(*) as customers,
    AVG(Income) as avg_income,
    AVG(Total_Spend) as avg_spend,
    AVG(Response)*100 as response_rate
FROM customers
""")

# Tabs for better organization
tab1, tab2, tab3, tab4 = st.tabs(["KPIs", "Charts", "Segmentation", "Data"])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Customers", int(kpi['customers'][0]))
    col2.metric("Avg Income", f"{int(kpi['avg_income'][0]):,}")
    col3.metric("Avg Spend", f"{int(kpi['avg_spend'][0]):,}")
    col4.metric("Response Rate", f"{kpi['response_rate'][0]:.2f}%")

# Sidebar filters
st.sidebar.header("Filters")
countries = run_query("SELECT DISTINCT Country FROM customers")
maritals = run_query("SELECT DISTINCT Marital_Status FROM customers")
educations = run_query("SELECT DISTINCT Education FROM customers")

country = st.sidebar.selectbox("Select Country", countries['Country'])
marital = st.sidebar.multiselect("Select Marital Status", maritals['Marital_Status'])
education = st.sidebar.multiselect("Select Education", educations['Education'])

# Advanced filters in expander
with st.sidebar.expander("Advanced Filters"):
    age_range = st.slider("Age Range", 18, 80, (25, 60))
    income_range = st.slider("Income Range", 0, 200000, (20000, 80000))

# Dataframe based on filters
query = f"SELECT * FROM customers WHERE Country='{country}'"
if marital:
    query += f" AND Marital_Status IN ({','.join([repr(m) for m in marital])})"
if education:
    query += f" AND Education IN ({','.join([repr(e) for e in education])})"

df = run_query(query)
df = df[(df['Age'] >= age_range[0]) & (df['Age'] <= age_range[1])]
df = df[(df['Income'] >= income_range[0]) & (df['Income'] <= income_range[1])]

with tab2:
    # Chart toggles
    show_income = st.checkbox("Show Income Distribution", True)
    show_spend_response = st.checkbox("Show Spending vs Response", True)
    show_channel = st.checkbox("Show Channel Usage", True)

    if show_income:
        fig = px.histogram(df, x="Income", title="Income Distribution", color_discrete_sequence=["#636EFA"])
        st.plotly_chart(fig, use_container_width=True)

    if show_spend_response:
        fig = px.box(df, x="Response", y="Total_Spend", title="Spending vs Response", color="Response")
        st.plotly_chart(fig, use_container_width=True)

    if show_channel:
        channel = df[['NumWebPurchases','NumStorePurchases','NumCatalogPurchases']].mean().reset_index()
        channel.columns = ['Channel','Avg']
        fig = px.bar(channel, x='Channel', y='Avg', color='Channel', title="Channel Usage")
        st.plotly_chart(fig, use_container_width=True)
        
# ---------- NEW CHARTS START HERE ----------

    show_age_response = st.checkbox("Show Age vs Response", True)
    show_education_spend = st.checkbox("Show Education vs Avg Spend", True)
    show_country_response = st.checkbox("Show Response Rate by Country", True)
    show_marital_pie = st.checkbox("Show Marital Status Distribution", True)
    show_children_spend = st.checkbox("Show Children vs Avg Spend", True)
    show_tenure_spend = st.checkbox("Show Customer Tenure vs Spend", True)

    if show_age_response:
        fig = px.box(df, x="Response", y="Age", title="Age vs Response", color="Response")
        st.plotly_chart(fig, use_container_width=True)

    if show_education_spend:
        edu_spend = df.groupby('Education')['Total_Spend'].mean().reset_index()
        fig = px.bar(edu_spend, x='Education', y='Total_Spend', color='Education',
                     title="Average Spend by Education Level")
        st.plotly_chart(fig, use_container_width=True)

    if show_country_response:
        country_resp = df.groupby('Country')['Response'].mean().reset_index()
        country_resp['Response'] = country_resp['Response'] * 100
        fig = px.bar(country_resp, x='Country', y='Response', color='Country',
                     title="Response Rate (%) by Country")
        st.plotly_chart(fig, use_container_width=True)

    if show_marital_pie:
        marital_counts = df['Marital_Status'].value_counts().reset_index()
        marital_counts.columns = ['Marital_Status', 'Count']
        fig = px.pie(marital_counts, names='Marital_Status', values='Count',
                     title="Marital Status Distribution")
        st.plotly_chart(fig, use_container_width=True)

    if show_children_spend:
        children_spend = df.groupby('Children')['Total_Spend'].mean().reset_index()
        fig = px.bar(children_spend, x='Children', y='Total_Spend', color='Children',
                     title="Average Spend by Number of Children")
        st.plotly_chart(fig, use_container_width=True)

    if show_tenure_spend:
        fig = px.scatter(df, x="Customer_Tenure", y="Total_Spend", color="Response",
                          title="Customer Tenure vs Total Spend")
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    show_segment = st.checkbox("Show Customer Segmentation", True)
    if show_segment:
        df['Segment'] = df['Total_Spend'].apply(
            lambda x: "High Value" if x > df['Total_Spend'].quantile(0.75) else "Regular"
        )
        seg = df.groupby('Segment')['Total_Spend'].mean().reset_index()
        fig = px.bar(seg, x='Segment', y='Total_Spend', color='Segment', title="Customer Segmentation")
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.dataframe(df.head(50))
    st.download_button("Download Filtered Data", df.to_csv(index=False), "filtered_data.csv")
    st.data_editor(df.head(20))   # modern interactive editor
