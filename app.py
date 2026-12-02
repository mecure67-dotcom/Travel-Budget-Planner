import html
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
    initial_sidebar_state="expanded",
)

# =========================================================
# STATE: defaults + persistence
# Widgets that are not drawn on the current page lose their value in Streamlit.
# Re-assigning every key at the top of each run keeps inputs from the Budget
# page alive while you look at the Dashboard.
# =========================================================
DEFAULTS = {
    "page": "Dashboard",
    "destination": "Bali",
    "start_date": date.today(),
    "travelers": 2,
    "duration": 3,
    "budget": 5000000,
    "transport": 1500000,
    "hotel": 350000,
    "rooms": 1,
    "food": 100000,
    "local": 50000,
    "manual_activities": 200000,
    "other": 150000,
    "check_transport": False,
    "check_hotel": False,
    "check_itinerary": False,
    "check_budget": False,
}
for _key, _default in DEFAULTS.items():
    st.session_state[_key] = st.session_state.get(_key, _default)

# =========================================================
# MATERIAL 3 EXPRESSIVE THEME
# Colors are CSS variables. The active palette comes from the *actual*
# Streamlit theme (st.context.theme.type), so dark mode is never out of sync.
# If the theme cannot be read yet, we fall back to the OS preference.
# =========================================================
LIGHT = {
    "primary": "#6342D6", "on-primary": "#FFFFFF",
    "primary-container": "#E6DEFF", "on-primary-container": "#1C0B5C",
    "secondary-container": "#BDEFEF", "on-secondary-container": "#002021",
    "tertiary-container": "#FFD8E6", "on-tertiary-container": "#3E001F",
    "error-container": "#FFDAD6", "on-error-container": "#410002",
    "surface": "#FDF8FF", "surface-low": "#F8F2FB", "surface-container": "#F2ECF6",
    "surface-high": "#ECE6F0", "surface-highest": "#E6E0EA",
    "on-surface": "#1D1B20", "on-surface-variant": "#49454F",
    "outline-variant": "#CAC4D0", "shadow": "rgba(60,40,120,.16)",
    "c1": "#6342D6", "c2": "#B4276B", "c3": "#00696B",
    "c4": "#B26A00", "c5": "#2563EB", "c6": "#6B7280",
}
DARK = {
    "primary": "#CBBEFF", "on-primary": "#2F1189",
    "primary-container": "#4A2BBE", "on-primary-container": "#E6DEFF",
    "secondary-container": "#004F51", "on-secondary-container": "#BDEFEF",
    "tertiary-container": "#7D1650", "on-tertiary-container": "#FFD8E6",
    "error-container": "#93000A", "on-error-container": "#FFDAD6",
    "surface": "#141218", "surface-low": "#1D1B20", "surface-container": "#211F26",
    "surface-high": "#2B2930", "surface-highest": "#36343B",
    "on-surface": "#E6E0E9", "on-surface-variant": "#CAC4D0",
    "outline-variant": "#49454F", "shadow": "rgba(0,0,0,.45)",
    "c1": "#CBBEFF", "c2": "#FFB0CF", "c3": "#7FD6D8",
    "c4": "#FFB95C", "c5": "#A8C8FF", "c6": "#CAC4D0",
}

def css_vars(palette, scheme):
    body = "".join(f"--{k}:{v};" for k, v in palette.items())
    return f"{body}color-scheme:{scheme};"

def detect_theme():
    try:
        return st.context.theme.type  # "light" | "dark" (Streamlit >= 1.46)
    except Exception:
        return None

_theme = detect_theme()
if _theme == "dark":
    ROOT_CSS = f":root{{{css_vars(DARK, 'dark')}}}"
elif _theme == "light":
    ROOT_CSS = f":root{{{css_vars(LIGHT, 'light')}}}"
else:
    ROOT_CSS = (
        f":root{{{css_vars(LIGHT, 'light')}}}"
        f"@media (prefers-color-scheme: dark){{:root{{{css_vars(DARK, 'dark')}}}}}"
    )

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Roboto+Flex:wght@400..900&display=swap');
/*ROOT*/

