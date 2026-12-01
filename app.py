import streamlit as st
import pandas as pd
from datetime import date, timedelta

# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# MATERIAL 3-INSPIRED THEME
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --md-primary: #6750A4;
    --md-on-primary: #FFFFFF;
    --md-primary-container: #EADDFF;
    --md-on-primary-container: #21005D;
    --md-secondary-container: #E8DEF8;
    --md-surface: #FFFBFE;
    --md-surface-container: #F3EDF7;
    --md-outline: #79747E;
    --md-text: #1D1B20;
    --md-muted: #625B71;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: var(--md-surface);
    color: var(--md-text);
}
[data-testid="stSidebar"] {
    background: #F7F2FA;
    border-right: 1px solid #E7E0EC;
}
[data-testid="stSidebar"] > div {
    padding-top: 1.4rem;
}
h1, h2, h3 {
    letter-spacing: -0.035em;
    color: var(--md-text);
}
h1 { font-weight: 800; }
h2, h3 { font-weight: 700; }
[data-testid="stMetric"] {
    background: var(--md-surface-container);
    border: 1px solid #E7E0EC;
    border-radius: 22px;
    padding: 18px 20px;
}
[data-testid="stMetricLabel"] {
    color: var(--md-muted);
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: var(--md-text);
    font-weight: 800;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 22px;
}
.stButton > button, .stDownloadButton > button {
    border-radius: 999px;
    min-height: 2.8rem;
    font-weight: 700;
    border: 1px solid #D0C5E4;
}
.stButton > button[kind="primary"] {
    background: var(--md-primary);
    color: white;
    border: 0;
}
.stTextInput input, .stNumberInput input, .stDateInput input,
.stSelectbox div[data-baseweb="select"], .stTextArea textarea {
    border-radius: 14px !important;
}
div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {
    border: 1px solid #E7E0EC;
    border-radius: 16px;
    overflow: hidden;
}
hr {
    border-color: #E7E0EC;
}
.hero {
    background: linear-gradient(120deg, #EADDFF 0%, #F2E7FE 52%, #DDE8FF 100%);
    border: 1px solid #D8CBEA;
    border-radius: 28px;
    padding: 28px 30px;
    margin: 0.2rem 0 1.2rem 0;
}
.hero-kicker {
    color: #51436F;
    font-size: 0.78rem;
    font-weight: 800;
    letter-spacing: .12em;
    text-transform: uppercase;
}
.hero-title {
    color: #24163D;
    font-size: clamp(1.8rem, 4vw, 2.7rem);
    font-weight: 800;
    letter-spacing: -.055em;
    margin: .35rem 0;
}
.hero-subtitle {
    color: #51436F;
    font-size: 1rem;
}
.section-note {
    color: var(--md-muted);
    margin-top: -0.45rem;
    margin-bottom: 1rem;
}
.small-label {
    color: var(--md-muted);
    font-size: .82rem;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# HELPERS
# =========================================================
def rupiah(amount):
    return "Rp " + f"{int(round(amount)):,.0f}".replace(",", ".")

def safe_number(value):
    try:
        return float(value) if pd.notna(value) else 0.0
    except (TypeError, ValueError):
        return 0.0

def get_itinerary_records():
    all_records = []
    duration = int(st.session_state.get("duration", 3))
    for day_number in range(1, duration + 1):
        records = st.session_state.get(f"itinerary_day_{day_number}", [])
        for record in records:
            if any(str(record.get(key, "")).strip() for key in ["time", "activity", "location", "notes"]) or safe_number(record.get("cost")) > 0:
                all_records.append({
                    "Day": f"Day {day_number}",
                    "Time": record.get("time", ""),
                    "Activity": record.get("activity", ""),
                    "Location": record.get("location", ""),
                    "Estimated Cost (Rp)": safe_number(record.get("cost")),
                    "Notes": record.get("notes", "")
                })
    return all_records

def calculate_expenses():
    people = int(st.session_state.get("travelers", 2))
    days = int(st.session_state.get("duration", 3))

    transport = safe_number(st.session_state.get("transport", 1500000))
    hotel = safe_number(st.session_state.get("hotel", 350000))
    rooms = safe_number(st.session_state.get("rooms", 1))
    food = safe_number(st.session_state.get("food", 100000))
    local = safe_number(st.session_state.get("local", 50000))
    other = safe_number(st.session_state.get("other", 150000))
    manual_activities = safe_number(st.session_state.get("manual_activities", 200000))

    itinerary = get_itinerary_records()
    itinerary_activity_cost = sum(row["Estimated Cost (Rp)"] for row in itinerary)

    # If itinerary costs are entered, use them instead of the manual activity estimate.
    activity_cost = itinerary_activity_cost if itinerary_activity_cost > 0 else manual_activities * people

    expenses = {
        "Intercity Transportation": transport,
        "Accommodation": hotel * rooms * days,
        "Food & Drinks": food * people * days,
        "Local Transportation": local * people * days,
        "Activities": activity_cost,
        "Other Expenses": other
    }
    total = sum(expenses.values())
    budget = safe_number(st.session_state.get("budget", 5000000))
    return expenses, total, budget, budget - total, itinerary_activity_cost

# =========================================================
# SIDEBAR: TRIP SETTINGS + NAVIGATION
# =========================================================
with st.sidebar:
    st.markdown("## ✈️ Travel Planner")
    st.caption("Plan better. Travel smarter.")
    st.divider()

    st.markdown("#### YOUR TRIP")
    st.text_input("Destination", value="Bali", key="destination", placeholder="e.g. Yogyakarta")
    st.date_input("Start date", value=date.today(), key="start_date")
    st.number_input("Number of travelers", min_value=1, max_value=30, value=2, key="travelers")
    st.number_input("Duration (days)", min_value=1, max_value=30, value=3, key="duration")
    st.number_input("Total budget (Rp)", min_value=0, step=100000, value=5000000, key="budget")

    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["Dashboard", "Itinerary", "Budget", "Export"],
        label_visibility="visible"
    )
    st.divider()
    st.caption("Material 3-inspired interface")
    st.caption("Travel Planner • Personal workspace")

# =========================================================
# SHARED CALCULATIONS
# =========================================================
expenses, total, budget, remaining, itinerary_cost = calculate_expenses()
people = int(st.session_state.get("travelers", 2))
days = int(st.session_state.get("duration", 3))
destination = st.session_state.get("destination", "").strip() or "Your destination"
start_date = st.session_state.get("start_date", date.today())
end_date = start_date + timedelta(days=days - 1)
percentage = (total / budget * 100) if budget > 0 else 0
itinerary_records = get_itinerary_records()

# =========================================================
# HEADER
# =========================================================
st.markdown(f"""
<div class="hero">
    <div class="hero-kicker">YOUR NEXT ADVENTURE</div>
    <div class="hero-title">{destination} awaits.</div>
    <div class="hero-subtitle">{start_date.strftime('%d %b %Y')} – {end_date.strftime('%d %b %Y')} 
    &nbsp; • &nbsp; {days} days &nbsp; • &nbsp; {people} travelers</div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# DASHBOARD
# =========================================================
if page == "Dashboard":
    st.title("Overview")
    st.markdown('<div class="section-note">A clear snapshot of your trip and spending plan.</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Estimated expenses", rupiah(total))
    c2.metric("Remaining budget", rupiah(remaining), delta=("Within budget" if remaining >= 0 else "Over budget"))
    c3.metric("Cost per traveler", rupiah(total / people))
    c4.metric("Itinerary items", str(len(itinerary_records)))

    st.write("")
    left, right = st.columns([1.25, 1])

    with left:
        st.subheader("Budget utilization")
        if budget > 0:
            st.progress(min(percentage / 100, 1.0))
            st.write(f"**{percentage:.1f}%** of your budget is allocated.")
            if remaining < 0:
                st.error(f"You are over budget by {rupiah(abs(remaining))}.")
            elif remaining == 0:
                st.warning("Your budget is fully allocated.")
            else:
                st.success(f"You have {rupiah(remaining)} left.")
        else:
            st.info("Set a total budget in the sidebar to see utilization.")

        st.subheader("Expense breakdown")
        chart_df = pd.DataFrame({
            "Category": list(expenses.keys()),
            "Amount": list(expenses.values())
        }).set_index("Category")
        st.bar_chart(chart_df, use_container_width=True)

    with right:
        st.subheader("Trip snapshot")
        st.markdown(f"""
        **Destination**  
        {destination}

        **Travel dates**  
        {start_date.strftime('%d %B %Y')} – {end_date.strftime('%d %B %Y')}

        **Travelers**  
        {people} people

        **Duration**  
        {days} days
        """)
        st.divider()
        st.subheader("Planning checklist")
        st.checkbox("Confirm transportation", key="check_transport")
        st.checkbox("Book accommodation", key="check_hotel")
        st.checkbox("Prepare daily itinerary", key="check_itinerary")
        st.checkbox("Review travel budget", key="check_budget")

    st.divider()
    st.subheader("Upcoming itinerary")
    if itinerary_records:
        upcoming = pd.DataFrame(itinerary_records)
        st.dataframe(upcoming.head(5), use_container_width=True, hide_index=True)
    else:
        st.info("Your itinerary is empty. Open the Itinerary page to start planning each day.")

# =========================================================
# ITINERARY PLANNER
# =========================================================
elif page == "Itinerary":
    st.title("Itinerary planner")
    st.markdown('<div class="section-note">Build your trip day by day. Add places, time slots, estimated costs, and notes.</div>', unsafe_allow_html=True)

    day_options = [f"Day {i}" for i in range(1, days + 1)]
    selected_day = st.selectbox("Choose a day", day_options)
    day_number = int(selected_day.split(" ")[1])
    current_date = start_date + timedelta(days=day_number - 1)
    st.markdown(f"### {current_date.strftime('%A, %d %B %Y')}")

    state_key = f"itinerary_day_{day_number}"
    if state_key not in st.session_state:
        st.session_state[state_key] = [
            {"time": "09:00", "activity": "", "location": "", "cost": 0, "notes": ""}
        ]

    day_df = pd.DataFrame(st.session_state[state_key])
    required_columns = ["time", "activity", "location", "cost", "notes"]
    for column in required_columns:
        if column not in day_df.columns:
            day_df[column] = ""
    day_df = day_df[required_columns]

    edited_day = st.data_editor(
        day_df,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        key=f"editor_day_{day_number}",
        column_config={
            "time": st.column_config.TextColumn("Time", help="Example: 09:00"),
            "activity": st.column_config.TextColumn("Activity", width="large"),
            "location": st.column_config.TextColumn("Location", width="medium"),
            "cost": st.column_config.NumberColumn("Estimated cost (Rp)", min_value=0, step=10000, format="%.0f"),
            "notes": st.column_config.TextColumn("Notes", width="large")
        }
    )
    st.session_state[state_key] = edited_day.to_dict("records")

    day_total = sum(safe_number(item.get("cost")) for item in st.session_state[state_key])
    st.caption(f"Estimated cost for {selected_day}: **{rupiah(day_total)}**")

    st.info("Tip: Add one row for each stop or activity. Itinerary costs are automatically included in the Activities category in your budget. When itinerary costs are entered, they replace the manual activity estimate.")

    all_rows = get_itinerary_records()
    if all_rows:
        all_total = sum(row["Estimated Cost (Rp)"] for row in all_rows)
        st.metric("Total planned itinerary costs", rupiah(all_total))
    else:
        st.caption("No itinerary cost estimates entered yet.")

# =========================================================
# BUDGET PLANNER
# =========================================================
elif page == "Budget":
    st.title("Budget planner")
    st.markdown('<div class="section-note">Estimate your group expenses. Your totals update automatically.</div>', unsafe_allow_html=True)

    st.subheader("Transportation")
    st.number_input("Round-trip transportation (total group, Rp)", min_value=0, value=1500000, step=50000, key="transport")

    st.subheader("Accommodation")
    col1, col2 = st.columns(2)
    with col1:
        st.number_input("Hotel cost per room per night (Rp)", min_value=0, value=350000, step=50000, key="hotel")
    with col2:
        st.number_input("Number of rooms", min_value=1, max_value=20, value=1, step=1, key="rooms")

    st.subheader("Daily expenses")
    col1, col2 = st.columns(2)
    with col1:
        st.number_input("Food per person per day (Rp)", min_value=0, value=100000, step=10000, key="food")
    with col2:
        st.number_input("Local transport per person per day (Rp)", min_value=0, value=50000, step=10000, key="local")

    st.subheader("Activities & other expenses")
    col1, col2 = st.columns(2)
    with col1:
        st.number_input("Manual activity estimate per person (Rp)", min_value=0, value=200000, step=10000, key="manual_activities")
        if itinerary_cost > 0:
            st.caption("Your itinerary costs are currently being used instead of this manual estimate.")
    with col2:
        st.number_input("Other expenses (total group, Rp)", min_value=0, value=150000, step=10000, key="other")

    st.divider()
    expenses, total, budget, remaining, itinerary_cost = calculate_expenses()
    st.subheader("Your estimate")
    m1, m2, m3 = st.columns(3)
    m1.metric("Total expenses", rupiah(total))
    m2.metric("Remaining", rupiah(remaining))
    m3.metric("Per traveler", rupiah(total / people))

    breakdown = pd.DataFrame({
        "Category": list(expenses.keys()),
        "Estimated cost": [rupiah(value) for value in expenses.values()]
    })
    st.dataframe(breakdown, use_container_width=True, hide_index=True)

# =========================================================
# EXPORT
# =========================================================
elif page == "Export":
    st.title("Export your travel plan")
    st.markdown('<div class="section-note">Download a copy of your budget and daily itinerary.</div>', unsafe_allow_html=True)

    expenses, total, budget, remaining, itinerary_cost = calculate_expenses()
    summary = pd.DataFrame({
        "Category": list(expenses.keys()),
        "Amount (Rp)": list(expenses.values())
    })
    summary.loc[len(summary)] = ["TOTAL ESTIMATED EXPENSES", total]
    summary.loc[len(summary)] = ["TOTAL BUDGET", budget]
    summary.loc[len(summary)] = ["REMAINING BUDGET", remaining]

    trip_details = pd.DataFrame([{
        "Destination": destination,
        "Start date": start_date.isoformat(),
        "End date": end_date.isoformat(),
        "Travelers": people,
        "Duration (days)": days
    }])

    st.subheader("Budget report")
    st.dataframe(summary, use_container_width=True, hide_index=True)
    st.download_button(
        "Download budget report (CSV)",
        data=summary.to_csv(index=False).encode("utf-8-sig"),
        file_name="travel_budget_report.csv",
        mime="text/csv",
        type="primary"
    )

    st.subheader("Itinerary")
    if itinerary_records:
        itinerary_df = pd.DataFrame(itinerary_records)
        st.dataframe(itinerary_df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download itinerary (CSV)",
            data=itinerary_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="travel_itinerary.csv",
            mime="text/csv"
        )
    else:
        st.info("Add itinerary items before exporting the itinerary.")

    st.download_button(
        "Download trip details (CSV)",
        data=trip_details.to_csv(index=False).encode("utf-8-sig"),
        file_name="trip_details.csv",
        mime="text/csv"
    )

    st.caption("CSV files can be opened in Excel, Google Sheets, or other spreadsheet applications.")

# =========================================================
# FOOTER
# =========================================================
st.divider()
st.caption("Travel Planner • Plan your journey with clarity.")
