import streamlit as st
import requests

st.set_page_config(page_title="AI Anti-Cheat", layout="centered")

st.title("🛡️ AI Anti-Cheat Detector")
st.write("Input player telemetry to check for aimbot behavior.")

# UI Components
jerk = st.slider("Mouse Jerk Score", 0, 100, 15)
snap = st.slider("Angle Snaps", 0, 30, 1)
acc = st.slider("Accuracy Rate", 0.0, 1.0, 0.35)
react = st.number_input("Reaction Time (ms)", value=250)

if st.button("Analyze Player"):
    # Send request to your local FastAPI server
    payload = {"jerk": jerk, "snap": snap, "acc": acc, "react": react}
    response = requests.post("http://127.0.0.1:8000/predict", json=payload)
    
    if response.status_code == 200:
        result = response.json()
        if result['is_aimbot'] == 1:
            st.error(f"RESULT: {result['label']}")
        else:
            st.success(f"RESULT: {result['label']}")
    else:
        st.error("API Error. Is the FastAPI server running?")