/* ---------- base ---------- */
html, body, .stApp { background: var(--surface) !important; color: var(--on-surface); }
.stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea, .stApp button,
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"] p {
    font-family: 'Roboto Flex', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
.stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: var(--on-surface); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: var(--on-surface-variant) !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1240px; padding-top: 2.4rem; padding-bottom: 4rem; }
h3 { font-weight: 800; letter-spacing: -.02em; }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
    background: var(--surface-low);
    border-right: 0;
    border-radius: 0 36px 36px 0;
}
[data-testid="stSidebar"] hr { border-color: var(--outline-variant); opacity: .6; }
.brand { display: flex; align-items: center; gap: 14px; margin: .2rem 0 .4rem; }
.brand-tile {
    width: 52px; height: 52px; display: grid; place-items: center; font-size: 1.5rem;
    background: var(--primary); color: var(--on-primary);
    border-radius: 18px 18px 18px 6px; transform: rotate(-6deg);
}
.brand-name { font-size: 1.35rem; font-weight: 800; letter-spacing: -.03em; line-height: 1.1; color: var(--on-surface); }
.brand-tag { font-size: .85rem; color: var(--on-surface-variant); }
.side-label { font-size: .9rem; font-weight: 700; color: var(--on-surface-variant); margin: .6rem 0 .3rem; }

/* navigation: sidebar buttons act as drawer items */
.st-key-nav button {
    justify-content: flex-start !important;
    background: transparent !important;
    color: var(--on-surface-variant) !important;
    min-height: 3.3rem; padding: 0 1.2rem;
    box-shadow: none !important;
}
.st-key-nav button > div { justify-content: flex-start !important; gap: .6rem; }
.st-key-nav button:hover { background: var(--surface-high) !important; }
.st-key-nav button[kind="primary"], .st-key-nav button[data-testid="stBaseButton-primary"] {
    background: var(--primary-container) !important;
    color: var(--on-primary-container) !important;
}

