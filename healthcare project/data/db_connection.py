
import mysql.connector
import pandas as pd

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="healthcare_app",
        password="HealthCare@2026",
        database="healthcare_db"
    )

    print("MySQL Connected Successfully!")

    query = "SELECT * FROM er_for_sql LIMIT 10"

    df = pd.read_sql(query, conn)

    print("\nPatient Data:")
    print(df)

    print("\nData Shape:", df.shape)
    print("\nColumn Names:", df.columns.tolist())

    conn.close()

except mysql.connector.Error as err:
    print("Connection Error:", err)
