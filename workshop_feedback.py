import streamlit as st
import pandas as pd
from datetime import datetime
import os
from streamlit_gsheets import GSheetsConnection

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Workshop Feedback", page_icon="⭐", layout="centered")

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
    /* Overall Background and Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    
    .stApp {
        background-color: #030a05;
        font-family: 'Inter', sans-serif;
    }

    /* Vibrant Headers - Ben 10 Green */
    h1, h2, h3 { 
        color: #00ff00 !important; 
        text-shadow: 0 0 10px rgba(0, 255, 0, 0.5);
        font-weight: 800 !important;
    }
    
    /* Center the main title */
    .stHeadingContainer h1 {
        text-align: center;
    }

    /* Form Labels & General Text Visibility */
    label, [data-testid="stWidgetLabel"], [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] strong {
        color: #ffffff !important;
        font-size: 1.1rem !important;
        opacity: 1 !important;
    }
    
    /* Specific styling for rating question labels */
    .rating-label {
        margin-top: 15px !important;
        margin-bottom: 5px !important;
        display: block;
    }

    /* Input Field Styling */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #0f1c11 !important;
        color: #ffffff !important;
        border: 1px solid #00ff00 !important;
    }

    /* Card-like containers for sections */
    .section-container {
        background: rgba(15, 28, 17, 0.6);
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #1a3a1f;
        margin-bottom: 25px;
    }

    /* Button Styling */
    .stButton>button {
        background: linear-gradient(135deg, #00ff00 0%, #008000 100%) !important;
        color: black !important;
        border: none !important;
        font-weight: bold !important;
        font-size: 1.2rem !important;
        padding: 10px 20px !important;
        border-radius: 8px !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 0 15px rgba(0, 255, 0, 0.6);
    }
</style>
""", unsafe_allow_html=True)

# ---------------- POSTER IMAGE ----------------
if os.path.exists("workshop_poster.jpg"):
    st.image("workshop_poster.jpg", use_column_width="always")
else:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 40px; border-radius: 15px; border: 1px solid #334155; text-align: center; margin-bottom: 25px;">
        <h1 style="margin:0; font-size: 40px;">Workshop Feedback</h1>
        <p style="color: #94a3b8; font-size: 18px;">Web App Development with Streamlit</p>
    </div>
    """, unsafe_allow_html=True)

st.title("⭐ Feedback Form")
st.markdown("---")

# ---------------- STAR RATING FUNCTION ----------------
def star_rating(label, key):
    st.markdown(f'<p class="rating-label"><strong>{label}</strong></p>', unsafe_allow_html=True)
    if key not in st.session_state: st.session_state[key] = 0
    cols = st.columns(5)
    for i in range(5):
        is_filled = i < st.session_state[key]
        star_icon = "★" if is_filled else "☆"
        # We use a button for interactivity. The style will be handled by general button CSS but we can refine it.
        if cols[i].button(star_icon, key=f"btn_{key}_{i}", use_container_width=True):
            st.session_state[key] = i + 1
            st.rerun()
    return st.session_state[key]

# ---------------- INPUTS ----------------
st.markdown('<div class="section-container">', unsafe_allow_html=True)
st.write("### 👤 Personal Details")
name = st.text_input("Full Name", placeholder="e.g. Ben Tennyson")
dept = st.text_input("Department", placeholder="e.g. Computer Science")
college = st.text_input("College", placeholder="e.g. Omnitrix University")
email = st.text_input("Email ID", placeholder="ben@example.com")
contact = st.text_input("Contact Number", placeholder="10-digit mobile number")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="section-container">', unsafe_allow_html=True)
st.write("### ⭐ Rate the Sessions")
q1 = star_rating("1. Content Quality", "q1")
q2 = star_rating("2. Practical Session", "q2")
q3 = star_rating("3. Mentor's Explanation", "q3")
q4 = star_rating("4. Overall experience", "q4")
suggestions = st.text_area("Any suggestions for improvement?", placeholder="Your feedback matters...")
st.markdown('</div>', unsafe_allow_html=True)

# ---------------- SUBMIT ----------------
if st.button("🚀 Submit Feedback", type="primary", use_container_width=True):
    if not name or not contact or q1==0:
        st.error("Please fill Name and Ratings!")
    else:
        try:
            # Prepare new data
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            data = {
                "Date": timestamp,
                "Name": name, "Dept": dept, "College": college,
                "Contact": contact, "Email": email,
                "Q1": q1, "Q2": q2, "Q3": q3, "Q4": q4, "Suggestions": suggestions
            }
            new_row = pd.DataFrame([data])
            
            # --- Try Google Sheets first ---
            try:
                conn = st.connection("gsheets", type=GSheetsConnection)
                existing_data = conn.read(ttl=0)
                updated_df = pd.concat([existing_data, new_row], ignore_index=True)
                conn.update(data=updated_df)
                save_message = "Feedback saved to Cloud!"
            except Exception as cloud_error:
                # --- Fallback to Local Excel ---
                excel_file = "Workshop_Feedback.xlsx"
                if os.path.exists(excel_file):
                    existing_data = pd.read_excel(excel_file)
                    updated_df = pd.concat([existing_data, new_row], ignore_index=True)
                else:
                    updated_df = new_row
                updated_df.to_excel(excel_file, index=False)
                save_message = "Feedback saved locally (Google Sheets connection failed)."
            
            st.success(f"✅ {save_message}")
            st.balloons()
        except Exception as e:
            st.error(f"❌ Error saving feedback: {e}")

# ---------------- END ----------------