/* ---------- inputs ---------- */
div[data-baseweb="input"], div[data-baseweb="select"] > div, div[data-baseweb="textarea"] {
    background: var(--surface-high) !important;
    border: 2px solid transparent !important;
    border-radius: 18px !important;
    transition: border-color .2s, border-radius .25s cubic-bezier(.34,1.56,.64,1);
}
div[data-baseweb="base-input"] { background: transparent !important; border: 0 !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"] > div:focus-within,
div[data-baseweb="textarea"]:focus-within { border-color: var(--primary) !important; border-radius: 14px !important; }
.stApp input, .stApp textarea {
    color: var(--on-surface) !important; -webkit-text-fill-color: var(--on-surface) !important;
    background: transparent !important;
}
.stApp input::placeholder { color: var(--on-surface-variant) !important; -webkit-text-fill-color: var(--on-surface-variant) !important; opacity: .7; }
[data-testid="stNumberInput"] button { background: transparent !important; color: var(--on-surface-variant) !important; }
div[data-baseweb="select"] * { color: var(--on-surface); }
div[data-baseweb="popover"] > div, div[data-baseweb="menu"], div[data-baseweb="calendar"] {
    background: var(--surface-high) !important; color: var(--on-surface) !important; border-radius: 22px !important;
}
div[data-baseweb="popover"] li:hover { background: var(--surface-highest) !important; }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button {
    border-radius: 999px;
    min-height: 3rem; padding: 0 1.6rem;
    font-weight: 700; border: 0;
    background: var(--secondary-container); color: var(--on-secondary-container);
    transition: transform .3s cubic-bezier(.34,1.56,.64,1), border-radius .3s cubic-bezier(.34,1.56,.64,1), filter .15s;
}
.stButton > button *, .stDownloadButton > button * { color: inherit !important; }
.stButton > button:hover, .stDownloadButton > button:hover { filter: brightness(.96); transform: translateY(-2px); }
.stButton > button:active, .stDownloadButton > button:active { border-radius: 16px; transform: scale(.97); }
.stDownloadButton > button[kind="primary"], .stDownloadButton > button[data-testid="stBaseButton-primary"] {
    background: var(--primary); color: var(--on-primary);
}
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible { outline: 3px solid var(--primary); outline-offset: 3px; }

/* day selector (segmented control) */
[data-testid="stButtonGroup"] button {
    border-radius: 999px !important; min-height: 2.6rem; font-weight: 700; border: 0 !important;
    background: var(--surface-high) !important; color: var(--on-surface-variant) !important;
}
[data-testid="stButtonGroup"] button * { color: inherit !important; }
[data-testid="stButtonGroup"] button[data-testid$="Active"], [data-testid="stButtonGroup"] button[aria-checked="true"] {
    background: var(--primary) !important; color: var(--on-primary) !important;
}

/* ---------- tables ---------- */
div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {
    border: 2px solid var(--outline-variant); border-radius: 28px; overflow: hidden;
}

/* ---------- grouped containers (st.container(key="grp_*")) ---------- */
[class*="st-key-grp"] {
    background: var(--surface-container); border: 0 !important;
    border-radius: 32px; padding: 1.4rem 1.6rem 1.2rem; margin-bottom: .6rem;
}
[class*="st-key-grp"] h3 { margin-top: 0; }
[data-testid="stCheckbox"] p { font-weight: 600; }

/* ---------- page header ---------- */
.page-head { margin: 0 0 1.4rem; }
.page-title { font-size: clamp(2rem, 4.5vw, 3.2rem); font-weight: 800; letter-spacing: -.045em; line-height: 1.02; color: var(--on-surface); }
.page-note { color: var(--on-surface-variant); font-size: 1.05rem; margin-top: .45rem; max-width: 60ch; }

/* ---------- hero ---------- */
.hero {
    position: relative; overflow: hidden; margin: 0 0 1.6rem; padding: 2.6rem 2.6rem 2.4rem;
    background: linear-gradient(135deg, var(--primary-container) 0%, var(--tertiary-container) 100%);
    border-radius: 64px 64px 64px 20px; color: var(--on-primary-container);
}
.hero-blob {
    position: absolute; right: -60px; top: -70px; width: 300px; height: 300px;
    background: var(--primary); opacity: .16;
    border-radius: 42% 58% 63% 37% / 45% 40% 60% 55%;
    animation: morph 16s ease-in-out infinite;
}
.hero-tile {
    position: absolute; right: 2.4rem; bottom: 2rem; width: 104px; height: 104px;
    display: grid; place-items: center; font-size: 2.8rem;
    background: var(--primary); color: var(--on-primary);
    border-radius: 36px 36px 36px 10px; transform: rotate(-8deg);
}
.hero-sub { font-weight: 600; font-size: 1.05rem; position: relative; }
.hero-title {
    position: relative; font-size: clamp(2.6rem, 7vw, 5rem); font-weight: 850;
    letter-spacing: -.055em; line-height: .95; margin: .5rem 0 1.3rem; max-width: 14ch;
    color: var(--on-primary-container); overflow-wrap: anywhere;
}
.chips { position: relative; display: flex; flex-wrap: wrap; gap: .6rem; }
.chip {
    background: var(--surface); color: var(--on-surface);
    padding: .55rem 1.1rem; border-radius: 999px; font-weight: 700; font-size: .95rem;
}
@keyframes morph {
    0%,100% { border-radius: 42% 58% 63% 37% / 45% 40% 60% 55%; transform: rotate(0); }
    50%     { border-radius: 58% 42% 38% 62% / 55% 60% 40% 45%; transform: rotate(25deg); }
}

/* ---------- stat cards ---------- */
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1rem; margin-bottom: 1.6rem; }
.stat { padding: 1.4rem 1.5rem 1.3rem; }
.stat:nth-child(odd)  { border-radius: 40px 40px 40px 12px; }
.stat:nth-child(even) { border-radius: 40px 40px 12px 40px; }
.stat-label { font-size: .95rem; font-weight: 600; opacity: .85; }
.stat-value { font-size: clamp(1.5rem, 2.6vw, 2.1rem); font-weight: 850; letter-spacing: -.04em; line-height: 1.1; margin-top: .5rem; overflow-wrap: anywhere; }
.stat-sub { font-size: .85rem; font-weight: 600; margin-top: .35rem; opacity: .8; }
.tone-primary   { background: var(--primary-container);   color: var(--on-primary-container); }
.tone-tertiary  { background: var(--tertiary-container);  color: var(--on-tertiary-container); }
.tone-secondary { background: var(--secondary-container); color: var(--on-secondary-container); }
.tone-neutral   { background: var(--surface-high);        color: var(--on-surface); }
.tone-error     { background: var(--error-container);     color: var(--on-error-container); }

