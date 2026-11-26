
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Healthcare ER Dashboard",
    page_icon="🏥",
    layout="wide"
)

@st.cache_data
def load_data():
    df = pd.read_csv("data/er_cleaned.csv")
    df["admission_date"] = pd.to_datetime(
        df["admission_date"], errors="coerce"
    )
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    df["wait_time"] = pd.to_numeric(df["wait_time"], errors="coerce")
    df["satisfaction"] = pd.to_numeric(
        df["satisfaction"], errors="coerce"
    )
    return df

df = load_data()

st.title("🏥 Healthcare ER Analytics Dashboard")
st.caption("Emergency Room Patient & Hospital Performance Analysis")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

departments = sorted(df["department"].dropna().unique())
selected_departments = st.sidebar.multiselect(
    "Select Department",
    departments,
    default=departments
)

genders = sorted(df["gender"].dropna().unique())
selected_genders = st.sidebar.multiselect(
    "Select Gender",
    genders,
    default=genders
)

filtered = df[
    df["department"].isin(selected_departments) &
    df["gender"].isin(selected_genders)
].copy()

# Normalize admitted values
admitted_flag = (
    filtered["admitted"].astype(str).str.strip().str.lower()
    .isin(["true", "1", "yes"])
)

total = len(filtered)
admitted = int(admitted_flag.sum())
avg_wait = filtered["wait_time"].mean()
avg_satisfaction = filtered["satisfaction"].mean()
long_wait = int((filtered["wait_time"] > 45).sum())

# KPI cards
st.subheader("Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Patients", f"{total:,}")
c2.metric("Admitted Patients", f"{admitted:,}")
c3.metric("Average Wait Time", f"{avg_wait:.2f} min" if pd.notna(avg_wait) else "N/A")
c4.metric("Average Satisfaction", f"{avg_satisfaction:.2f}" if pd.notna(avg_satisfaction) else "N/A")

c5, c6 = st.columns(2)
c5.metric("Admission Rate", f"{admitted / total * 100:.2f}%" if total else "0%")
c6.metric("Long Wait Patients (>45 min)", f"{long_wait:,}")

st.divider()

# Department analysis
left, right = st.columns(2)

with left:
    st.subheader("Patients by Department")
    dept_data = (
        filtered.groupby("department")
        .size()
        .reset_index(name="Patients")
        .sort_values("Patients", ascending=False)
    )
    fig = px.bar(
        dept_data, x="department", y="Patients",
        color="Patients", title="Department-wise Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Gender Distribution")
    gender_data = filtered["gender"].value_counts().reset_index()
    gender_data.columns = ["Gender", "Patients"]
    fig = px.pie(
        gender_data, names="Gender", values="Patients",
        hole=0.45, title="Patients by Gender"
    )
    st.plotly_chart(fig, use_container_width=True)

# Age group analysis
st.subheader("Age Group Analysis")
filtered["age_group"] = pd.cut(
    filtered["age"],
    bins=[0, 18, 35, 50, 65, 120],
    labels=["0-18", "19-35", "36-50", "51-65", "65+"]
)
age_data = (
    filtered["age_group"].value_counts()
    .sort_index().reset_index()
)
age_data.columns = ["Age Group", "Patients"]

fig = px.bar(
    age_data, x="Age Group", y="Patients",
    color="Age Group", title="Patient Distribution by Age"
)
st.plotly_chart(fig, use_container_width=True)

# Monthly admissions
st.subheader("Monthly Patient Trend")
monthly = filtered.dropna(subset=["admission_date"]).copy()
monthly["Month"] = monthly["admission_date"].dt.to_period("M").astype(str)
monthly_data = (
    monthly.groupby("Month").size()
    .reset_index(name="Patients")
)
fig = px.line(
    monthly_data, x="Month", y="Patients",
    markers=True, title="Monthly ER Patient Visits"
)
st.plotly_chart(fig, use_container_width=True)

# Waiting time
st.subheader("Waiting Time Analysis")
wait_data = pd.DataFrame({
    "Waiting Category": ["45 minutes or less", "More than 45 minutes"],
    "Patients": [
        total - long_wait,
        long_wait
    ]
})
fig = px.pie(
    wait_data, names="Waiting Category", values="Patients",
    hole=0.45, title="Waiting Time Categories"
)
st.plotly_chart(fig, use_container_width=True)

# Raw data
with st.expander("View Patient Data"):
    st.dataframe(filtered, use_container_width=True)

# Download filtered data
st.download_button(
    "Download Filtered CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="healthcare_filtered_data.csv",
    mime="text/csv"
)

