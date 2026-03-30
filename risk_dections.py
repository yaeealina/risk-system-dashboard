
# =============================================================
# 🛡️ IMPORTS (ALWAYS AT TOP)
# =============================================================

import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import random
import os

from datetime import datetime, timedelta

from dotenv import load_dotenv
from openai import OpenAI

from streamlit_autorefresh import st_autorefresh

import plotly.graph_objects as go
import plotly.express as px

import networkx as nx
# =============================================================
# 🔐 SESSION STATE INIT (FIX ERROR)
# =============================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
# =============================================================
# 🔐 LOAD ENV + API CONFIG
# =============================================================

load_dotenv()

def get_api_key():
    try:
        if "DEEPSEEK_API_KEY" in st.secrets:
            return st.secrets["DEEPSEEK_API_KEY"]
    except Exception:
        pass
    return os.getenv("DEEPSEEK_API_KEY")

DEEPSEEK_API_KEY = get_api_key()

if DEEPSEEK_API_KEY:
    client = OpenAI(
        api_key=DEEPSEEK_API_KEY,
        base_url="https://openrouter.ai/api/v1"
    )
else:
    client = None
# =============================================================
# 🔐 LOGIN CONFIG
# =============================================================

def get_login():
    try:
        user = st.secrets.get("APP_USER")
        pw = st.secrets.get("APP_PASS")
    except:
        user = os.getenv("APP_USER")
        pw = os.getenv("APP_PASS")

    return user or "admin", pw or "admin123"

USER_ID, PASSWORD = get_login()
# =============================================================
# 🔐 LOGIN PAGE FUNCTION (ADD THIS ✅)
# =============================================================
def login_page():
    st.title("🔐 Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == USER_ID and password == PASSWORD:
            st.session_state.logged_in = True
            st.success("Login Successful!")
            st.rerun()
        else:
            st.error("Invalid Username or Password")
# =============================================================
# 🌐 FRAUD NETWORK VISUALIZATION (Neo4j Style)
# =============================================================

def render_fraud_network_3d():

    import numpy as np
    import plotly.graph_objects as go

    # Sample nodes
    nodes = {
        "User_A": "User",
        "User_B": "User",
        "User_C": "User",
        "Acc_101": "Account",
        "Acc_102": "Account",
        "Device_X": "Device",
        "Device_Y": "Device"
    }

    edges = [
        ("User_A", "Acc_101"),
        ("User_B", "Acc_101"),
        ("User_A", "Device_X"),
        ("User_B", "Device_X"),
        ("User_C", "Acc_102"),
    ]

    # Generate 3D positions
    np.random.seed(42)
    positions = {node: np.random.rand(3) * 10 for node in nodes}

    # Edge coordinates
    edge_x, edge_y, edge_z = [], [], []

    for edge in edges:
        x0, y0, z0 = positions[edge[0]]
        x1, y1, z1 = positions[edge[1]]

        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]
        edge_z += [z0, z1, None]

    edge_trace = go.Scatter3d(
        x=edge_x,
        y=edge_y,
        z=edge_z,
        mode='lines',
        line=dict(width=2),
        hoverinfo='none'
    )

    node_x, node_y, node_z = [], [], []
    node_text, node_color = [], []

    for node in nodes:
        x, y, z = positions[node]
        node_x.append(x)
        node_y.append(y)
        node_z.append(z)
        node_text.append(node)

        if nodes[node] == "User":
            node_color.append("red")
        elif nodes[node] == "Account":
            node_color.append("blue")
        else:
            node_color.append("green")

    node_trace = go.Scatter3d(
        x=node_x,
        y=node_y,
        z=node_z,
        mode='markers+text',
        text=node_text,
        textposition="top center",
        marker=dict(size=10, color=node_color)
    )

    fig = go.Figure(data=[edge_trace, node_trace])

    fig.update_layout(
        title="🌐 3D Fraud Relationship Network",
        showlegend=False,
        margin=dict(l=0, r=0, t=40, b=0),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        scene=dict(
            bgcolor='rgba(0,0,0,0)',
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False)
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )
# =============================================================
# 🧠 DATABASE
# =============================================================

