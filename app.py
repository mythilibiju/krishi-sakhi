import streamlit as st
import datetime
import pandas as pd
import io
import re
import whisper
import os
import sqlite3
from PIL import Image
from io import BytesIO
import random
from datetime import timedelta
from typing import List, Dict, Any

# ---------------------------
# Page Setup
# ---------------------------

st.set_page_config(page_title="Krishi Sakhi", page_icon="🌱", layout="wide")
st.title("Krishi Sakhi") 
st.sidebar.subheader("Account")

# Using in-memory dictionary for demo purposes
if "users" not in st.session_state:
    st.session_state.users = {}  # {username: password}
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = ""

# Tabs for login/signup
login_tab, signup_tab = st.sidebar.tabs(["Login", "Signup"])

with login_tab:
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")
    if st.button("Login"):
        if username in st.session_state.users and st.session_state.users[username] == password:
            st.success(f"Welcome back, {username}!")
            st.session_state.logged_in = True
            st.session_state.current_user = username
        else:
            st.error("Invalid username or password.")

with signup_tab:
    new_user = st.text_input("New Username", key="signup_user")
    new_pass = st.text_input("New Password", type="password", key="signup_pass")
    if st.button("Signup"):
        if new_user and new_pass:
            if new_user in st.session_state.users:
                st.error("Username already exists!")
            else:
                st.session_state.users[new_user] = new_pass
                st.success(f"Account created for {new_user}. You can now login.")
        else:
            st.error("Please fill both fields.")
# --------------------------
# 2️⃣ Sidebar: Language Selection
# --------------------------
st.sidebar.title("Settings")
language = st.sidebar.selectbox(
    "Select Language for Transcription",
    options=["Malayalam", "English", "Hindi"]
)

# Map language to Whisper language codes
language_codes = {
    "Malayalam": "ml",
    "English": "en",
    "Hindi": "hi"
}
selected_lang = language_codes.get(language, "en")

# ---------------------------
# Top-Right Notification Bell with Right-Side Panel
# ---------------------------

# Sample latest district weather (use the same logic as your tab2)
selected_district = "Thiruvananthapuram"  # Replace with actual selection logic if needed
latest_climate = "rain"                    # Replace with actual latest climate

# Determine pesticide alert
if latest_climate.lower() in ["rain", "windy", "thunderstorm"]:
    pesticide_alert = "Avoid pesticide spraying today due to weather conditions."
else:
    pesticide_alert = "Safe to spray pesticides today."

# Session state for bell toggle
if "notif_open" not in st.session_state:
    st.session_state["notif_open"] = False

# Top-right bell
top1, top2 = st.columns([50, 0.1])
with top1:
    st.empty()
with top2:
    if st.button("🔔", key="top_bell"):
        st.session_state["notif_open"] = not st.session_state["notif_open"]

# Show notifications in sidebar if toggled
if st.session_state["notif_open"]:
    with st.sidebar:
        st.markdown("### 🔔 Notifications")
        st.markdown(
            """
            - New scheme: *Kerala Micro Irrigation (Drip/Sprinkler)* deadline **15 Oct 2025**  
            - Weather update: *Rain expected in Thiruvananthapuram today*  
            - {}
            """.format(pesticide_alert)
        )

# ---------------------------
# Tabs Setup
# ---------------------------
tab1, tab2, tab3, tab4, tab5 ,tab6 ,tab7= st.tabs([
    "Crop Calendar", 
    "Weather & Farming", 
    "Government Schemes", 
    "Farmer Suite", 
    "Audio Input" ,
    "Store" ,
    "Pest Detection"
])

