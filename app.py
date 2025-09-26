import streamlit as st
import pandas as pd
from datetime import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from io import BytesIO

# --- Google Sheets setup ---
SCOPE = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

# Your JSON file
CREDS_FILE = "/Users/ryanonell/Documents/Iris App/streamlitpatientapp-d9c5bd2cc968.json"

# Your Google Sheet name
SHEET_NAME = "PatientPayments"

# Connect to Google Sheets
creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, SCOPE)
client = gspread.authorize(creds)
sheet = client.open(SHEET_NAME).sheet1

# Load existing data
data = sheet.get_all_records()
df = pd.DataFrame(data)

st.title("🧾 Patient Payment Tracker (Persistent)")

# --- Input fields ---
name = st.text_input("Patient Name")
amount = st.number_input("Amount Paid (₱)", min_value=0.0, format="%.2f")
date_input = st.date_input("Payment Date", value=datetime.today())
notes = st.text_area("Notes (optional)")

# --- Add Payment ---
if st.button("Add Payment"):
    if name and amount > 0:
        date_today = date_input.strftime("%Y-%m-%d")
        new_entry = [name, amount, date_today, notes]

        # Append to Google Sheet
        sheet.append_row(new_entry)

        st.success(f"Added {name} - ₱{amount:.2f} on {date_today}")
        
        # Update dataframe to show immediately
        df = pd.concat([df, pd.DataFrame([{"Name": name, "Amount": amount, "Date": date_today, "Notes": notes}])], ignore_index=True)
    else:
        st.error("Please enter both patient name and amount.")

# --- Display patients ---
if not df.empty:
    st.subheader("📋 Patient List")
    st.dataframe(df)
    total = df["Amount"].sum()
    st.subheader(f"💰 Total Collected: ₱{total:.2f}")

    # --- Download CSV button ---
    csv_buffer = BytesIO()
    df.to_csv(csv_buffer, index=False)
    csv_bytes = csv_buffer.getvalue()
    
    st.download_button(
        label="⬇️ Download CSV",
        data=csv_bytes,
        file_name="patient_payments.csv",
        mime="text/csv"
    )
