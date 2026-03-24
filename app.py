import streamlit as st
import pandas as pd
import plotly.express as px
import datetime
import re
import json
import os

# --- USER AUTHENTICATION PERSISTENCE ---
USERS_FILE = "users.json"

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {'admin': 'password123'}

def save_users(users_dict):
    with open(USERS_FILE, "w") as f:
        json.dump(users_dict, f)

# --- SETTINGS ---
st.set_page_config(page_title="Wanderlust | Travel App", page_icon="✈️", layout="wide")

# --- LOAD DATASET ---
df = pd.read_csv("Global Travel Holidays(cleaned).csv")  # 🔥  file name

# --- FIX COLUMN NAMES ---
# --- COLUMN MAPPING (ADD HERE 🔥) ---
df.rename(columns={
    "Country": "City",
    "Average Spend Per Tourist USD": "AvgCostPerDay",
    "Tourist Arrivals": "Popularity",
    "Season": "Region"
}, inplace=True)

# --- SAFETY CHECK (ADD THIS ALSO) ---
required_cols = ["City", "AvgCostPerDay", "Popularity"]

missing = [col for col in required_cols if col not in df.columns]

if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()

# --- CLEAN DATA ---
df = df.dropna(subset=["City", "AvgCostPerDay", "Popularity"])

# --- SESSION STATE ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if 'users' not in st.session_state:
    st.session_state['users'] = load_users()

if 'current_user' not in st.session_state:
    st.session_state['current_user'] = None

if 'chat_messages' not in st.session_state:
    st.session_state['chat_messages'] = [
        {"role": "assistant", "content": "Hello! I am your Wanderlust assistant ✈️"}
    ]

# --- SIDEBAR ---
st.sidebar.title("🌍 Wanderlust")

if not st.session_state['logged_in']:
    page = st.sidebar.radio("Navigate", ["Login", "Sign Up"])
else:
    st.sidebar.success(f"Welcome {st.session_state['current_user']}")
    page = st.sidebar.radio("Navigate", [
        "Discover", "Plan Trip", "Insights",
        "Dashboard", "Chatbot", "Feedback"
    ])

    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.session_state['current_user'] = None
        st.rerun()

# ================= LOGIN =================
if page == "Login":
    st.title("Login 🔐")

    with st.form("login"):
        user = st.text_input("Username")
        pwd = st.text_input("Password", type="password")
        btn = st.form_submit_button("Login")

        if btn:
            if user in st.session_state['users'] and st.session_state['users'][user] == pwd:
                st.session_state['logged_in'] = True
                st.session_state['current_user'] = user
                st.success("Login success")
                st.rerun()
            else:
                st.error("Invalid credentials")

# ================= SIGNUP =================
elif page == "Sign Up":
    st.title("Sign Up 📝")

    with st.form("signup"):
        user = st.text_input("Username")
        pwd = st.text_input("Password", type="password")
        cpwd = st.text_input("Confirm Password", type="password")

        btn = st.form_submit_button("Create Account")

        if btn:
            if pwd != cpwd:
                st.error("Passwords not match")
            elif user in st.session_state['users']:
                st.error("Username already exists")
            else:
                st.session_state['users'][user] = pwd
                save_users(st.session_state['users'])
                st.success("Account created! You can now log in.")

# ================= DISCOVER =================
elif page == "Discover":
    st.title("Discover 🌄")

    st.markdown("### 🔥 Top Trending Destinations")

    # ✅ Group data (INSIDE BLOCK)
    grouped = df.groupby("City").agg({
        "Popularity": "sum",
        "AvgCostPerDay": "mean"
    }).reset_index()

    # ✅ Sort
    top_dest = grouped.sort_values(by="Popularity", ascending=False).head(10)
    
    # Make the index 1, 2, 3... instead of the original unsorted row numbers
    top_dest.index = range(1, len(top_dest) + 1)

    st.dataframe(top_dest.style.highlight_max(subset=["Popularity"], color="lightgreen"))

    # ✅ Metrics
    col1, col2, col3 = st.columns(3)

    col1.metric("🌍 Total Destinations", df["City"].nunique())
    col2.metric("💰 Avg Cost", int(df["AvgCostPerDay"].mean()))
    col3.metric("🔥 Highest Popularity", int(df["Popularity"].max()))