# ===========================
# Tab 1: Crop Calendar Assistant
# ===========================
with tab1:
    st.title("Kerala Crop Calendar Assistant")

    # Crop Calendar Data
    crop_data = {
        "Paddy (Virippu)": {
            "sowing_window": "April - May",
            "fertilizer_schedule": [
                {"stage": "Basal", "days_after_sowing": 0, "details": "FYM + NPK 40:20:20 kg/ha"},
                {"stage": "Tillering", "days_after_sowing": 25, "details": "Nitrogen top dressing"},
                {"stage": "Panicle initiation", "days_after_sowing": 45, "details": "Nitrogen + Potassium"}
            ],
            "irrigation": "Maintain 5 cm water till flowering, then moist field",
            "harvest_days": 120
        },
        "Banana": {
            "sowing_window": "All year (avoid waterlogging months)",
            "fertilizer_schedule": [
                {"stage": "Planting", "days_after_sowing": 0, "details": "FYM 10-15 kg/plant"},
                {"stage": "First dose", "days_after_sowing": 45, "details": "NPK mix"},
                {"stage": "Second dose", "days_after_sowing": 90, "details": "NPK mix"}
            ],
            "irrigation": "Weekly in summer, every 10–15 days in monsoon",
            "harvest_days": 330
        }
    }

    # Select crop
    crop = st.selectbox("Select a crop:", list(crop_data.keys()))

    # Input sowing date
    sowing_date = st.date_input("Select sowing date:", datetime.date.today())

    if crop and sowing_date:
        st.subheader(f"Schedule for {crop}")
        st.write(f"*Recommended Sowing Window:* {crop_data[crop]['sowing_window']}")

        # Fertilizer schedule
        st.markdown("### Fertilizer Schedule")
        for task in crop_data[crop]["fertilizer_schedule"]:
            task_date = sowing_date + datetime.timedelta(days=task["days_after_sowing"])
            st.write(f"- *{task['stage']} ({task_date.strftime('%d %b %Y')})* → {task['details']}")

        # Irrigation
        st.markdown("### Irrigation Advice")
        st.info(crop_data[crop]["irrigation"])

        # Harvest
        harvest_date = sowing_date + datetime.timedelta(days=crop_data[crop]["harvest_days"])
        st.markdown("### Harvest")
        st.success(f"Expected harvest around *{harvest_date.strftime('%d %b %Y')}*")

# ===========================
# Tab 2: Weather & Farming
# ===========================
with tab2:
    st.title("Kerala District Weather Alert System")
    st.subheader("Get farming advice based on your district's climate")

    # Embedded sample weather data
    weather_data = [
        {"district": "Thiruvananthapuram", "date": "2025-09-12", "climate": "rain"},
        {"district": "Kollam", "date": "2025-09-12", "climate": "summer"},
        {"district": "Alappuzha", "date": "2025-09-12", "climate": "windy"},
        {"district": "Kottayam", "date": "2025-09-12", "climate": "cloudy"},
        {"district": "Ernakulam", "date": "2025-09-12", "climate": "thunderstorm"},
        {"district": "Thrissur", "date": "2025-09-12", "climate": "normal"},
    ]
    df_weather = pd.DataFrame(weather_data)
    df_weather['date'] = pd.to_datetime(df_weather['date'])

    districts = df_weather['district'].unique()
    selected_district = st.selectbox("Select your district", sorted(districts))

    district_data = df_weather[df_weather['district'] == selected_district]

    if district_data.empty:
        st.warning("No weather data available for this district.")
    else:
        latest_record = district_data.sort_values(by="date", ascending=False).iloc[0]
        climate = latest_record['climate']
        latest_date = latest_record['date'].date()

        st.markdown(f"### Weather in *{selected_district}* : {climate} (as of {latest_date})")
        st.markdown("### Recommendations for Farmers:")

        if climate.lower() == "rain":
            st.error("Rainy conditions expected!")
            st.write("- Do not spray pesticides – they'll wash off.")
            st.write("- Avoid irrigation – rain will water the crops.")
            st.write("- Protect harvested crops from moisture.")
            st.write("- Monitor for fungal growth.")
        elif climate.lower() == "summer":
            st.warning("Hot summer day")
            st.write("- Spray pesticides in early morning or late evening.")
            st.write("- Irrigate crops to prevent water stress.")
            st.write("- Use shade nets for sensitive plants.")
        elif climate.lower() == "windy":
            st.warning("Windy conditions")
            st.write("- Avoid spraying pesticides – wind drift risk.")
            st.write("- Secure greenhouses and plastic covers.")
            st.write("- Risk of crop lodging (falling plants).")
        elif climate.lower() == "cloudy":
            st.info("Cloudy day")
            st.write("- Safe for fieldwork and pesticide spraying.")
            st.write("- Reduce irrigation slightly.")
            st.write("- Monitor sun-loving crops for stress.")
        elif climate.lower() == "thunderstorm":
            st.error("Thunderstorm warning!")
            st.write("- Do not work in open fields.")
            st.write("- Avoid metal tools/equipment during lightning.")
            st.write("- Delay mechanical farming operations.")
        elif climate.lower() == "normal":
            st.success("Normal weather conditions")
            st.write("- Good day for all agricultural activities.")
            st.write("- Spraying and irrigation as usual.")
            st.write("- Ideal for harvesting and transport.")
        else:
            st.info("No specific recommendations.")
            st.write("- Proceed with usual farming practices.")

    st.markdown("---")
    st.caption("Sample Data Embedded in App (no CSV upload needed)")

