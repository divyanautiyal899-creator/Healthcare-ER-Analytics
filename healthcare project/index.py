import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
os.makedirs("figures", exist_ok=True)

# Load the dataset
df = pd.read_csv("data/hospital_er_data.csv")

print("Shape of dataset:", df.shape)
print(df.head())
df.info()
print(df.describe(include="all"))

# Standardise column names
df.columns = (df.columns.str.strip().str.lower().str.replace(" ", "_"))

rename_map = {
    "patient_id": "patient_id",
    "patient_admission_date": "admission_date",
    "patient_first_inital": "first_initial",
    "patient_last_name": "last_name",
    "patient_gender": "gender",
    "patient_age": "age",
    "patient_race": "race",
    "department_referral": "department",
    "patient_admission_flag": "admitted",
    "patient_satisfaction_score": "satisfaction",
    "patient_waittime": "wait_time",
}
df = df.rename(columns=rename_map)

# Missing values and duplicates
print(df.isnull().sum())
print("Duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates()

# Blank department means no referral
df["department"] = df["department"].fillna("No Referral")

# Clean text columns
for col in ["gender", "race", "department"]:
    df[col] = df[col].astype(str).str.strip().str.title()

# Correct data types
df["admission_date"] = pd.to_datetime(df["admission_date"],
                                      dayfirst=True, errors="coerce")
df["age"] = pd.to_numeric(df["age"], errors="coerce")
df["wait_time"] = pd.to_numeric(df["wait_time"], errors="coerce")
df["satisfaction"] = pd.to_numeric(df["satisfaction"], errors="coerce")
df["admitted"] = (df["admitted"].astype(str).str.upper()
                  .map({"TRUE": True, "FALSE": False}))

# Remove rows where important fields are missing
df = df.dropna(subset=["admission_date", "age", "wait_time"])
print("Shape after cleaning:", df.shape)

df["month"] = df["admission_date"].dt.month_name()
df["weekday"] = df["admission_date"].dt.day_name()
df["hour"] = df["admission_date"].dt.hour

df["age_group"] = pd.cut(df["age"],
                         bins=[-1, 12, 19, 59, 120],
                         labels=["Child (0-12)", "Teen (13-19)",
                                 "Adult (20-59)", "Senior (60+)"])

df["wait_category"] = np.select(
    [df["wait_time"] <= 30, df["wait_time"] <= 45],
    ["Short", "Medium"],
    default="Long")

df["long_wait"] = np.where(df["wait_time"] > 45, 1, 0)

# Save cleaned files
df.to_csv("data/er_cleaned.csv", index=False)
sql_cols = ["patient_id", "admission_date", "first_initial", "last_name",
            "gender", "age", "race", "department", "admitted",
            "satisfaction", "wait_time"]
sql_df = df[sql_cols].copy()
sql_df["admitted"] = sql_df["admitted"].astype(int)
sql_df.to_csv("data/er_for_sql.csv", index=False)

total_patients = len(df)
avg_wait = df["wait_time"].mean()
median_wait = df["wait_time"].median()
std_wait = df["wait_time"].std()
p90_wait = np.percentile(df["wait_time"], 90)
admission_rate = df["admitted"].mean() * 100
avg_sat = df["satisfaction"].mean()
long_wait_pct = df["long_wait"].mean() * 100

print("Total patients      :", total_patients)
print("Average wait (min)  :", round(avg_wait, 2))
print("Median wait (min)   :", median_wait)
print("Std. deviation      :", round(std_wait, 2))
print("90th percentile wait:", p90_wait)
print("Admission rate (%)  :", round(admission_rate, 2))
print("Average satisfaction:", round(avg_sat, 2))
print("Long wait (%)       :", round(long_wait_pct, 2))

print(df["gender"].value_counts())
print(df["age_group"].value_counts())
print(df["department"].value_counts())

dept_summary = (df.groupby("department")
                .agg(patients=("patient_id", "count"),
                     avg_wait=("wait_time", "mean"),
                     admission_rate=("admitted", "mean"),
                     avg_satisfaction=("satisfaction", "mean"))
                .round(2)
                .sort_values("patients", ascending=False))
print(dept_summary)

age_summary = (df.groupby("age_group", observed=True)["wait_time"]
               .agg(["count", "mean", "median"]).round(2))
print(age_summary)

day_order = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]
weekday_counts = df["weekday"].value_counts().reindex(day_order)
print(weekday_counts)

