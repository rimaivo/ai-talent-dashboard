# ======================================================
# AI Talent Dashboard - Streamlit
# ======================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from math import pi

# ======================================================
# Simulasi Data (Dummy) - bisa diganti dengan SQL query asli
# ======================================================
def load_dummy_data():
    employees = [
        {"employee_id":"EMP1001","name":"Alice","directorate_id":"DIR001","position_id":"POS001","grade_id":"G01"},
        {"employee_id":"EMP1002","name":"Bob","directorate_id":"DIR002","position_id":"POS002","grade_id":"G02"},
        {"employee_id":"EMP1003","name":"Charlie","directorate_id":"DIR003","position_id":"POS003","grade_id":"G03"},
        {"employee_id":"EMP1004","name":"Diana","directorate_id":"DIR004","position_id":"POS004","grade_id":"G04"},
        {"employee_id":"EMP1005","name":"Evan","directorate_id":"DIR005","position_id":"POS005","grade_id":"G05"}
    ]
    
    tgv_tv_scores = []
    tgv_names = ["Cognitive","Personality"]
    tv_names = {
        "Cognitive":["IQ","GTQ","Pauli"],
        "Personality":["Faxtor","TIKI"]
    }
    
    np.random.seed(42)
    for emp in employees:
        for tgv in tgv_names:
            for tv in tv_names[tgv]:
                score = np.random.randint(50, 130) if tgv=="Cognitive" else np.random.randint(5, 15)
                tgv_tv_scores.append({
                    "employee_id": emp["employee_id"],
                    "tgv_name": tgv,
                    "tv_name": tv,
                    "user_score": score,
                    "baseline_score": score * np.random.uniform(0.9, 1.1)
                })
    
    df_scores = pd.DataFrame(tgv_tv_scores)
    # Hitung tv_match_rate sederhana
    df_scores["tv_match_rate"] = df_scores["user_score"] / df_scores["baseline_score"] * 100
    # Hitung tgv_match_rate
    df_scores["tgv_match_rate"] = df_scores.groupby(["employee_id","tgv_name"])["tv_match_rate"].transform("mean")
    # Hitung final_match_rate per employee
    df_scores["final_match_rate"] = df_scores.groupby("employee_id")["tgv_match_rate"].transform("mean")
    
    df_employees = pd.DataFrame(employees)
    df = pd.merge(df_scores, df_employees, on="employee_id", how="left")
    return df

# ======================================================
# Fungsi Generate AI Job Profile (Dummy)
# ======================================================
def generate_job_profile(role_name, job_level, role_purpose):
    # Kalau mau pakai OpenAI asli, tinggal ganti dengan API key dan client
    profile = f"""
Job Requirements:
- SQL, Python/R, BI Tools (Power BI/Tableau)
- Data modeling & visualization
- Analytical thinking & bias-aware judgement

Job Description:
- Memahami kebutuhan bisnis, buat analisis data, dashboard & insights
- Menyampaikan hasil analisis dengan jelas dan actionable

Key Competencies:
- SQL, Pandas/Numpy, Streamlit, Tableau/Power BI, Git, DBT (nice), Airflow (nice)
- Communication in English & Bahasa
"""
    return profile

# ======================================================
# Fungsi Radar Chart Interaktif
# ======================================================
def plot_radar(df, employee_id):
    subset = df[df["employee_id"]==employee_id]
    categories = list(subset["tgv_name"].unique())
    N = len(categories)
    
    values = subset.groupby("tgv_name")["tgv_match_rate"].mean().values
    values = np.append(values, values[0])
    
    angles = [n / float(N) * 2 * pi for n in range(N)]
    angles += angles[:1]
    
    plt.figure(figsize=(6,6))
    ax = plt.subplot(111, polar=True)
    plt.xticks(angles[:-1], categories)
    ax.plot(angles, values, linewidth=2, linestyle='solid', label=employee_id)
    ax.fill(angles, values, alpha=0.25)
    plt.title(f"TGV Match Radar - {employee_id}")
    plt.legend(loc='upper right')
    st.pyplot(plt)

# ======================================================
# Streamlit Interface
# ======================================================
st.title("AI Talent Dashboard")

# -------------------------
# Input User
# -------------------------
role_name = st.text_input("Role Name", value="Data Analyst")
job_level = st.text_input("Job Level", value="Middle")
role_purpose = st.text_input("Role Purpose", value="Analyze business data & generate insights")
benchmark_ids = st.text_input("Selected Benchmark Employee IDs (comma separated)", value="EMP1001,EMP1002")

if st.button("Submit"):
    # -------------------------
    # Tampilkan Input
    # -------------------------
    st.subheader("Input Summary")
    st.write("Role Name:", role_name)
    st.write("Job Level:", job_level)
    st.write("Role Purpose:", role_purpose)
    benchmark_ids_list = [x.strip() for x in benchmark_ids.split(",")]
    st.write("Benchmark Employee IDs:", benchmark_ids_list)
    
    # -------------------------
    # Generate AI Job Profile
    # -------------------------
    st.subheader("AI-Generated Job Profile")
    profile = generate_job_profile(role_name, job_level, role_purpose)
    st.text(profile)
    
    # -------------------------
    # Load Data
    # -------------------------
    df = load_dummy_data()
    
    # -------------------------
    # Ranked Talent List
    # -------------------------
    st.subheader("Ranked Talent List")
    st.dataframe(df[["employee_id","name","final_match_rate","tgv_name","tv_name","user_score","baseline_score","tv_match_rate"]]
                 .sort_values("final_match_rate", ascending=False))
    
    # -------------------------
    # Histogram Match Rate
    # -------------------------
    st.subheader("Match Rate Distribution")
    plt.figure(figsize=(8,4))
    sns.histplot(df["final_match_rate"], bins=10, kde=True)
    plt.xlabel("Final Match Rate (%)")
    plt.ylabel("Count")
    st.pyplot(plt)
    
    # -------------------------
    # Heatmap TGV vs Candidate
    # -------------------------
    st.subheader("TGV vs Candidate Heatmap")
    pivot = df.pivot_table(index="employee_id", columns="tgv_name", values="tv_match_rate")
    plt.figure(figsize=(10,6))
    sns.heatmap(pivot, annot=True, cmap="YlGnBu")
    st.pyplot(plt)
    
    # -------------------------
    # Radar Chart per Employee
    # -------------------------
    st.subheader("Radar Chart - TGV Match per Employee")
    selected_emp = st.selectbox("Select Employee for Radar Chart", df["employee_id"].unique())
    plot_radar(df, selected_emp)