/* ---------- cards ---------- */
.card { background: var(--surface-container); border-radius: 36px; padding: 1.6rem 1.7rem; margin-bottom: 1rem; }
.card-title { font-size: 1.25rem; font-weight: 800; letter-spacing: -.02em; margin-bottom: 1rem; color: var(--on-surface); }

/* budget meter */
.meter-top { display: flex; align-items: baseline; gap: .7rem; flex-wrap: wrap; margin-bottom: .9rem; color: var(--on-surface-variant); font-weight: 600; }
.meter-pct { font-size: 2.8rem; font-weight: 850; letter-spacing: -.05em; line-height: 1; color: var(--on-surface); }
.track { height: 22px; background: var(--surface-highest); border-radius: 999px; overflow: hidden; }
.fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, var(--c1), var(--c2)); animation: grow 1s cubic-bezier(.22,1,.36,1); }
.fill.bad { background: var(--c2); }
@keyframes grow { from { width: 0 !important; } }

/* banner */
.banner { border-radius: 24px; padding: 1rem 1.3rem; font-weight: 600; margin-top: 1rem; }

/* breakdown rows */
.row { margin-bottom: 1.05rem; }
.row-top { display: flex; justify-content: space-between; gap: 1rem; font-weight: 700; margin-bottom: .4rem; color: var(--on-surface); }
.row-top span:last-child { color: var(--on-surface-variant); font-weight: 600; white-space: nowrap; }
.mini { height: 14px; background: var(--surface-highest); border-radius: 999px; overflow: hidden; }
.mini > div { height: 100%; border-radius: 999px; min-width: 6px; animation: grow 1s cubic-bezier(.22,1,.36,1); }

/* snapshot */
.kv { display: flex; justify-content: space-between; gap: 1rem; padding: .75rem 0; border-bottom: 1px solid var(--outline-variant); }
.kv:last-child { border-bottom: 0; }
.kv span:first-child { color: var(--on-surface-variant); font-weight: 600; }
.kv span:last-child { font-weight: 750; text-align: right; color: var(--on-surface); }

.day-title { font-size: clamp(1.4rem, 3vw, 2rem); font-weight: 800; letter-spacing: -.035em; margin: 1.2rem 0 .8rem; color: var(--on-surface); }

