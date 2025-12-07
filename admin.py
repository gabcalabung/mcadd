import streamlit as st
import pandas as pd
import qrcode
from io import BytesIO
import os
import uuid
from datetime import datetime

# --------- Config (no need to change except VIEWER_BASE_URL when deployed) ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "jobs.csv")
QR_FOLDER = os.path.join(BASE_DIR, "qrcodes")

# IMPORTANT: change this to your deployed viewer URL after you deploy viewer.py
# Example when deployed to Streamlit Cloud:
# VIEWER_BASE_URL = "https://your-streamlit-username-appname.streamlit.app/viewer"
VIEWER_BASE_URL = "https://YOUR-STREAMLIT-URL/viewer"

os.makedirs(QR_FOLDER, exist_ok=True)

st.set_page_config(page_title="Admin • Print Job Tracker", layout="wide")
st.title("🛠 Admin — Print Job Tracker")

# ----------------- ensure CSV exists and has correct columns -----------------
cols = ["Job ID", "Client Name", "File Name", "Status", "Created At", "QR Path"]
if not os.path.exists(CSV_FILE):
    df = pd.DataFrame(columns=cols)
    df.to_csv(CSV_FILE, index=False)
else:
    df = pd.read_csv(CSV_FILE, dtype=str)

# ----------------- Add new job form -----------------
st.header("➕ Create new job order")
with st.form("create_job", clear_on_submit=True):
    client = st.text_input("Client name")
    file_name = st.text_input("File name / short description")
    initial_status = st.selectbox("Initial status", ["Pending", "Checking Document", "Printing", "Ready for Pick Up", "Completed"])
    create_btn = st.form_submit_button("Create job and generate QR")

if create_btn:
    if not client or not file_name:
        st.error("Client name and File name are required.")
    else:
        # Job ID: use short UUID (unguessable)
        new_id = uuid.uuid4().hex[:8].upper()  # e.g. 'A1B2C3D4'
        created_at = datetime.now().isoformat(sep=" ", timespec="seconds")

        # Build viewer URL (what goes into the QR code)
        viewer_url = f"{VIEWER_BASE_URL}?job={new_id}"

        # Generate QR image
        qr = qrcode.QRCode(box_size=8, border=2)
        qr.add_data(viewer_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        # Save QR image to disk
        qr_path = os.path.join(QR_FOLDER, f"{new_id}.png")
        img.save(qr_path)

        # Prepare row and save to CSV
        new_row = pd.DataFrame([{
            "Job ID": new_id,
            "Client Name": client,
            "File Name": file_name,
            "Status": initial_status,
            "Created At": created_at,
            "QR Path": qr_path
        }])
        df = pd.concat([df, new_row], ignore_index=True)
        df.to_csv(CSV_FILE, index=False)

        # Display results (convert image to bytes for st.image)
        bio = BytesIO()
        img.save(bio, format="PNG")
        st.success(f"Job created — ID: {new_id}")
        st.write("Viewer link (what the client will open):")
        st.code(viewer_url)
        st.write("QR code (download or scan):")
        st.image(bio.getvalue(), width=240)
        st.download_button("Download QR (PNG)", data=bio.getvalue(), file_name=f"qr_{new_id}.png", mime="image/png")

# ----------------- Update / manage jobs -----------------
st.header("📋 Manage existing jobs")

# reload df (in case created above)
df = pd.read_csv(CSV_FILE, dtype=str)

if df.empty:
    st.info("No job orders yet.")
else:
    # show a searchable table and let admin pick job to update
    st.subheader("All jobs")
    st.dataframe(df[cols], use_container_width=True)

    st.subheader("Update status for a job")
    job_ids = df["Job ID"].tolist()
    selected = st.selectbox("Select Job ID", job_ids)
    current_row = df[df["Job ID"] == selected].iloc[0]
    st.write("Client:", current_row["Client Name"])
    st.write("File:", current_row["File Name"])
    st.write("Current status:", current_row["Status"])

    new_status = st.selectbox("Set new status", ["Pending", "Checking Document", "Printing", "Ready for Pick Up", "Completed"], index=["Pending", "Checking Document", "Printing", "Ready for Pick Up", "Completed"].index(current_row["Status"]) if current_row["Status"] in ["Pending", "Checking Document", "Printing", "Ready for Pick Up", "Completed"] else 0)

    if st.button("Save status"):
        df.loc[df["Job ID"] == selected, "Status"] = new_status
        df.to_csv(CSV_FILE, index=False)
        st.success(f"Status for {selected} updated to '{new_status}'")
        st.experimental_rerun()