def get_db_connection():
    return sqlite3.connect('bank_records.db')


def init_fraud_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY,
            name TEXT,
            phone TEXT,
            amount REAL,
            score INTEGER,
            status TEXT,
            timestamp DATETIME,
            is_blocked INTEGER DEFAULT 0
        )"""
    )
    conn.commit()
    conn.close()


# ✅ NEW — transaction count
def get_tx_count():
    try:
        conn = get_db_connection()
        count = pd.read_sql_query(
            "SELECT COUNT(*) as total FROM transactions",
            conn
        ).iloc[0]['total']
        conn.close()
        return int(count)
    except:
        return 0


# ✅ NEW — latest profile
def get_latest_profile():
    try:
        conn = get_db_connection()
        df = pd.read_sql_query(
            "SELECT * FROM transactions ORDER BY id DESC LIMIT 1",
            conn
        )
        conn.close()
        return df if not df.empty else None
    except Exception as e:
        print("Profile fetch error:", e)
        return None


# ✅ initialize DB once
init_fraud_db()


# =============================================================
# 🚀 AML LIVE GENERATOR (IMPROVED — NO REPEAT)
# =============================================================

def generate_live_aml():
    n = random.randint(8, 15)

    base_time = datetime.now()

    aml_data = {
        "customer_id": [f"C{random.randint(100,999)}" for _ in range(n)],
        "amount": np.random.randint(1000, 900000, n),
        "country": random.choices(
            ["India", "Iran", "UAE", "Syria", "UK", "Singapore"], k=n
        ),
        "beneficiary_id": [f"B{random.randint(100,999)}" for _ in range(n)],
        "timestamp": [base_time - timedelta(seconds=random.randint(0, 5000)) for _ in range(n)],
    }

    df = pd.DataFrame(aml_data)

    # --- ADVANCED AML SUB-CLASSIFICATION LOGIC ---
    high_risk_countries = ["Iran", "Syria"]

    # 1️⃣ Large Amount Risk
    df['rule_large_amount'] = (df['amount'] > 500000).astype(int)

    # 2️⃣ High Risk Country
    df['rule_country_risk'] = df['country'].isin(high_risk_countries).astype(int)

    # 3️⃣ Velocity / Structuring (many tx by same customer)
    velocity = df.groupby('customer_id')['amount'].transform('count')
    df['rule_velocity'] = (velocity >= 3).astype(int)

    # 4️⃣ Rapid Movement (time gap very small)
    df = df.sort_values(['customer_id', 'timestamp'])
    df['time_diff'] = df.groupby('customer_id')['timestamp'].diff().dt.total_seconds().fillna(9999)
    df['rule_rapid_tx'] = (df['time_diff'] < 300).astype(int)  # <5 minutes

    # 5️⃣ Network Concentration (same beneficiary repeated)
    ben_count = df.groupby('beneficiary_id')['customer_id'].transform('count')
    df['rule_network_hub'] = (ben_count >= 3).astype(int)

    # -------- FINAL AML SCORE --------
    df['aml_risk_score'] = (
        df['rule_large_amount'] * 30
        + df['rule_country_risk'] * 25
        + df['rule_velocity'] * 20
        + df['rule_rapid_tx'] * 15
        + df['rule_network_hub'] * 10
    )

    # -------- RISK LEVEL --------
    def classify(score):
        if score >= 70:
            return '🚨 HIGH RISK'
        elif score >= 40:
            return '🟡 MEDIUM RISK'
        else:
            return '🟢 NORMAL'

    df['aml_flag'] = df['aml_risk_score'].apply(classify)

    return df


# =============================================================
# 🌐 3D NETWORK GRAPH
# =============================================================

def plot_map_network(df):
    """Premium AML real-time map with animation, curves, zoom & blinking"""

    import math

    country_coords = {
        "India": (20.5937, 78.9629),
        "Iran": (32.4279, 53.6880),
        "UAE": (23.4241, 53.8478),
        "Syria": (34.8021, 38.9968),
        "UK": (55.3781, -3.4360),
        "Singapore": (1.3521, 103.8198),
    }

    df['lat'] = df['country'].map(lambda x: country_coords.get(x, (20, 77))[0])
    df['lon'] = df['country'].map(lambda x: country_coords.get(x, (20, 77))[1])

    # ---------- color map ----------
    color_map = df['aml_flag'].map({
        '🚨 HIGH RISK': '#ff2d55',
        '🟡 MEDIUM RISK': '#ff9f0a',
        '🟢 NORMAL': '#34c759'
    })

    fig = go.Figure()

    # =====================================================
    # 🌐 CURVED INTERNATIONAL FLOW LINES
    # =====================================================
    for _, r in df.iterrows():
        lat1, lon1 = r['lat'], r['lon']
        lat2 = lat1 + np.random.uniform(-6, 6)
        lon2 = lon1 + np.random.uniform(-6, 6)

        # create curve (quadratic bezier approx)
        t_vals = np.linspace(0, 1, 20)
        curve_lat = (1 - t_vals) * lat1 + t_vals * lat2 + 2 * (t_vals * (1 - t_vals)) * 3
        curve_lon = (1 - t_vals) * lon1 + t_vals * lon2

        fig.add_trace(go.Scattergeo(
            lon=curve_lon,
            lat=curve_lat,
            mode='lines',
            line=dict(width=1.5, color='rgba(0,120,255,0.35)'),
            showlegend=False,
            hoverinfo='none'
        ))

    # =====================================================
    # 🚨 BLINKING HIGH-RISK NODES
    # =====================================================
    high_mask = df['aml_flag'] == '🚨 HIGH RISK'

    # base nodes
    fig.add_trace(go.Scattergeo(
        lon=df['lon'],
        lat=df['lat'],
        text=df['customer_id'] + " → " + df['beneficiary_id'],
        mode='markers',
        marker=dict(size=11, color=color_map, line=dict(width=1, color='white')),
        name='Transactions'
    ))

    # blinking overlay (high risk only)
    if high_mask.any():
        fig.add_trace(go.Scattergeo(
            lon=df.loc[high_mask, 'lon'],
            lat=df.loc[high_mask, 'lat'],
            mode='markers',
            marker=dict(size=20, color='rgba(255,45,85,0.25)'),
            name='High Risk Alert',
            showlegend=False
        ))

    # =====================================================
    # 🧭 ZOOM-TO-COUNTRY INTERACTION
    # =====================================================
    unique_countries = df['country'].unique().tolist()
    selected_country = st.selectbox("🔍 Zoom to country", ["World"] + unique_countries)

    geo_cfg = dict(
        showcountries=True,
        showocean=True,
        oceancolor='rgb(204, 224, 255)',
        showland=True,
        landcolor='rgb(240, 240, 240)',
        coastlinecolor='rgb(100,100,100)',
        projection_type='natural earth'
    )

    if selected_country != "World":
        lat_c, lon_c = country_coords.get(selected_country, (20, 77))
        geo_cfg.update(dict(
            center=dict(lat=lat_c, lon=lon_c),
            projection_scale=3
        ))

    # =====================================================
    # 🔥 ANIMATION FRAME (subtle pulsing effect)
    # =====================================================
    fig.update_layout(
        title="🌍 Real-Time AML Transaction Intelligence Map",
        geo=geo_cfg,
        height=620,
        margin=dict(l=0, r=0, t=50, b=0),
    )

    st.plotly_chart(fig, use_container_width=True)
# =============================================================
# 💬 FLOATING AI CHATBOT (FIXED & SECURE)
# =============================================================
def floating_chatbot():

    st.markdown("""
        <style>
        .chat-container {
            position: fixed;
            bottom: 20px;
            right: 20px;
            width: 320px;
            z-index: 9999;
        }
        </style>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)

        st.markdown("### 🤖 AI Assistant")

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # keep only last 6 messages
        MAX_MSG = 6
        st.session_state.chat_history = st.session_state.chat_history[-MAX_MSG:]

        # show history
        for role, msg in st.session_state.chat_history:
            with st.chat_message(role):
                st.write(msg)

        user_prompt = st.chat_input("Ask anything...")

        if user_prompt:
            st.session_state.chat_history.append(("user", user_prompt))

            with st.chat_message("user"):
                st.write(user_prompt)

            # 🔥 AI RESPONSE
            try:
                if client:
                    response = client.chat.completions.create(
                        model="deepseek/deepseek-v3.2",
                        messages=[
                            {"role": "system", "content": "You are a helpful banking risk AI assistant."},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=0.3,
                    )

                    reply = response.choices[0].message.content

                else:
                    reply = "⚠ AI service not configured. Add API key in .env or Streamlit secrets."

            except Exception as e:
                reply = f"❌ API Error: {e}"

            st.session_state.chat_history.append(("assistant", reply))

            with st.chat_message("assistant"):
                st.write(reply)

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown(
        """
        <script>
            var chatContainers = parent.document.querySelectorAll('section.main');
            chatContainers.forEach(el => el.scrollTop = el.scrollHeight);
        </script>
        """,
        unsafe_allow_html=True
        )   

# =============================================================
# 🚀 APP START
# =============================================================

st.set_page_config(page_title="Risk Control Center", layout="wide")  # ✅ MOVE HERE

if not st.session_state.logged_in:
    login_page()
else:

    # 🌤️ Sky Blue Background
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #87CEEB, #e6f7ff);
            background-attachment: fixed;
        }
        </style>
    """, unsafe_allow_html=True)

    if 'menu' not in st.session_state:
        st.session_state.menu = "main"

    if "last_notif_count" not in st.session_state:
        st.session_state.last_notif_count = 0

    if "show_profile" not in st.session_state:
        st.session_state.show_profile = False

     # ================= MAIN MENU =================
    if st.session_state.menu == "main":

        # --- TOP BAR ---
        try:
            conn = get_db_connection()
            current_db_count = pd.read_sql_query(
                "SELECT COUNT(*) as cnt FROM transactions",
                conn
            )["cnt"][0]
            conn.close()
        except:
            current_db_count = 0

        new_alerts = current_db_count - st.session_state.last_notif_count
        alert_label = f"🚨 {new_alerts} NEW ALERT" if new_alerts > 0 else "🔔 Check Alerts"

        head_col1, head_col2, head_col3, head_col4 = st.columns([2.5, 1, 1, 0.5])

        with head_col1:
            st.title("🛡️ Risk Control Center")

        with head_col2:
            if st.button(
                alert_label,
                use_container_width=True,
                type="primary" if new_alerts > 0 else "secondary"
            ):
                st.session_state.last_notif_count = current_db_count
                st.rerun()

        with head_col3:
            if st.button("👤 View Last Profile", use_container_width=True):
                st.session_state.show_profile = True

        with head_col4:
            if st.button("Logout"):
                st.session_state.logged_in = False
                st.rerun()
        # --- PROFILE VIEW ---
        if st.session_state.show_profile:
            profile_df = get_latest_profile()
            if profile_df is not None:
                st.markdown('<div class="profile-card">', unsafe_allow_html=True)
                p_col1, p_col2 = st.columns([4, 1])

                with p_col1:
                    st.subheader(f"👤 Recent Payer: {profile_df['name'].values[0]}")
                    st.write(
                        f"**Phone:** {profile_df['phone'].values[0]} | "
                        f"**Score:** {profile_df['score'].values[0]}"
                    )

                with p_col2:
                    if st.button("✖️ Close"):
                        st.session_state.show_profile = False
                        st.rerun()

                st.markdown('</div>', unsafe_allow_html=True)

        # ===== MENU CARDS =====
        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.markdown("### 💰 Credit Risk")
            if st.button("Open Credit Risk"):
                st.session_state.menu = "credit"
                st.rerun()

        with c2:
            st.markdown("### 🥷 Fraud Risk")
            if st.button("Run Fraud Detection"):
                st.session_state.menu = "fraud"
                st.rerun()

        with c3:
            st.markdown("### 📊 AML Risk")
            if st.button("Open AML Monitoring"):
                st.session_state.menu = "aml"
                st.rerun()

        with c4:
            st.markdown("### ⚙ Operational Risk")
            if st.button("Open Operational Risk"):
                st.session_state.menu = "operational"
                st.rerun()

# ================= FRAUD NETWORK SECTION =================
        st.markdown("---")
        st.subheader("🌐 3D Fraud Intelligence Graph")

        render_fraud_network_3d()
       # ================= CREDIT (ADVANCED) =================
    elif st.session_state.menu == "credit":

        if "dataset" not in st.session_state:
            st.session_state.dataset = None
        if "analysis_result" not in st.session_state:
            st.session_state.analysis_result = None

        if st.button("⬅️ Back to Menu"):
            st.session_state.menu = "main"
            st.session_state.analysis_result = None
            st.rerun()

        st.subheader("Credit Risk Analysis Module")

        data_method = st.radio(
            "Select Data Source:",
            ["Auto-Generate Dataset", "Upload from Local System", "Load from Bank Database"],
            horizontal=True
        )

        # ---------- Upload ----------
        if data_method == "Upload from Local System":
            uploaded_file = st.file_uploader(
                "Upload CSV or Excel file",
                type=['csv', 'xlsx']
            )
            if uploaded_file:
                try:
                    if uploaded_file.name.endswith(".csv"):
                        st.session_state.dataset = pd.read_csv(uploaded_file)
                    else:
                        st.session_state.dataset = pd.read_excel(uploaded_file)

                    st.success("Dataset Loaded Successfully")

                except Exception as e:
                    st.error(f"Error: {e}")

        # ---------- Auto Generate ----------
        elif data_method == "Auto-Generate Dataset":
            if st.button("⚡ Generate Random Data"):
                data = {
                    "ID": [f"USR-{random.randint(1000,9999)}" for _ in range(10)],
                    "Income": np.random.randint(40000, 120000, 10),
                    "Score": np.random.randint(300, 850, 10),
                    "Debt_Ratio": np.random.randint(10, 60, 10)
                }
                st.session_state.dataset = pd.DataFrame(data)
                st.success("Random Dataset Generated")

        # ---------- Load from DB ----------
        elif data_method == "Load from Bank Database":
            if st.button("🔄 Pull Live Scores from Bank"):
                try:
                    conn = get_db_connection()
                    st.session_state.dataset = pd.read_sql_query(
                        "SELECT id as ID, amount as Income, score as Score FROM transactions WHERE score IS NOT NULL",
                        conn
                    )
                    conn.close()
                    st.success("Bank Data Loaded")
                except:
                    st.error("Database Error")

        st.divider()

        # ---------- Run Predictive Analysis ----------
        if st.session_state.dataset is not None:

            if st.button("🚀 Run Predictive Analysis on Dataset", use_container_width=True):

                if "Score" in st.session_state.dataset.columns:

                    df_temp = st.session_state.dataset.copy()

                    df_temp["Risk_Level"] = df_temp["Score"].apply(
                        lambda x: "High Risk" if x < 600
                        else "Medium Risk" if x < 750
                        else "Low Risk"
                    )

                    df_temp["Loan_Status"] = df_temp["Risk_Level"].apply(
                        lambda x: "Rejected" if x == "High Risk"
                        else "Manual Review" if x == "Medium Risk"
                        else "Approved"
                    )

                    st.session_state.analysis_result = df_temp

                else:
                    st.warning("Column 'Score' missing for analysis.")

            if st.session_state.analysis_result is not None:

                st.write("### Analysis Results")

                st.dataframe(
                    st.session_state.analysis_result.style.applymap(
                        lambda x: 'background-color: #702020' if x == 'High Risk'
                        else 'background-color: #8B8000' if x == 'Medium Risk'
                        else 'background-color: #205020' if x == 'Low Risk'
                        else '',
                        subset=['Risk_Level']
                    ),
                    use_container_width=True
                )

            st.subheader("Active Data Preview")
            st.dataframe(st.session_state.dataset, use_container_width=True)
   # ================= FRAUD (ADVANCED) =================
    # ================= FRAUD =================
    elif st.session_state.menu == "fraud":

        if st.button("⬅️ Back to Menu"):
            st.session_state.menu = "main"
            st.rerun()

        st.markdown("## 🕵️ Fraud Detection & Security Console")

        f_col1, f_col2 = st.columns([1, 2])
        df_fraud = pd.DataFrame()

        # ---------- QR Scanner ----------
        with f_col1:
            st.subheader("QR Scanner Source")
            st.image(
                "https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=BANK_PAYMENT_SCANNER",
                width=200
            )

            if st.button("🔄 Load Live Dataset from Scanner", use_container_width=True):
                st.toast("Syncing with live QR scanner feed...", icon="📡")

        # ---------- Live Activity ----------
        with f_col2:
            st.subheader("Live Activity Monitor")

            try:
                conn = get_db_connection()
                df_fraud = pd.read_sql_query(
                    "SELECT id, name, phone, amount, score, is_blocked, timestamp FROM transactions ORDER BY id DESC",
                    conn
                )
                conn.close()

                if not df_fraud.empty:

                    df_fraud['Spam_Status'] = df_fraud['score'].apply(
                        lambda x: "⚠️ POTENTIAL SPAM" if x < 400 else "🟢 CLEAN"
                    )

                    df_fraud['Security_Status'] = df_fraud['is_blocked'].apply(
                        lambda x: "🚫 BLOCKED" if x == 1 else "✅ ACTIVE"
                    )

                    st.dataframe(
                        df_fraud[['name', 'phone', 'amount', 'Spam_Status', 'Security_Status']],
                        use_container_width=True
                    )

                else:
                    st.info("No scanner data found.")

            except:
                st.warning("Database not ready.")

        st.divider()
        st.subheader("🛠️ Admin Security Control")

        if not df_fraud.empty:

            admin_col1, admin_col2 = st.columns(2)

            with admin_col1:
                target_user = st.selectbox("Select Phone Number to Manage", df_fraud['phone'].unique())
                action = st.radio(
                    "Admin Action",
                    ["Send Security Warning", "Block User (Spam)"],
                    horizontal=True
                )

                if st.button("Apply Security Action", type="primary"):

                    conn = get_db_connection()
                    curr = conn.cursor()

                    if action == "Block User (Spam)":
                        curr.execute(
                            "UPDATE transactions SET is_blocked = 1 WHERE phone = ?",
                            (target_user,)
                        )
                        st.error(f"User {target_user} Blacklisted.")
                    else:
                        st.warning(f"SMS Warning sent to {target_user}.")

                    conn.commit()
                    conn.close()
                    st.rerun()

            with admin_col2:
                if st.button("🚫 BLOCK ALL POTENTIAL SPAM", use_container_width=True, type="primary"):
                    conn = get_db_connection()
                    curr = conn.cursor()
                    curr.execute("UPDATE transactions SET is_blocked = 1 WHERE score < 400")
                    conn.commit()
                    conn.close()
                    st.success("Blocked all users with score < 400.")
                    st.rerun()
                st.rerun()

    # ================= AML (ENHANCED) =================
    elif st.session_state.menu == "aml":
        if st.button("⬅️ Back to Menu"):
            st.session_state.menu = "main"
            st.rerun()

        st.subheader("📊 Advanced AML Monitoring System")

        # ---------------- 🔊 SOUND ALERT FUNCTION ----------------
        def play_alert_sound(level):
            """Play different 10-second sounds based on risk level"""
            if level == "HIGH":
                sound_url = "https://actions.google.com/sounds/v1/alarms/alarm_clock.ogg"
            elif level == "MEDIUM":
                sound_url = "https://actions.google.com/sounds/v1/alarms/beep_short.ogg"
            else:
                sound_url = "https://actions.google.com/sounds/v1/cartoon/wood_plank_flicks.ogg"

            audio_html = f"""
            <audio autoplay>
                <source src="{sound_url}" type="audio/ogg">
            </audio>
            """
            st.markdown(audio_html, unsafe_allow_html=True)

        # auto refresh every 5 sec for real-time feel
        st_autorefresh(interval=10000, key="aml_refresh")

        if st.button("🔴 Generate Live AML Transactions"):
            st.session_state.aml_df = generate_live_aml()

            # 🔊 play sound immediately after generation
            temp_df = st.session_state.aml_df
            high_cnt = (temp_df['aml_flag'] == '🚨 HIGH RISK').sum()
            med_cnt = (temp_df['aml_flag'] == '🟡 MEDIUM RISK').sum()

            if high_cnt > 0:
                play_alert_sound("HIGH")
            elif med_cnt > 0:
                play_alert_sound("MEDIUM")
            else:
                play_alert_sound("LOW")

        if 'aml_df' in st.session_state:
            df_aml = st.session_state.aml_df

            st.success("Live AML analysis completed")
            st.dataframe(df_aml, use_container_width=True)

            # metrics
            high_cnt = (df_aml['aml_flag'] == '🚨 HIGH RISK').sum()
            med_cnt = (df_aml['aml_flag'] == '🟡 MEDIUM RISK').sum()

            c1, c2, c3 = st.columns(3)
            c1.metric("High Risk", high_cnt)
            c2.metric("Medium Risk", med_cnt)
            c3.metric("Avg Score", round(df_aml['aml_risk_score'].mean(), 2))

            # 🔊 play sound automatically based on highest severity
            if high_cnt > 0:
                play_alert_sound("HIGH")
            elif med_cnt > 0:
                play_alert_sound("MEDIUM")
            else:
                play_alert_sound("LOW")

            st.markdown("### 🌍 AML Network Map")
            plot_map_network(df_aml)

    # ================= OPERATIONAL RISK =================
    elif st.session_state.menu == "operational":

        if st.button("⬅️ Back to Menu"):
            st.session_state.menu = "main"
            st.rerun()

        st.title("⚙ Operational Risk Monitoring System")

        st.markdown("""
        **Operational Risk Categories:**
        - 👤 Human Error
        - 💻 System Failure
        - 🔄 Process Failure
        - 🌐 External Events
        """)

        # ================= VISUALIZATION =================
        risk_data = pd.DataFrame({
            "Risk Category": [
                "Human Error",
                "System Failure",
                "Process Failure",
                "External Events"
            ],
            "Incidents": [45, 30, 25, 10]
        })

        fig = px.bar(
            risk_data,
            x="Risk Category",
            y="Incidents",
            text="Incidents",
            color="Risk Category",
            title="📊 Operational Risk Distribution"
        )

        fig.update_traces(textposition="outside")
        fig.update_layout(
            template="plotly_white",
            xaxis_title="Risk Category",
            yaxis_title="Number of Incidents"
        )

        st.plotly_chart(fig, use_container_width=True)
        # ---------------- Train Model ----------------
        @st.cache_resource
        def train_operational_model():
            np.random.seed(42)

            train_data = pd.DataFrame({
                "login_failures": np.random.poisson(2, 500),
                "system_load": np.random.normal(50, 10, 500),
                "txn_delay": np.random.normal(2, 0.5, 500),
                "external_alerts": np.random.poisson(1, 500)
            })

            from sklearn.ensemble import IsolationForest
            iso = IsolationForest(contamination=0.08, random_state=42)
            iso.fit(train_data)

            return iso

        iso = train_operational_model()

        # ---------------- Generate Live Data ----------------
        def generate_operational_events(n=50):
            df = pd.DataFrame({
                "login_failures": np.random.poisson(3, n),
                "system_load": np.random.normal(55, 15, n),
                "txn_delay": np.random.normal(2.5, 0.8, n),
                "external_alerts": np.random.poisson(2, n)
            })
            return df

        if st.button("🚀 Generate Operational Events"):

            df_live = generate_operational_events()

            feats = df_live[
                ["login_failures", "system_load", "txn_delay", "external_alerts"]
            ]

            preds = iso.predict(feats)

            df_live["Risk_Level"] = pd.Series(
                preds,
                index=df_live.index
            ).map({-1: "🚨 High Risk", 1: "✅ Normal"})

            scores = iso.decision_function(feats)
            df_live["Risk_Score"] = np.round((1 - scores) * 100, 2)

                       # ---- Risk Severity Level ----
            df_live["Severity"] = np.select(
                [
                    df_live["Risk_Score"] > 80,
                    df_live["Risk_Score"] > 60,
                    df_live["Risk_Score"] > 40
                ],
                [
                    "🔴 Critical",
                    "🟠 High",
                    "🟡 Medium"
                ],
                default="🟢 Low"
            )

            # ---- Escalation Matrix ----
            df_live["Escalation"] = np.select(
                [
                    df_live["Severity"] == "🔴 Critical",
                    df_live["Severity"] == "🟠 High"
                ],
                [
                    "🔴 Board Level",
                    "🟠 Risk Committee"
                ],
                default="🟢 Operational Team"
            )

            # ---- Control Effectiveness ----
            df_live["Control_Status"] = np.where(
                df_live["Severity"].isin(["🔴 Critical", "🟠 High"]),
                "⚠ Weak Control",
                "✅ Effective Control"
            )

            # ---- Metrics Calculation ----
            critical_count = (df_live["Severity"] == "🔴 Critical").sum()
            weak_control_count = (df_live["Control_Status"] == "⚠ Weak Control").sum()
            high_risk_count = (df_live["Risk_Level"] == "🚨 High Risk").sum()

            # ---- Display Metrics ----
            col1, col2 = st.columns(2)
            col1.metric("🚨 High Risk Events", high_risk_count)
            col2.metric("📊 Total Events", len(df_live))

            col3, col4 = st.columns(2)
            col3.metric("🔴 Critical Events", critical_count)
            col4.metric("⚠ Weak Controls", weak_control_count)

            # ---- Display Table ----
            st.subheader("📋 Live Operational Events")
            st.dataframe(
                df_live.sort_values("Risk_Score", ascending=False),
                use_container_width=True
            )

            # ---- Alert ----
            if critical_count > 0:
                st.error("🚨 CRITICAL Operational Risk Detected! Immediate Attention Required!")
            elif high_risk_count > 0:
                st.warning("⚠ High Operational Risk Detected!")
                # =============================================================
    # 💬 ALWAYS-ON AI CHAT
    # =============================================================
    floating_chatbot()

# =============================================================
# ✅ END — NOW LIVE + NON‑REPEATING + 3D GRAPH
# =============================================================