# ===========================
# Tab 3: Government Schemes
# ===========================
with tab3:
    st.title("Government Schemes")

    st.caption("Filter by state, category, beneficiary, deadline, and more.")

    # Example dataset
    EXAMPLE_SCHEMES: List[Dict[str, Any]] = [
        {
            "scheme_name": "PM-KISAN (Income Support)",
            "authority": "Central",
            "department": "MoA&FW",
            "state": "All India",
            "category": "Income Support",
            "beneficiary": "Small & Marginal Farmers",
            "eligibility": "Valid landholding records; exclusions per guidelines",
            "subsidy_pct": 0,
            "max_amount": 6000,
            "deadline": "",
            "status_note": "Ongoing (installments)",
            "application_link": "https://pmkisan.gov.in/",
            "district": "",
            "crop_focus": "All",
        },
        {
            "scheme_name": "Kerala: Micro Irrigation (Drip/Sprinkler)",
            "authority": "State",
            "department": "DoA Kerala",
            "state": "Kerala",
            "category": "Irrigation",
            "beneficiary": "Small & Marginal Farmers",
            "eligibility": "Land records; approved layout; vendor empanelment",
            "subsidy_pct": 55,
            "max_amount": 200000,
            "deadline": "2025-10-15",
            "status_note": "Priority for water-stressed areas",
            "application_link": "https://pmksy.gov.in/microirrigation",
            "district": "All",
            "crop_focus": "Horticulture, plantation",
        },
    ]

    REQUIRED_COLS = [
        "scheme_name","authority","department","state","category","beneficiary","eligibility",
        "subsidy_pct","max_amount","deadline","status_note","application_link","district","crop_focus"
    ]

    def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df.rename(columns=lambda c: str(c).strip().lower(), inplace=True)
        return df

    def _ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        for col in REQUIRED_COLS:
            if col not in df.columns:
                df[col] = ""
        return df

    def _parse_deadlines_and_status(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        if "deadline" in df.columns:
            df["deadline"] = pd.to_datetime(df["deadline"], errors="coerce")
        today = pd.Timestamp.today().normalize()
        def _status(row):
            d = row.get("deadline")
            if pd.isna(d):
                return "Ongoing"
            return "Open" if d >= today else "Closed"
        df["status"] = df.apply(_status, axis=1)
        df["days_left"] = (df["deadline"] - today).dt.days
        return df

    def load_dataframe(uploaded_bytes: bytes | None) -> pd.DataFrame:
        if uploaded_bytes:
            df = pd.read_csv(io.BytesIO(uploaded_bytes))
            df = _normalize_columns(df)
            df = _ensure_columns(df)
            df = _parse_deadlines_and_status(df)
            return df
        df = pd.DataFrame(EXAMPLE_SCHEMES)
        df = _normalize_columns(df)
        df = _ensure_columns(df)
        df = _parse_deadlines_and_status(df)
        return df

    def money(x) -> str:
        try:
            x = float(x)
        except Exception:
            return "-"
        return f"₹{x:,.0f}" if x > 0 else "-"

    # Upload CSV inside tab
    st.subheader("Load schemes")
    up = st.file_uploader("Upload CSV (optional)", type=["csv"])
    df = load_dataframe(up.read() if up else None)

    # Header + metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total", len(df))
    c2.metric("Open", int((df["status"] == "Open").sum()))
    c3.metric("Ongoing", int((df["status"] == "Ongoing").sum()))
    c4.metric("Closed", int((df["status"] == "Closed").sum()))

    # Filters
    with st.expander("Filters", expanded=True):
        colA, colB, colC = st.columns([2, 2, 2])
        with colA:
            q = st.text_input("Search (name/eligibility/department/category)", "")
            state_opts = sorted([str(s).title() for s in df["state"].dropna().unique().tolist() if s != ""])
            default_states = ["Kerala"] if "Kerala" in state_opts else []
            states = st.multiselect("State", state_opts, default=default_states)
            categories = st.multiselect("Category", sorted(df["category"].dropna().unique().tolist()))
        with colB:
            beneficiaries = st.multiselect("Beneficiary type", sorted(df["beneficiary"].dropna().unique().tolist()))
            departments  = st.multiselect("Department", sorted(df["department"].dropna().unique().tolist()))
            districts    = st.multiselect("District (contains)", sorted([d for d in df["district"].dropna().unique().tolist() if d]))
        with colC:
            open_only   = st.checkbox("Show only Open/Ongoing", value=True)
            within_days = st.slider("Deadline within days (0 = ignore)", 0, 180, 0)
            min_subsidy = st.slider("Min subsidy %", 0, 100, 0)

    # Apply filters
    filt = df.copy()
    if q:
        qlow = q.lower()
        mask = (
            filt["scheme_name"].str.lower().str.contains(qlow, na=False) |
            filt["eligibility"].str.lower().str.contains(qlow, na=False) |
            filt["department"].str.lower().str.contains(qlow, na=False) |
            filt["category"].str.lower().str.contains(qlow, na=False) |
            filt["beneficiary"].str.lower().str.contains(qlow, na=False)
        )
        filt = filt[mask]
    if states:
        filt = filt[filt["state"].str.title().isin(states)]
    if categories:
        filt = filt[filt["category"].isin(categories)]
    if beneficiaries:
        filt = filt[filt["beneficiary"].isin(beneficiaries)]
    if departments:
        filt = filt[filt["department"].isin(departments)]
    if districts:
        pattern = "|".join([re.escape(d) for d in districts])
        filt = filt[filt["district"].fillna("").str.contains(pattern, case=False, na=False)]
    filt = filt[filt["subsidy_pct"].apply(lambda x: float(x) if str(x).strip() != "" else 0) >= float(min_subsidy)]
    today = pd.Timestamp.today().normalize()
    if open_only:
        filt = filt[filt["status"].isin(["Open", "Ongoing"])]
    if within_days > 0:
        horizon = today + pd.Timedelta(days=within_days)
        filt = filt[(filt["deadline"].isna()) | (filt["deadline"] <= horizon)]

    # View
    view = st.radio("View", ["Cards", "Table"], index=0, horizontal=True)
    st.write(f"*Showing {len(filt)} scheme(s)*")

    def scheme_card(row: pd.Series):
        with st.container():
            cols = st.columns([4, 2, 2, 2])
            badge = "Open" if row["status"] == "Open" else ("Ongoing" if row["status"] == "Ongoing" else "Closed")
            title = f"{row['scheme_name']}"
            meta  = f"{badge} · {row['category']} · {row['authority']} · {row['state']}"
            cols[0].markdown(f"{title}\n\n{meta}")
            cols[1].markdown(f"*Beneficiary*  \n{row['beneficiary'] or '-'}")
            cols[2].markdown(f"*Subsidy*  \n{int(float(row['subsidy_pct'] or 0))}% (max {money(row['max_amount'])})")
            if pd.notna(row["deadline"]):
                left = "" if pd.isna(row["days_left"]) else f"{int(row['days_left'])} days left"
                cols[3].markdown(f"*Deadline*  \n{row['deadline'].date()}  \n*{left}*")
            else:
                cols[3].markdown("*Deadline*  \n—")

            st.markdown(f"*Eligibility:* {row['eligibility'] or '-'}")
            if str(row["status_note"]).strip():
                st.caption(str(row["status_note"]))

            cA, cB = st.columns([1, 6])
            url = str(row["application_link"]).strip()
            if url and url.lower().startswith(("http://", "https://")):
                cA.markdown(f"[Apply / Info]({url})")
            else:
                cA.caption("No link")
            cB.caption(f"Dept: {row['department'] or '-'} · District: {row['district'] or '—'} · Crop focus: {row['crop_focus'] or '—'}")

    if view == "Cards":
        for _, r in filt.sort_values(["status","deadline"], ascending=[True, True]).iterrows():
            scheme_card(r)
    else:
        show_cols = [
            "scheme_name","status","state","category","beneficiary","subsidy_pct",
            "max_amount","deadline","department","authority","district","crop_focus","status_note","application_link"
        ]
        table = filt[show_cols].copy()
        table["max_amount"] = table["max_amount"].apply(money)
        st.dataframe(table, use_container_width=True)

    # Export filtered CSV
    csv_bytes = filt.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered CSV", data=csv_bytes, file_name="schemes_filtered.csv", mime="text/csv")


with tab4:

    # -------------------------
    # Kerala districts
    # -------------------------
    DISTRICTS = ["Thiruvananthapuram","Kollam","Pathanamthitta","Alappuzha","Kottayam","Idukki",
                 "Ernakulam","Thrissur","Palakkad","Malappuram","Kozhikode","Wayanad","Kannur","Kasaragod"]

    # -------------------------
    # Built-in pH/soil/crop mapping
    # -------------------------
    DEFAULT_MAPPINGS = [
        {"min": 0.0, "max": 5.4, "soil": "clay", "crops": ["Rice","Blueberries","Potatoes"]},
        {"min": 5.5, "max": 6.5, "soil": "clay", "crops": ["Cabbage","Broccoli","Peas"]},
        {"min": 6.6, "max": 7.5, "soil": "clay", "crops": ["Wheat","Cotton","Lettuce"]},
        {"min": 0.0, "max": 5.4, "soil": "sandy", "crops": ["Pineapple","Cassava","Oats"]},
        {"min": 5.5, "max": 6.5, "soil": "sandy", "crops": ["Tomato","Pepper","Zucchini"]},
        {"min": 6.6, "max": 7.5, "soil": "sandy", "crops": ["Corn","Cucumber","Watermelon"]},
        {"min": 0.0, "max": 5.4, "soil": "loam", "crops": ["Rye","Sweet Potato","Radish"]},
        {"min": 5.5, "max": 6.5, "soil": "loam", "crops": ["Bean","Carrot","Strawberry"]},
        {"min": 6.6, "max": 7.5, "soil": "loam", "crops": ["Onion","Garlic","Spinach"]}
    ]

    def get_crops_for_ph_soil(ph, soil):
        for m in DEFAULT_MAPPINGS:
            if m["soil"] == soil.lower() and m["min"] <= ph <= m["max"]:
                return m["crops"]
        return []

    # -------------------------
    # Crop Guides & Pests
    # -------------------------
    CROP_GUIDES = {
        "Rice": {"soil_type":"Clay/Loam","soil_ph":"5-7","cultivation":"Puddled field; transplant seedlings","fertilizer":"NPK 100:50:50","irrigation":"Maintain shallow water","harvest_days":120,"pests":["Stem Borer","Leaf Folder"]},
        "Banana": {"soil_type":"Loamy","soil_ph":"5.5-7.5","cultivation":"Plant suckers 2.5m spacing","fertilizer":"Split N/K doses","irrigation":"Frequent","harvest_days":300,"pests":["Banana Weevil","Sigatoka"]},
        "Chilli": {"soil_type":"Sandy loam","soil_ph":"6-8.5","cultivation":"Nursery, transplant 30-40 days","fertilizer":"NPK 20:20:20 + FYM","irrigation":"Frequent","harvest_days":100,"pests":["Thrips","Powdery Mildew"]}
    }

    DISEASE_ADVICE = {
        "Stem Borer": "Use pheromone traps; remove infected tillers.",
        "Leaf Folder": "Spray B. thuringiensis or approved insecticide.",
        "Banana Weevil": "Remove infected corms; nematicide/rotation.",
        "Sigatoka": "Prune infected leaves; apply fungicide.",
        "Thrips": "Use neem oil; avoid over-fertilization.",
        "Powdery Mildew": "Apply sulfur; improve airflow."
    }

    # -------------------------
    with st.expander("Farm Suite Options", expanded=True):
        district = st.selectbox("District", DISTRICTS, key="fs_district")
        ph_value = st.slider("Soil pH", 0.0, 14.0, 6.5, 0.1, key="fs_ph")
        soil_type = st.selectbox("Soil Type", ["Clay","Sandy","Loam"], key="fs_soil")
        page = st.radio("Go to", ["Crop Advisor","Crop Guidelines","Disease Detector","Activity Log","Harvest Estimation"], key="fs_page")
    # -------------------------
    # Store activities in session state
    # -------------------------
    if "activities" not in st.session_state:
        st.session_state.activities = []

    # -------------------------
    # Page: Crop Advisor
    # -------------------------
    if page == "Crop Advisor":
        st.header(f" Crop Advisor — {district}")
        crops = get_crops_for_ph_soil(ph_value, soil_type)
        if crops:
            st.markdown(f"District: {district} | Soil: {soil_type} | pH: {ph_value}")
            st.markdown("### Recommended Crops:")
            for c_name in crops:
                st.markdown(f"- {c_name}")
        else:
            st.warning("No crops found for this soil/pH combination.")

    # -------------------------
    # Crop Guidelines
    # -------------------------
    elif page == "Crop Guidelines":
        st.header("Crop Guidelines")
        crop_choice = st.selectbox("Select crop", list(CROP_GUIDES.keys()))
        if crop_choice:
            info = CROP_GUIDES[crop_choice]
            for k,v in info.items():
                label = k.replace("_"," ").title()
                if isinstance(v,list):
                    st.markdown(f"{label}: {', '.join(v)}")
                else:
                    st.markdown(f"{label}: {v}")

    # -------------------------
    # Disease Detector
    # -------------------------
    elif page == "Disease Detector":
        st.header("Disease Detector (Demo)")
        img_file = st.file_uploader("Upload leaf/plant image", type=["jpg","jpeg","png"])
        if img_file:
            st.image(Image.open(BytesIO(img_file.read())), caption="Uploaded", use_container_width=True)
            detected = random.choice(sum([v["pests"] for v in CROP_GUIDES.values()],[]) + ["Healthy"])
            st.subheader(f"Detected: {detected}")
            if detected != "Healthy": st.write(DISEASE_ADVICE.get(detected,"Consult expert"))
            else: st.success("Plant appears healthy.")

    # -------------------------
    # Activity Log
    # -------------------------
    elif page == "Activity Log":
        st.header("Activity Log")
        with st.form("activity_form"):
            a_crop = st.selectbox("Crop", list(CROP_GUIDES.keys()))
            a_planting = st.date_input("Planting Date")
            a_type = st.selectbox("Activity Type", ["Sowing/Planting","Irrigation","Fertilizer","Spraying","Harvest","Other"])
            a_notes = st.text_area("Notes")
            submitted = st.form_submit_button("Add Activity")
        
        if submitted:
            est_harvest = a_planting + timedelta(days=CROP_GUIDES.get(a_crop,{}).get("harvest_days",100))
            st.session_state.activities.insert(0, {
                "Crop": a_crop,
                "Planting Date": a_planting,
                "Activity": a_type,
                "Estimated Harvest": est_harvest,
                "Notes": a_notes
            })
            st.success("Activity added!")

        if st.session_state.activities:
            df = pd.DataFrame(st.session_state.activities)
            st.dataframe(df)
        else:
            st.info("No activities logged yet.")

    # -------------------------
    # Harvest Estimation
    # -------------------------
    elif page == "Harvest Estimation":
        st.header("Harvest Estimation (Demo)")
        h_crop = st.selectbox("Crop", list(CROP_GUIDES.keys()))
        h_planting = st.date_input("Planting Date")
        h_img = st.file_uploader("Upload Crop Photo", type=["jpg","jpeg","png"])
        if h_img:
            st.image(Image.open(BytesIO(h_img.read())), use_container_width=True)
            est_days = CROP_GUIDES.get(h_crop,{}).get("harvest_days",100)
            est_harvest = h_planting + timedelta(days=est_days)
            st.success(f"Estimated harvest date: {est_harvest}")

with tab5:
    # Load Whisper model (small for speed)
    model = whisper.load_model("small")

    st.title("Farmer Voice to Crop Data ")

    # --- Option 1: Upload audio file ---
    audio_file = st.file_uploader("Upload Malayalam voice file", type=["mp3", "wav", "m4a"])

    # --- Option 2: Record audio inside the app ---
    recording_html = """
    <script>
    let recorder, stream, chunks = [];
    async function startRecording() {
        stream = await navigator.mediaDevices.getUserMedia({audio:true});
        recorder = new MediaRecorder(stream);
        chunks = [];
        recorder.ondataavailable = e => chunks.push(e.data);
        recorder.onstop = e => {
            const blob = new Blob(chunks, {type:'audio/webm'});
            const reader = new FileReader();
            reader.readAsDataURL(blob);
            reader.onloadend = () => {
                const base64data = reader.result.split(',')[1];
                const input = document.createElement("input");
                input.type = "hidden";
                input.name = "audio_data";
                input.value = base64data;
                document.body.appendChild(input);
                document.forms[0].submit();
            };
            stream.getTracks().forEach(track => track.stop());
        };
        recorder.start();
    }
    function stopRecording() { recorder.stop(); }
    </script>

    <form method="post">
    <button type="button" onclick="startRecording()">🎙 Start Recording</button>
    <button type="button" onclick="stopRecording()">⏹ Stop Recording</button>
    </form>
    """

    st.components.v1.html(recording_html, height=120)

    # --- Process uploaded file ---
    if audio_file:
        with open("temp_audio.wav", "wb") as f:
            f.write(audio_file.read())

        st.info("Transcribing... ⏳")
        result = model.transcribe("temp_audio.wav")  # Malayalam
        transcript = result["text"]
        st.write("📝 Transcribed Text:", transcript)
        print("Transcribed Text:", transcript)
        # --- Extract structured info ---
        crop, soil, location, sow_date = None, None, None, None

        crops = ["നെല്ല്", "മുളക്", "വാഴ", "തക്കാളി"]
        soils = ["laterite", "alluvial", "black soil", "clay", "sandy"]
        locations = ["Thrissur", "Kottayam", "Palakkad", "Alappuzha"]

        for c in crops:
            if c in transcript:
                crop = c
        for s in soils:
            if s.lower() in transcript.lower():
                soil = s
        for l in locations:
            if l in transcript:
                location = l

        date_match = re.search(r"(\d{1,2}\s*\w+\s*\d{4})", transcript)
        if date_match:
            sow_date = date_match.group(1)

        st.subheader("📊 Extracted Data")
        st.write({
            "Crop": crop,
            "Sow Date": sow_date,
            "Soil Type": soil,
            "Location": location
        })

with tab6:
    # -------------------------
    # In-memory storage for products
    # -------------------------
    if "products" not in st.session_state:
        st.session_state.products = []

    # -------------------------
    # Product input form
    # -------------------------
    st.header("Add a New Product")
    with st.form("product_form"):
        name = st.text_input("Product Name")
        quantity = st.number_input("Quantity (kg/liters/pieces)", min_value=1, step=1)
        price = st.number_input("Price per unit (₹)", min_value=1)
        contact = st.text_input("Contact Number")
        submit = st.form_submit_button("Add Product")
        
        if submit:
            if name and quantity and price and contact:
                product = {
                    "Name": name,
                    "Quantity": quantity,
                    "Price": price,
                    "Contact": contact,
                    "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                st.session_state.products.append(product)
                st.success(f"Product '{name}' added successfully!")
            else:
                st.error("Please fill all fields.")

    # -------------------------
    # Display listed products
    # -------------------------
    st.header("Products for Sale")
    if st.session_state.products:
        st.table(st.session_state.products)
    else:
        st.info("No products listed yet.")

with tab7:

    CROP_GUIDES = {
        "Paddy": {"pests": ["Stem Borer", "Leaf Folder", "Blast", "Brown Spot"]},
        "Banana": {"pests": ["Banana Weevil", "Nematodes", "Sigatoka"]},
        "Chilli": {"pests": ["Thrips", "Powdery Mildew", "Anthracnose"]}
    }

    DISEASE_ADVICE = {
        "Stem Borer": "Use pheromone traps; remove infected tillers.",
        "Leaf Folder": "Spray B. thuringiensis or approved insecticide.",
        "Blast": "Use resistant variety; apply appropriate fungicide early.",
        "Brown Spot": "Apply Mancozeb and ensure spacing/drainage.",
        "Banana Weevil": "Remove infected corms; nematicide/rotation.",
        "Nematodes": "Soil solarization; nematicides or resistant varieties.",
        "Sigatoka": "Prune infected leaves; apply fungicide.",
        "Thrips": "Use neem oil or insecticidal sprays; avoid over-fertilization.",
        "Powdery Mildew": "Apply sulfur; improve airflow."
    }


    leaf_image = st.file_uploader("Upload leaf/plant image", type=["jpg", "jpeg", "png"])
    if leaf_image:
        img_bytes = leaf_image.read()
        try:
            img = Image.open(BytesIO(img_bytes))
            st.image(img, caption="Uploaded Image", width=500)  # <-- specify width instead of use_container_width
            
            # Simulate detection
            all_pests = sum([v["pests"] for v in CROP_GUIDES.values()], [])
            detected = random.choice(all_pests + ["Healthy"])
            st.subheader(f"Detected: {detected}")
            
            if detected != "Healthy":
                st.write(DISEASE_ADVICE.get(detected, "Consult extension officer."))
            else:
                st.success("Plant appears healthy.")
                
        except Exception as e:
            st.error(f"Cannot open uploaded file as an image. Error: {e}")
