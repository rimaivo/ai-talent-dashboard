import pandas as pd
import psycopg2

# Konfigurasi koneksi Supabase
conn = psycopg2.connect(
    host="DB_HOST",         # misal: xyz.supabase.co
    port=5432,
    database="DB_NAME",
    user="DB_USER",
    password="DB_PASSWORD"
)

# Query data dari Supabase
query = "SELECT * FROM talent_benchmarks;"
df = pd.read_sql(query, conn)

# Simpan ke CSV supaya gampang dipakai di project lain
df.to_csv("talent_benchmarks.csv", index=False)

print("Data berhasil diambil dan disimpan di talent_benchmarks.csv")
conn.close()