# ================= PLAN TRIP =================
elif page == "Plan Trip":
    st.title("Plan Trip 🗺️")

    with st.form("plan"):
        dest_list = df["City"].unique().tolist()
        dest = st.selectbox("Destination", dest_list + ["Other"])

        if dest == "Other":
            dest = st.text_input("Enter destination")

        avg_cost = 0
        selected = df[df["City"] == dest]

        if not selected.empty:
            avg_cost = selected["AvgCostPerDay"].values[0]
            st.info(f"Avg Cost/Day: ${avg_cost}")

        start = st.date_input("Start Date", min_value=datetime.date.today())
        end = st.date_input("End Date", min_value=start)

        budget = st.slider("Budget", 100, 10000, 1500)
        people = st.number_input("Travelers", min_value=1, value=2)

        btn = st.form_submit_button("Generate")

        # ✅ FIXED INDENTATION HERE
        if btn:
            days = (end - start).days

            if days <= 0:
                st.error("Invalid dates")
            else:
                total = days * avg_cost * people

                st.success(f"{days}-day trip to {dest} planned!")
                st.write(f"💰 Estimated Cost: ${total}")

                st.markdown("### ✈️ Your Smart Itinerary")

                for i in range(1, days + 1):
                    if i == 1:
                        st.write(f"Day {i}: Arrival & hotel check-in")
                    elif i == days:
                        st.write(f"Day {i}: Shopping & departure")
                    elif i % 2 == 0:
                        st.write(f"Day {i}: Sightseeing & attractions")
                    else:
                        st.write(f"Day {i}: Local food & culture experience")
# ================= INSIGHTS =================
# ================= INSIGHTS =================
# ================= INSIGHTS =================
# ================= ADVANCED INSIGHTS =================
elif page == "Insights":
    st.title("📊 Advanced Travel Insights")

    # 🔥 FILTERS
    st.sidebar.markdown("## 🎛️ Filters")

    selected_region = st.sidebar.multiselect(
        "Select Season/Region",
        options=df["Region"].unique(),
        default=df["Region"].unique()
    )

    selected_city = st.sidebar.multiselect(
        "Select Destination",
        options=df["City"].unique(),
        default=df["City"].unique()[:5]
    )

    cost_range = st.sidebar.slider(
        "Budget Range",
        int(df["AvgCostPerDay"].min()),
        int(df["AvgCostPerDay"].max()),
        (int(df["AvgCostPerDay"].min()), int(df["AvgCostPerDay"].max()))
    )

    # 🔥 APPLY FILTERS
    filtered_df = df[
        (df["Region"].isin(selected_region)) &
        (df["City"].isin(selected_city)) &
        (df["AvgCostPerDay"].between(cost_range[0], cost_range[1]))
    ]

    st.write(f"Showing {len(filtered_df)} records")

    # ================= CHARTS =================

    # 1️⃣ Scatter (Cost vs Popularity)
    st.subheader("💰 Cost vs Popularity")

    fig1 = px.scatter(
        filtered_df,
        x="AvgCostPerDay",
        y="Popularity",
        color="Region",
        size="Popularity",
        hover_name="City"
    )
    st.plotly_chart(fig1, use_container_width=True)

    # 2️⃣ Top Destinations
    st.subheader("🔥 Top Destinations")

    top = filtered_df.groupby("City")["Popularity"].sum().reset_index()

    fig2 = px.bar(
        top.sort_values(by="Popularity", ascending=False).head(10),
        x="City", y="Popularity", color="City"
    )
    st.plotly_chart(fig2, use_container_width=True)

    # 3️⃣ Season Distribution
    st.subheader("🌦️ Tourism by Season")

    season_data = filtered_df.groupby("Region")["Popularity"].sum().reset_index()

    fig3 = px.pie(season_data, names="Region", values="Popularity")
    st.plotly_chart(fig3)

    # 4️⃣ Revenue Analysis
    st.subheader("💵 Revenue vs Tourists")

    fig4 = px.scatter(
        filtered_df,
        x="Popularity",
        y="Tourism Revenue USD",
        color="Region",
        size="AvgCostPerDay",
        hover_name="City"
    )
    st.plotly_chart(fig4)

    # 5️⃣ Hotel Occupancy
    st.subheader("🏨 Hotel Occupancy")

    fig5 = px.histogram(filtered_df, x="Hotel Occupancy (Percentage)", nbins=20)
    st.plotly_chart(fig5)

    # ================= METRICS =================
    st.markdown("## 📌 Key Insights")

    col1, col2, col3 = st.columns(3)

    col1.metric("🌍 Destinations", filtered_df["City"].nunique())
    col2.metric("💰 Avg Cost", int(filtered_df["AvgCostPerDay"].mean()))
    col3.metric("🔥 Max Popularity", int(filtered_df["Popularity"].max()))
