import streamlit as st
import pandas as pd

st.set_page_config(page_title="Track Your Print Job")

st.title("Track Your Print Job")

# --- Get job_id from URL ---
job_id = st.query_params.get("job_id", [""])[0]

if not job_id:
    st.error("No Job ID found in the link. Please scan your QR code or open the exact link provided.")
    st.stop()

# --- Load jobs.csv ---
try:
    df = pd.read_csv("jobs.csv")
except FileNotFoundError:
    st.error("jobs.csv not found on server.")
    st.stop()

# --- Find the job ---
job = df[df["Job ID"] == job_id]

if job.empty:
    st.error("Job not found. Please contact Microcadd staff.")
    st.stop()

# --- Display Job ---
row = job.iloc[0]

st.success("Job Found!")

st.subheader("Job Details")
st.write("*Job ID:*", row["Job ID"])
st.write("*Client Name:*", row["Client Name"])
st.write("*File Name:*", row["File Name"])
st.write("*Status:*", row["Status"])