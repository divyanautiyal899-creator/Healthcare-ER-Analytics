
import pandas as pd

df = pd.read_csv("data/er_cleaned.csv")

# 1. Total Patients
total_patients = len(df)

# 2. Average Wait Time
average_wait = round(df["wait_time"].mean(), 2)

# 3. Admitted Patients
admitted = len(df[df["admitted"] == True])

# 4. Admission Rate
admission_rate = admitted / total_patients if total_patients else 0

# 5. Average Satisfaction
average_satisfaction = round(df["satisfaction"].mean(), 2)

# 6. Long Wait Patients
long_wait = len(df[df["wait_time"] > 45])

# 7. Long Wait %
long_wait_percentage = long_wait / total_patients if total_patients else 0

# 8. Weekday No
df["admission_date"] = pd.to_datetime(df["admission_date"])
df["weekday_no"] = df["admission_date"].dt.weekday + 1

# Display Results
print("\n===== HEALTHCARE DAX MEASURES =====")
print("Total Patients:", total_patients)
print("Average Wait Time:", average_wait)
print("Admitted Patients:", admitted)
print("Admission Rate:", round(admission_rate * 100, 2), "%")
print("Average Satisfaction:", average_satisfaction)
print("Long Wait Patients:", long_wait)
print("Long Wait %:", round(long_wait_percentage * 100, 2), "%")

print("\nTotal Rows Processed:", len(df))
print("\nWeekday Number Sample:")
print(df[["admission_date", "weekday_no"]].head())