# ================= DASHBOARD =================
elif page == "Dashboard":
    st.title("Dashboard 📊")

    url = "https://app.powerbi.com/view?r=eyJrIjoiOWYyZTBiMDgtODFlNS00NjAxLWEyNTAtNTc5MmQ5NmYyMjAxIiwidCI6ImUxNGU3M2ViLTUyNTEtNDM4OC04ZDY3LThmOWYyZTJkNWE0NiIsImMiOjEwfQ%3D%3D&pageName=e76581a41cd756890278"

    st.markdown(
        f'<iframe width="100%" height="600" src="{url}"></iframe>',
        unsafe_allow_html=True
    )

# ================= CHATBOT =================
elif page == "Chatbot":
    st.title("Travel Assistant Chatbot 💬")
    st.caption("Offline mode: I can answer basic questions about travel, budgeting, and destinations!")

    for msg in st.session_state['chat_messages']:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if prompt := st.chat_input("Ask something about travel"):
        st.session_state['chat_messages'].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            # Simple rule-based offline chatbot
            p = prompt.lower()
            if any(word in p for word in ["europe", "paris", "london", "rome"]):
                reply = "Europe is fantastic! Based on our data, Paris and Rome are top trending destinations. Budget around $150-$250 per day."
            elif any(word in p for word in ["asia", "japan", "tokyo", "bali", "thailand"]):
                reply = "Asia offers great value! Thailand and Bali are budget-friendly, while Japan offers incredible culture. Average cost can range from $50 to $180 per day."
            elif any(word in p for word in ["beach", "island", "sea", "ocean"]):
                reply = "If you're looking for beaches, consider the Maldives, Hawaii, or Bali. Don't forget sunscreen! 🏖️"
            elif any(word in p for word in ["budget", "cheap", "cost", "money", "affordable"]):
                reply = "To travel on a budget, stick to Southeast Asia or Eastern Europe. Use our 'Insights' tab to find destinations with the lowest average cost!"
            elif any(word in p for word in ["hi", "hello", "hey"]):
                reply = "Hello there! Where would you like to travel next? ✈️"
            else:
                reply = "That's an interesting question! I recommend using the 'Plan Trip' and 'Discover' sections in the sidebar to explore data on top destinations."
            
            st.write(reply)
            st.session_state['chat_messages'].append({"role": "assistant", "content": reply})

# ================= FEEDBACK =================
elif page == "Feedback":
    st.title("Feedback 🌟")

    with st.form("feedback"):
        rating = st.slider("Rating", 1, 5, 5)
        text = st.text_area("Comments")

        btn = st.form_submit_button("Submit")

        if btn:
            st.success("Thanks for feedback ❤️")