
import streamlit as st
import pandas as pd

# ==========================================
# 1. KONFIGURASI APLIKASI
# ==========================================

st.set_page_config(
    page_title="Travel Budget Planner",
    page_icon="✈️",
    layout="wide"
)

# ==========================================
# 2. FUNGSI PENDUKUNG
# ==========================================

def rupiah(angka):
    return f"Rp {angka:,.0f}".replace(",", ".")


def calculate_budget(data):
    transport = data["transport"]

    accommodation = (
        data["hotel"] *
        data["rooms"] *
        data["days"]
    )

    food = (
        data["food"] *
        data["people"] *
        data["days"]
    )

    local_transport = (
        data["local"] *
        data["people"] *
        data["days"]
    )

    activities = (
        data["activities"] *
        data["people"]
    )

    other = data["other"]

    expenses = {
        "Transportation": transport,
        "Accommodation": accommodation,
        "Food": food,
        "Local Transportation": local_transport,
        "Activities": activities,
        "Other Expenses": other
    }

    total = sum(expenses.values())
    remaining = data["budget"] - total

    return expenses, total, remaining


# ==========================================
# 3. HEADER APLIKASI
# ==========================================

st.title("✈️ Travel Budget Planner")

st.caption(
    "Plan your journey. Control your expenses."
)

st.divider()


# ==========================================
# 4. INFORMASI PERJALANAN
# ==========================================

st.header("📍 1. Trip Information")

col1, col2, col3 = st.columns(3)

with col1:
    destination = st.text_input(
        "Destination",
        placeholder="Example: Bali"
    )

with col2:
    people = st.number_input(
        "Number of Travelers",
        min_value=1,
        value=2,
        step=1
    )

with col3:
    days = st.number_input(
        "Duration (Days)",
        min_value=1,
        value=3,
        step=1
    )

budget = st.number_input(
    "Total Travel Budget (Rp)",
    min_value=0,
    value=5000000,
    step=100000
)

st.divider()


# ==========================================
# 5. INPUT PENGELUARAN
# ==========================================

st.header("💰 2. Expense Estimation")

# Transportasi
st.subheader("Transportation")

transport = st.number_input(
    "Round-trip transportation cost (total group)",
    min_value=0,
    value=1500000,
    step=50000
)

# Akomodasi
st.subheader("Accommodation")

col1, col2 = st.columns(2)

with col1:
    hotel = st.number_input(
        "Hotel cost per room per night",
        min_value=0,
        value=350000,
        step=50000
    )

with col2:
    rooms = st.number_input(
        "Number of rooms",
        min_value=1,
        value=1,
        step=1
    )

# Pengeluaran harian
st.subheader("Daily Expenses")

col1, col2 = st.columns(2)

with col1:
    food = st.number_input(
        "Food cost per person per day",
        min_value=0,
        value=100000,
        step=10000
    )

with col2:
    local = st.number_input(
        "Local transportation per person per day",
        min_value=0,
        value=50000,
        step=10000
    )

# Aktivitas dan pengeluaran lainnya
st.subheader("Activities & Others")

col1, col2 = st.columns(2)

with col1:
    activities = st.number_input(
        "Activities cost per person (total trip)",
        min_value=0,
        value=200000,
        step=10000
    )

with col2:
    other = st.number_input(
        "Other expenses (total group)",
        min_value=0,
        value=150000,
        step=10000
    )


st.divider()


# ==========================================
# 6. PERHITUNGAN ANGGARAN
# ==========================================

data = {
    "transport": transport,
    "hotel": hotel,
    "rooms": rooms,
    "food": food,
    "local": local,
    "activities": activities,
    "other": other,
    "people": people,
    "days": days,
    "budget": budget
}

expenses, total, remaining = calculate_budget(data)


# ==========================================
# 7. BUDGET SUMMARY
# ==========================================

st.header("📊 3. Budget Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Estimated Expenses",
        rupiah(total)
    )

with col2:
    st.metric(
        "Remaining Budget",
        rupiah(remaining)
    )

with col3:
    st.metric(
        "Cost per Person",
        rupiah(total / people)
    )


# Status anggaran
if remaining > 0:
    st.success(
        "Your trip is within budget! Have a great journey."
    )

elif remaining == 0:
    st.warning(
        "Your budget is fully allocated."
    )

else:
    st.error(
        f"Your expenses exceed the budget by "
        f"{rupiah(abs(remaining))}!"
    )


# ==========================================
# 8. VISUALISASI PENGELUARAN
# ==========================================

st.subheader("Expense Breakdown")

df = pd.DataFrame({
    "Category": list(expenses.keys()),
    "Amount (Rp)": list(expenses.values())
})

st.bar_chart(
    df.set_index("Category")
)

display_df = df.copy()

display_df["Amount (Rp)"] = (
    display_df["Amount (Rp)"].apply(rupiah)
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 9. BUDGET UTILIZATION
# ==========================================

if budget > 0:

    percentage = (total / budget) * 100

    st.subheader("Budget Utilization")

    st.progress(
        min(percentage / 100, 1.0)
    )

    st.write(
        f"Budget used: {percentage:.1f}%"
    )

else:
    st.info(
        "Enter a travel budget to calculate utilization."
    )


# ==========================================
# 10. EXPORT LAPORAN
# ==========================================

st.divider()

st.header("📥 4. Export Travel Plan")

report = pd.DataFrame({
    "Category": list(expenses.keys()),
    "Amount (Rp)": list(expenses.values())
})

report.loc[len(report)] = [
    "TOTAL EXPENSES", total
]

report.loc[len(report)] = [
    "TOTAL BUDGET", budget
]

report.loc[len(report)] = [
    "REMAINING BUDGET", remaining
]

csv = report.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Budget Report (CSV)",
    data=csv,
    file_name="travel_budget_report.csv",
    mime="text/csv"
)


# ==========================================
# 11. FOOTER
# ==========================================

st.divider()

st.caption(
    "Travel Budget Planner | Python Prototype"
)