# Chart 1: Patients by weekday
plt.figure(figsize=(8, 5))
sns.barplot(x=weekday_counts.index, y=weekday_counts.values,
            color="steelblue")
plt.title("Number of Patients by Weekday")
plt.xlabel("Weekday"); plt.ylabel("Patients")
plt.xticks(rotation=30); plt.tight_layout()
plt.savefig("figures/01_patients_by_weekday.png", dpi=150)
plt.show()

# Chart 2: Patients by hour of day
hourly = df.groupby("hour").size()
plt.figure(figsize=(8, 5))
plt.plot(hourly.index, hourly.values, marker="o", color="darkred")
plt.title("Patient Arrivals by Hour of Day")
plt.xlabel("Hour (0-23)"); plt.ylabel("Patients")
plt.xticks(range(0, 24)); plt.grid(True)
plt.tight_layout()
plt.savefig("figures/02_patients_by_hour.png", dpi=150)
plt.show()

# Chart 3: Gender distribution
gender_counts = df["gender"].value_counts()
plt.figure(figsize=(6, 6))
plt.pie(gender_counts.values, labels=gender_counts.index,
        autopct="%1.1f%%", startangle=90)
plt.title("Gender Distribution of Patients")
plt.savefig("figures/03_gender_distribution.png", dpi=150)
plt.show()

# Chart 4: Distribution of waiting time
plt.figure(figsize=(8, 5))
sns.histplot(df["wait_time"], bins=20, kde=True, color="teal")
plt.axvline(avg_wait, color="red", linestyle="--", label="Average")
plt.title("Distribution of Waiting Time")
plt.xlabel("Waiting time (minutes)"); plt.legend()
plt.tight_layout()
plt.savefig("figures/04_wait_distribution.png", dpi=150)
plt.show()

# Chart 5: Average wait time by department
plt.figure(figsize=(9, 5))
order = dept_summary.sort_values("avg_wait", ascending=False).index
sns.barplot(data=df, y="department", x="wait_time",
            order=order, errorbar=None, color="orange")
plt.title("Average Waiting Time by Department")
plt.xlabel("Average wait (minutes)"); plt.ylabel("")
plt.tight_layout()
plt.savefig("figures/05_wait_by_department.png", dpi=150)
plt.show()

# Chart 6: Waiting time by age group (box plot)
plt.figure(figsize=(8, 5))
sns.boxplot(data=df, x="age_group", y="wait_time", palette="Set2")
plt.title("Waiting Time by Age Group")
plt.xlabel("Age group"); plt.ylabel("Waiting time (minutes)")
plt.tight_layout()
plt.savefig("figures/06_wait_by_age_group.png", dpi=150)
plt.show()

# Chart 7: Department referrals
plt.figure(figsize=(9, 5))
sns.countplot(data=df, y="department",
              order=df["department"].value_counts().index,
              color="mediumseagreen")
plt.title("Patients by Department Referral")
plt.xlabel("Patients"); plt.ylabel("")
plt.tight_layout()
plt.savefig("figures/07_department_referrals.png", dpi=150)
plt.show()

# Chart 8: Satisfaction score distribution
plt.figure(figsize=(8, 5))
sns.countplot(data=df.dropna(subset=["satisfaction"]),
              x="satisfaction", color="slateblue")
plt.title("Patient Satisfaction Score Distribution")
plt.xlabel("Satisfaction score"); plt.ylabel("Patients")
plt.tight_layout()
plt.savefig("figures/08_satisfaction_distribution.png", dpi=150)
plt.show()

# Chart 9: Heatmap of weekday vs hour
heat = (df.pivot_table(index="weekday", columns="hour",
                       values="patient_id", aggfunc="count")
        .reindex(day_order))
plt.figure(figsize=(12, 5))
sns.heatmap(heat, cmap="YlOrRd", linewidths=0.3)
plt.title("Patient Load: Weekday vs Hour")
plt.tight_layout()
plt.savefig("figures/09_weekday_hour_heatmap.png", dpi=150)
plt.show()

# Chart 10: Correlation heatmap
corr = df[["age", "wait_time", "satisfaction", "hour"]].corr()
plt.figure(figsize=(6, 5))
sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f")
plt.title("Correlation Matrix")
plt.tight_layout()
plt.savefig("figures/10_correlation_matrix.png", dpi=150)
plt.show()