@media (max-width: 640px) {
    .hero { padding: 1.8rem 1.4rem; border-radius: 44px 44px 44px 16px; }
    .hero-tile { display: none; }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
}
</style>
""".replace("/*ROOT*/", ROOT_CSS)
st.markdown(STYLE, unsafe_allow_html=True)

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

def html_block(markup):
    """Collapse to one line so Markdown never treats indentation as a code block."""
    return " ".join(line.strip() for line in markup.splitlines())

def render(markup):
    st.markdown(html_block(markup), unsafe_allow_html=True)

def page_header(title, note):
    render(f'<div class="page-head"><div class="page-title">{html.escape(title)}</div>'
           f'<div class="page-note">{html.escape(note)}</div></div>')

def stat_card(label, value, tone="primary", sub=""):
    sub_html = f'<div class="stat-sub">{html.escape(sub)}</div>' if sub else ""
    return (f'<div class="stat tone-{tone}"><div class="stat-label">{html.escape(label)}</div>'
            f'<div class="stat-value">{html.escape(value)}</div>{sub_html}</div>')

def stat_row(cards):
    render(f'<div class="stats">{"".join(cards)}</div>')

def banner(tone, text):
    render(f'<div class="banner tone-{tone}">{text}</div>')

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
                    "Notes": record.get("notes", ""),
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
        "Other Expenses": other,
    }
    total = sum(expenses.values())
    budget = safe_number(st.session_state.get("budget", 5000000))
    return expenses, total, budget, budget - total, itinerary_activity_cost

# =========================================================
# SIDEBAR: BRAND, TRIP SETTINGS, NAVIGATION
# =========================================================
NAV = [
    ("Dashboard", ":material/space_dashboard:"),
    ("Itinerary", ":material/map:"),
    ("Budget", ":material/payments:"),
    ("Export", ":material/ios_share:"),
]

with st.sidebar:
    render('<div class="brand"><div class="brand-tile">✈️</div><div>'
           '<div class="brand-name">Travel Planner</div>'
           '<div class="brand-tag">Plan better. Travel smarter.</div></div></div>')

    with st.container(key="nav"):
        for name, icon in NAV:
            active = st.session_state.page == name
            if st.button(name, icon=icon, key=f"nav_{name}",
                         type="primary" if active else "secondary",
                         width="stretch"):
                st.session_state.page = name
                st.rerun()

    st.divider()
    render('<div class="side-label">Your trip</div>')
    st.text_input("Destination", key="destination", placeholder="e.g. Yogyakarta")
    st.date_input("Start date", key="start_date")
    st.number_input("Number of travelers", min_value=1, max_value=30, key="travelers")
    st.number_input("Duration (days)", min_value=1, max_value=30, key="duration")
    st.number_input("Total budget (Rp)", min_value=0, step=100000, key="budget")

page = st.session_state.page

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
CHART_VARS = [f"var(--c{i})" for i in range(1, 7)]

# =========================================================
# DASHBOARD
# =========================================================
if page == "Dashboard":
    render(f"""
    <div class="hero">
        <div class="hero-blob"></div>
        <div class="hero-tile">✈️</div>
        <div class="hero-sub">Your next adventure</div>
        <div class="hero-title">{html.escape(destination)} awaits.</div>
        <div class="chips">
            <span class="chip">{start_date.strftime('%d %b %Y')} – {end_date.strftime('%d %b %Y')}</span>
            <span class="chip">{days} days</span>
            <span class="chip">{people} travelers</span>
        </div>
    </div>
    """)

    stat_row([
        stat_card("Estimated expenses", rupiah(total), "primary"),
        stat_card("Remaining budget", rupiah(remaining),
                  "secondary" if remaining >= 0 else "error",
                  "Within budget" if remaining >= 0 else "Over budget"),
        stat_card("Cost per traveler", rupiah(total / people), "tertiary"),
        stat_card("Itinerary items", str(len(itinerary_records)), "neutral"),
    ])

    left, right = st.columns([1.25, 1], gap="large")

    with left:
        # Budget utilization
        if budget > 0:
            width = min(percentage, 100)
            bad = " bad" if remaining < 0 else ""
            if remaining < 0:
                note = ("error", f"You are over budget by <b>{rupiah(abs(remaining))}</b>.")
            elif remaining == 0:
                note = ("tertiary", "Your budget is fully allocated.")
            else:
                note = ("secondary", f"You have <b>{rupiah(remaining)}</b> left.")
            render(f"""
            <div class="card">
                <div class="card-title">Budget utilization</div>
                <div class="meter-top"><span class="meter-pct">{percentage:.0f}%</span><span>of your budget is allocated</span></div>
                <div class="track"><div class="fill{bad}" style="width:{width:.1f}%"></div></div>
                <div class="banner tone-{note[0]}">{note[1]}</div>
            </div>
            """)
        else:
            render('<div class="card"><div class="card-title">Budget utilization</div>'
                   '<div class="banner tone-neutral">Set a total budget in the sidebar to see utilization.</div></div>')

        # Expense breakdown
        rows = ""
        for i, (cat, amount) in enumerate(expenses.items()):
            share = (amount / total * 100) if total > 0 else 0
            rows += (f'<div class="row"><div class="row-top"><span>{html.escape(cat)}</span>'
                     f'<span>{rupiah(amount)} · {share:.0f}%</span></div>'
                     f'<div class="mini"><div style="width:{share:.1f}%;background:{CHART_VARS[i % 6]}"></div></div></div>')
        render(f'<div class="card"><div class="card-title">Expense breakdown</div>{rows}</div>')

    with right:
        snapshot = [
            ("Destination", html.escape(destination)),
            ("Travel dates", f"{start_date.strftime('%d %b %Y')} – {end_date.strftime('%d %b %Y')}"),
            ("Travelers", f"{people} people"),
            ("Duration", f"{days} days"),
        ]
        kv = "".join(f'<div class="kv"><span>{k}</span><span>{v}</span></div>' for k, v in snapshot)
        render(f'<div class="card"><div class="card-title">Trip snapshot</div>{kv}</div>')

        with st.container(key="grp_checklist"):
            st.markdown("### Planning checklist")
            st.checkbox("Confirm transportation", key="check_transport")
            st.checkbox("Book accommodation", key="check_hotel")
            st.checkbox("Prepare daily itinerary", key="check_itinerary")
            st.checkbox("Review travel budget", key="check_budget")

    st.write("")
    st.markdown("### Upcoming itinerary")
    if itinerary_records:
        st.dataframe(pd.DataFrame(itinerary_records).head(5), width="stretch", hide_index=True)
    else:
        banner("neutral", "Your itinerary is empty. Open the Itinerary page to start planning each day.")

# =========================================================
# ITINERARY PLANNER
# =========================================================
elif page == "Itinerary":
    page_header("Itinerary planner", "Build your trip day by day. Add places, time slots, estimated costs, and notes.")

    day_options = [f"Day {i}" for i in range(1, days + 1)]
    if hasattr(st, "segmented_control"):
        selected_day = st.segmented_control(
            "Choose a day", day_options, default=day_options[0],
            key="day_picker", label_visibility="collapsed",
        ) or day_options[0]
    else:
        selected_day = st.selectbox("Choose a day", day_options)

    day_number = int(selected_day.split(" ")[1])
    current_date = start_date + timedelta(days=day_number - 1)
    render(f'<div class="day-title">{current_date.strftime("%A, %d %B %Y")}</div>')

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
        width="stretch",
        hide_index=True,
        num_rows="dynamic",
        key=f"editor_day_{day_number}",
        column_config={
            "time": st.column_config.TextColumn("Time", help="Example: 09:00"),
            "activity": st.column_config.TextColumn("Activity", width="large"),
            "location": st.column_config.TextColumn("Location", width="medium"),
            "cost": st.column_config.NumberColumn("Estimated cost (Rp)", min_value=0, step=10000, format="%.0f"),
            "notes": st.column_config.TextColumn("Notes", width="large"),
        },
    )
    st.session_state[state_key] = edited_day.to_dict("records")

    day_total = sum(safe_number(item.get("cost")) for item in st.session_state[state_key])
    all_rows = get_itinerary_records()
    all_total = sum(row["Estimated Cost (Rp)"] for row in all_rows)

    st.write("")
    stat_row([
        stat_card(f"Estimated cost for {selected_day}", rupiah(day_total), "tertiary"),
        stat_card("Total planned itinerary costs", rupiah(all_total), "primary",
                  "" if all_rows else "No cost estimates entered yet"),
    ])
    banner("neutral", "<b>Tip:</b> add one row for each stop or activity. Itinerary costs are included in the "
                      "Activities category of your budget and replace the manual activity estimate.")

# =========================================================
# BUDGET PLANNER
# =========================================================
elif page == "Budget":
    page_header("Budget planner", "Estimate your group expenses. Your totals update automatically.")

    with st.container(key="grp_transport"):
        st.markdown("### Transportation")
        st.number_input("Round-trip transportation (total group, Rp)", min_value=0, step=50000, key="transport")

    with st.container(key="grp_stay"):
        st.markdown("### Accommodation")
        col1, col2 = st.columns(2)
        with col1:
            st.number_input("Hotel cost per room per night (Rp)", min_value=0, step=50000, key="hotel")
        with col2:
            st.number_input("Number of rooms", min_value=1, max_value=20, step=1, key="rooms")

    with st.container(key="grp_daily"):
        st.markdown("### Daily expenses")
        col1, col2 = st.columns(2)
        with col1:
            st.number_input("Food per person per day (Rp)", min_value=0, step=10000, key="food")
        with col2:
            st.number_input("Local transport per person per day (Rp)", min_value=0, step=10000, key="local")

    with st.container(key="grp_other"):
        st.markdown("### Activities & other expenses")
        col1, col2 = st.columns(2)
        with col1:
            st.number_input("Manual activity estimate per person (Rp)", min_value=0, step=10000, key="manual_activities")
            if itinerary_cost > 0:
                st.caption("Your itinerary costs are currently being used instead of this manual estimate.")
        with col2:
            st.number_input("Other expenses (total group, Rp)", min_value=0, step=10000, key="other")

    st.write("")
    expenses, total, budget, remaining, itinerary_cost = calculate_expenses()
    st.markdown("### Your estimate")
    stat_row([
        stat_card("Total expenses", rupiah(total), "primary"),
        stat_card("Remaining", rupiah(remaining), "secondary" if remaining >= 0 else "error"),
        stat_card("Per traveler", rupiah(total / people), "tertiary"),
    ])

    breakdown = pd.DataFrame({
        "Category": list(expenses.keys()),
        "Estimated cost": [rupiah(value) for value in expenses.values()],
    })
    st.dataframe(breakdown, width="stretch", hide_index=True)

# =========================================================
# EXPORT
# =========================================================
elif page == "Export":
    page_header("Export your travel plan", "Download a copy of your budget and daily itinerary.")

    expenses, total, budget, remaining, itinerary_cost = calculate_expenses()
    summary = pd.DataFrame({
        "Category": list(expenses.keys()),
        "Amount (Rp)": list(expenses.values()),
    })
    summary.loc[len(summary)] = ["TOTAL ESTIMATED EXPENSES", total]
    summary.loc[len(summary)] = ["TOTAL BUDGET", budget]
    summary.loc[len(summary)] = ["REMAINING BUDGET", remaining]

    trip_details = pd.DataFrame([{
        "Destination": destination,
        "Start date": start_date.isoformat(),
        "End date": end_date.isoformat(),
        "Travelers": people,
        "Duration (days)": days,
    }])

    st.markdown("### Budget report")
    st.dataframe(summary, width="stretch", hide_index=True)
    st.download_button(
        "Download budget report (CSV)",
        data=summary.to_csv(index=False).encode("utf-8-sig"),
        file_name="travel_budget_report.csv",
        mime="text/csv",
        type="primary",
        icon=":material/download:",
    )

    st.markdown("### Itinerary")
    if itinerary_records:
        itinerary_df = pd.DataFrame(itinerary_records)
        st.dataframe(itinerary_df, width="stretch", hide_index=True)
        st.download_button(
            "Download itinerary (CSV)",
            data=itinerary_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="travel_itinerary.csv",
            mime="text/csv",
            icon=":material/download:",
        )
    else:
        banner("neutral", "Add itinerary items before exporting the itinerary.")

    st.write("")
    st.download_button(
        "Download trip details (CSV)",
        data=trip_details.to_csv(index=False).encode("utf-8-sig"),
        file_name="trip_details.csv",
        mime="text/csv",
        icon=":material/download:",
    )
    st.caption("CSV files can be opened in Excel, Google Sheets, or other spreadsheet applications.")

# =========================================================
# FOOTER
# =========================================================
st.write("")
st.caption("Travel Planner • Plan your journey with clarity.")
