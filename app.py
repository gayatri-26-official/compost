"""
🌿 GreenPile – Smart Composting Studio
A modern, redesigned composting analyzer built with Python, Streamlit & SQLite.
Run: python -m streamlit run app.py
"""

import streamlit as st
import sqlite3
import pandas as pd
import datetime
import math

# ══════════════════════════════════════════════════════════════
# PAGE CONFIG  (must be the very first Streamlit call)
# ══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="🌿 GreenPile Studio",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════
# GLOBAL CSS  –  dark-earth teal palette, glassmorphism cards
# ══════════════════════════════════════════════════════════════
st.markdown("""
<style>
/* ── Google font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ── root reset ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── page background ── */
.stApp {
    background: linear-gradient(160deg, #0d1f1a 0%, #0a2e25 50%, #0d1f1a 100%);
    color: #e8f5e9;
}

/* ── sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a2218 0%, #0d2d21 100%) !important;
    border-right: 1px solid rgba(52,211,153,0.15);
}
[data-testid="stSidebar"] * { color: #a7f3d0 !important; }
[data-testid="stSidebar"] .stRadio label { font-size: 0.95rem; font-weight: 500; }

/* ── hero banner ── */
.hero {
    background: linear-gradient(120deg, #064e3b, #065f46, #047857);
    border-radius: 20px;
    padding: 36px 40px;
    color: white;
    margin-bottom: 28px;
    box-shadow: 0 8px 32px rgba(4,120,87,0.45);
    border: 1px solid rgba(52,211,153,0.25);
    position: relative;
    overflow: hidden;
}
.hero::after {
    content: '🌿';
    position: absolute;
    right: 30px; top: 20px;
    font-size: 6rem;
    opacity: 0.15;
}
.hero h1 { font-size: 2.2rem; font-weight: 800; margin: 0 0 8px; }
.hero p  { font-size: 1rem; opacity: 0.88; margin: 0; max-width: 600px; }

/* ── glass card ── */
.glass {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(52,211,153,0.18);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 22px;
    transition: box-shadow 0.25s ease, transform 0.25s ease;
}
.glass:hover { box-shadow: 0 6px 28px rgba(52,211,153,0.15); transform: translateY(-2px); }
.glass h3 { color: #6ee7b7; margin-top: 0; font-size: 1.1rem; font-weight: 700; }
.glass p  { color: #d1fae5; font-size: 0.93rem; line-height: 1.65; margin: 0; }

/* ── stat pill ── */
.stats-row { display: flex; gap: 14px; flex-wrap: wrap; margin: 16px 0; }
.stat-pill {
    flex: 1; min-width: 130px;
    background: linear-gradient(135deg, rgba(4,120,87,0.4), rgba(6,78,59,0.6));
    border: 1px solid rgba(52,211,153,0.28);
    border-radius: 14px;
    padding: 16px 20px;
    text-align: center;
}
.stat-pill .val { font-size: 1.7rem; font-weight: 800; color: #34d399; }
.stat-pill .lbl { font-size: 0.72rem; color: #6ee7b7; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; }

/* ── status badges ── */
.badge {
    display: inline-block;
    border-radius: 30px;
    padding: 6px 22px;
    font-weight: 700;
    font-size: 1rem;
    margin-top: 10px;
    letter-spacing: 0.02em;
}
.badge-ok  { background: rgba(16,185,129,0.2); color: #6ee7b7; border: 2px solid #10b981; }
.badge-hi  { background: rgba(59,130,246,0.2); color: #93c5fd; border: 2px solid #3b82f6; }
.badge-lo  { background: rgba(245,158,11,0.2); color: #fcd34d; border: 2px solid #f59e0b; }
.badge-err { background: rgba(239,68,68,0.2);  color: #fca5a5; border: 2px solid #ef4444; }

/* ── recommendation cards ── */
.rec-card {
    background: linear-gradient(135deg, rgba(4,120,87,0.25), rgba(6,78,59,0.35));
    border: 1px solid rgba(52,211,153,0.2);
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 14px;
    transition: transform 0.2s;
}
.rec-card:hover { transform: translateX(4px); }
.rec-card h4 { color: #a7f3d0; margin: 0 0 6px; font-size: 1rem; }
.rec-card p  { color: #d1fae5; margin: 0; font-size: 0.89rem; line-height: 1.6; }
.rec-card .chip {
    display: inline-block;
    background: rgba(52,211,153,0.2);
    color: #34d399;
    border-radius: 20px;
    padding: 2px 12px;
    font-size: 0.75rem;
    font-weight: 700;
    margin-bottom: 8px;
}

/* ── problem alert box ── */
.alert-box {
    background: rgba(245,158,11,0.1);
    border-left: 5px solid #f59e0b;
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 14px;
    color: #fde68a;
}
.alert-box b { color: #fbbf24; }

/* ── learn section ── */
.learn-block {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(52,211,153,0.12);
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 16px;
    color: #d1fae5;
}
.learn-block h4 { color: #34d399; margin: 0 0 10px; font-size: 1.05rem; }
.learn-block li { margin-bottom: 4px; }

/* ── progress bar override ── */
.stProgress > div > div {
    background: linear-gradient(90deg, #10b981, #34d399) !important;
    border-radius: 8px !important;
}

/* ── buttons ── */
.stButton > button {
    background: linear-gradient(120deg, #065f46, #10b981);
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    padding: 11px 30px;
    font-size: 1rem;
    transition: transform 0.15s, box-shadow 0.15s;
    letter-spacing: 0.01em;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(16,185,129,0.4);
}

/* ── inputs ── */
.stSelectbox label,
.stMultiSelect label,
.stNumberInput label,
.stTextInput label { font-weight: 600; color: #6ee7b7 !important; font-size: 0.9rem; }

/* ── dataframe ── */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

/* ── section divider ── */
hr { border-color: rgba(52,211,153,0.15); }

/* ── footer ── */
.footer {
    text-align: center;
    color: rgba(52,211,153,0.5);
    font-size: 0.8rem;
    margin-top: 50px;
    padding: 18px 0;
    border-top: 1px solid rgba(52,211,153,0.1);
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# DATABASE  –  one SQLite file, all tables
# ══════════════════════════════════════════════════════════════
DB = "greenpile.db"

def _conn():
    return sqlite3.connect(DB, check_same_thread=False)

def init_db():
    conn = _conn()
    c = conn.cursor()

    # ── organic materials ──────────────────────────────────────
    c.execute("""CREATE TABLE IF NOT EXISTS organic_materials (
        id      INTEGER PRIMARY KEY AUTOINCREMENT,
        label   TEXT NOT NULL,
        c_val   REAL NOT NULL,
        n_val   REAL NOT NULL,
        kind    TEXT NOT NULL
    )""")
    if c.execute("SELECT COUNT(*) FROM organic_materials").fetchone()[0] == 0:
        items = [
            # Browns (Carbon-rich)
            ("Autumn Leaves",       58.0,  1.0,  "Brown"),
            ("Cardboard Pieces",    340.0, 3.0,  "Brown"),
            ("Straw Bale",          80.0,  1.5,  "Brown"),
            ("Wood Shavings",       450.0, 4.0,  "Brown"),
            ("Shredded Newspaper",  170.0, 3.5,  "Brown"),
            ("Pine Needles",        60.0,  1.0,  "Brown"),
            # Greens (Nitrogen-rich)
            ("Fruit Scraps",        33.0,  1.5,  "Green"),
            ("Vegetable Peels",     24.0,  2.5,  "Green"),
            ("Fresh Grass",         19.0,  4.0,  "Green"),
            ("Kitchen Food Waste",  14.0,  3.0,  "Green"),
            ("Coffee Grounds",      20.0,  2.5,  "Green"),
            ("Eggshells",           5.0,   0.5,  "Green"),
            # Balanced
            ("Cow Manure",          14.0,  2.5,  "Mixed"),
            ("Garden Clippings",    28.0,  2.0,  "Mixed"),
            ("Used Tea Leaves",     11.0,  1.5,  "Mixed"),
        ]
        c.executemany(
            "INSERT INTO organic_materials (label,c_val,n_val,kind) VALUES (?,?,?,?)", items)

    # ── troubleshooting guide ─────────────────────────────────
    c.execute("""CREATE TABLE IF NOT EXISTS pile_issues (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        symptom  TEXT NOT NULL,
        root_cause TEXT NOT NULL,
        fix      TEXT NOT NULL
    )""")
    if c.execute("SELECT COUNT(*) FROM pile_issues").fetchone()[0] == 0:
        issues = [
            ("🤢 Rotten Egg Smell",
             "Anaerobic conditions from excess moisture or compaction.",
             "Turn the pile to introduce oxygen. Layer in dry browns (straw, cardboard). "
             "Elevate the base for drainage and avoid over-watering."),
            ("🐌 Very Slow Breakdown",
             "Insufficient nitrogen, moisture or pile too small.",
             "Add fresh greens (grass, food scraps). Chop materials smaller. "
             "Keep pile at least 1m³ and moist like a wrung sponge."),
            ("🔥 Pile Not Heating Up",
             "Pile is too small, too dry, or lacks nitrogen fuel.",
             "Ensure minimum 1m³ volume. Add nitrogen-rich greens. Water if dry. "
             "Insulate sides with straw."),
            ("🪲 Pests / Insects",
             "Exposed food scraps or meat/dairy products attracting wildlife.",
             "Bury food scraps deep in the centre. Never add meat or dairy. "
             "Use a closed bin with a lid."),
            ("💧 Pile Too Wet",
             "Excess water drives out air, causing anaerobic rot.",
             "Turn and add dry browns. Cover during heavy rain. Improve base drainage."),
            ("🏜️ Pile Too Dry",
             "Insufficient moisture stops microbial activity.",
             "Water gradually while turning. Mix in fresh green materials. "
             "Cover with hessian or tarp to retain moisture."),
            ("🍄 White Fuzzy Growth",
             "Actinomycetes fungi – a natural and beneficial decomposer.",
             "Completely normal! Turn the pile to distribute fungi throughout."),
            ("🌫️ Ammonia Odour",
             "Nitrogen excess with insufficient carbon to absorb it.",
             "Add dry browns immediately: dry leaves, sawdust, or cardboard. "
             "Turn to release ammonia and improve aeration."),
        ]
        c.executemany(
            "INSERT INTO pile_issues (symptom,root_cause,fix) VALUES (?,?,?)", issues)

    # ── analysis history ──────────────────────────────────────
    c.execute("""CREATE TABLE IF NOT EXISTS analysis_log (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        gardener    TEXT,
        batch_name  TEXT,
        materials   TEXT,
        cn_ratio    REAL,
        verdict     TEXT,
        green_score INTEGER,
        logged_at   TEXT
    )""")

    # ── compost benefits ──────────────────────────────────────
    c.execute("""CREATE TABLE IF NOT EXISTS compost_benefits (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        scope    TEXT NOT NULL,
        title    TEXT NOT NULL,
        detail   TEXT NOT NULL
    )""")
    if c.execute("SELECT COUNT(*) FROM compost_benefits").fetchone()[0] == 0:
        benefits = [
            # Universal
            ("All Types", "🌍 Cuts Landfill Waste",
             "Composting diverts organic waste from landfill, slashing methane emissions — "
             "a greenhouse gas 25× more potent than CO₂."),
            ("All Types", "💰 Saves Real Money",
             "Home compost replaces costly chemical fertilisers, saving hundreds annually "
             "for dedicated gardeners and smallholders."),
            ("All Types", "🦠 Supercharges Soil Life",
             "Each handful of mature compost contains billions of bacteria, fungi, and "
             "microorganisms that improve nutrient cycling and disease resistance."),
            ("All Types", "💧 Locks In Moisture",
             "Compost-amended soil retains up to 30 % more water, cutting irrigation needs "
             "during dry spells."),
            ("All Types", "🌡️ Buffers Temperature",
             "Compost acts as a thermal blanket, shielding roots from summer heat "
             "and winter frost extremes."),
            # Balanced
            ("Balanced", "🔥 Thermophilic Hot Pile",
             "A balanced C:N (25–30 : 1) triggers thermophilic bacteria that heat the pile "
             "to 55–65 °C, destroying pathogens and weed seeds."),
            ("Balanced", "⚡ Fast Turnaround",
             "Balanced compost can be ready in as few as 6–8 weeks with regular turning, "
             "producing rich humus quickly."),
            ("Balanced", "🌱 Peak NPK Nutrition",
             "Balanced piles retain the highest levels of Nitrogen, Phosphorus, and Potassium "
             "— the complete plant nutrition package."),
            # Carbon-Rich (Brown)
            ("Carbon-Rich", "🏗️ Rebuilds Soil Structure",
             "High-carbon organic matter binds soil particles into stable aggregates, "
             "improving drainage and aeration in heavy clay soils."),
            ("Carbon-Rich", "🛡️ Long-term Amendment",
             "Carbon materials break down slowly, providing lasting organic matter that "
             "improves soil structure for years."),
            ("Carbon-Rich", "🌾 Excellent Mulch",
             "Carbon-rich compost suppresses weeds, retains moisture, and feeds the soil "
             "gradually when used as a surface mulch."),
            # Nitrogen-Rich (Green)
            ("Nitrogen-Rich", "🚀 Turbo Plant Growth",
             "Nitrogen-rich compost delivers a rapid green boost — nitrogen is the primary "
             "nutrient responsible for vigorous leafy growth."),
            ("Nitrogen-Rich", "🥬 Leafy Veg Heaven",
             "Ideal for heavy feeders: spinach, cabbage, lettuce, and kale thrive in "
             "nitrogen-rich amended beds."),
            ("Nitrogen-Rich", "♻️ Speedy Decomposition",
             "High-nitrogen materials break down fastest, delivering compost quickly when "
             "time is short before the next planting season."),
        ]
        c.executemany(
            "INSERT INTO compost_benefits (scope,title,detail) VALUES (?,?,?)", benefits)

    # ── plant match table ─────────────────────────────────────
    c.execute("""CREATE TABLE IF NOT EXISTS plant_matches (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        pile_type TEXT NOT NULL,
        plant     TEXT NOT NULL,
        emoji     TEXT NOT NULL,
        group_    TEXT NOT NULL,
        why       TEXT NOT NULL,
        tip       TEXT NOT NULL
    )""")
    if c.execute("SELECT COUNT(*) FROM plant_matches").fetchone()[0] == 0:
        plants = [
            # Balanced compost
            ("Balanced","Tomato","🍅","Vegetable",
             "Steady balanced NPK nutrition supports vigorous vines and heavy fruit set.",
             "Apply 5 cm compost around the base; deep-water twice weekly."),
            ("Balanced","Rose","🌹","Flower",
             "Balanced nutrients fuel strong canes and prolific blooming season-long.",
             "Mix compost into planting hole; top-dress monthly in the growing season."),
            ("Balanced","Cucumber","🥒","Vegetable",
             "Rich balanced compost drives rapid vine growth and high fruit yield.",
             "Apply a thick compost mulch layer to lock in soil moisture."),
            ("Balanced","Strawberry","🍓","Fruit",
             "Balanced nutrition gives sweet, abundant berries with great shelf life.",
             "Top-dress after harvest to replenish nutrients for next season."),
            ("Balanced","Sweet Basil","🌿","Herb",
             "Balanced nutrients boost aromatic oil production and lush leaf coverage.",
             "Light compost top-dressing every 3 weeks during the growing season."),
            ("Balanced","Bell Pepper","🫑","Vegetable",
             "Balanced compost prevents blossom drop and supports full fruit development.",
             "Work compost 20 cm deep before transplanting seedlings."),
            # Carbon-Rich
            ("Carbon-Rich","Carrot","🥕","Vegetable",
             "Loose carbon-rich soil lets roots grow straight and deep without forking.",
             "Avoid fresh manure; use well-matured carbon compost to prevent forked roots."),
            ("Carbon-Rich","Garlic","🧄","Vegetable",
             "Well-drained carbon compost prevents the bulb rot garlic is prone to.",
             "Plant cloves tip-up in carbon-amended beds in autumn."),
            ("Carbon-Rich","Potato","🥔","Vegetable",
             "Improved soil structure lets tubers expand freely without nitrogen excess.",
             "Hill carbon compost up around stems as plants grow to boost yield."),
            ("Carbon-Rich","Cactus & Succulent","🌵","Ornamental",
             "Excellent drainage of carbon compost prevents root rot in drought plants.",
             "Mix carbon compost with coarse sand 1:1 for perfect succulent mix."),
            ("Carbon-Rich","Lavender","💜","Herb",
             "Carbon-rich, well-drained compost mimics lavender's native rocky soil.",
             "Avoid nitrogen-rich amendments; lavender thrives lean."),
            # Nitrogen-Rich
            ("Nitrogen-Rich","Spinach","🥬","Vegetable",
             "High nitrogen drives rapid, lush leaf production — spinach's whole purpose.",
             "Top-dress with nitrogen-rich compost every 2 weeks for continuous harvest."),
            ("Nitrogen-Rich","Lettuce","🥗","Vegetable",
             "Nitrogen boosts fast, tender leaf growth for crispy salad harvests.",
             "Sow directly into nitrogen-rich beds; keep consistently moist."),
            ("Nitrogen-Rich","Corn","🌽","Grain",
             "A heavy nitrogen feeder — rich compost replaces chemical N fertilisers.",
             "Side-dress with compost when plants reach knee height."),
            ("Nitrogen-Rich","Banana","🍌","Fruit",
             "Bananas are voracious feeders; nitrogen-rich compost sustains fast growth.",
             "Apply generous amounts around the base monthly during the growing season."),
            ("Nitrogen-Rich","Sunflower","🌻","Flower",
             "Nitrogen-rich compost drives the rapid tall-stem growth sunflowers are famous for.",
             "Stake at 60 cm; plant in compost-enriched soil for best results."),
            ("Nitrogen-Rich","Lawn Grass","🌿","Lawn",
             "Perfect top-dressing to green up a tired lawn without chemical fertilisers.",
             "Spread thin layer in spring; water in well for fast greening."),
        ]
        c.executemany(
            "INSERT INTO plant_matches (pile_type,plant,emoji,group_,why,tip) VALUES (?,?,?,?,?,?)",
            plants)

    conn.commit()
    conn.close()

# ── cache data loaders ────────────────────────────────────────

@st.cache_data(ttl=60)
def fetch_materials():
    c = _conn()
    df = pd.read_sql("SELECT * FROM organic_materials ORDER BY label", c)
    c.close()
    return df

@st.cache_data(ttl=60)
def fetch_issues():
    c = _conn()
    df = pd.read_sql("SELECT * FROM pile_issues ORDER BY symptom", c)
    c.close()
    return df

@st.cache_data(ttl=60)
def fetch_benefits():
    c = _conn()
    df = pd.read_sql("SELECT * FROM compost_benefits ORDER BY scope, id", c)
    c.close()
    return df

@st.cache_data(ttl=60)
def fetch_plants():
    c = _conn()
    df = pd.read_sql("SELECT * FROM plant_matches ORDER BY pile_type, plant", c)
    c.close()
    return df

def fetch_log():
    c = _conn()
    df = pd.read_sql("SELECT * FROM analysis_log ORDER BY id DESC LIMIT 60", c)
    c.close()
    return df

def save_log(gardener, batch_name, materials, cn_ratio, verdict, green_score):
    c = _conn()
    c.execute(
        """INSERT INTO analysis_log
           (gardener,batch_name,materials,cn_ratio,verdict,green_score,logged_at)
           VALUES (?,?,?,?,?,?,?)""",
        (gardener, batch_name, materials, round(cn_ratio, 2), verdict, green_score,
         datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    )
    c.commit()
    c.close()


# ══════════════════════════════════════════════════════════════
# CALCULATION ENGINE
# ══════════════════════════════════════════════════════════════

def calc_ratio(picks: dict, mat_df: pd.DataFrame):
    """Return (total_carbon, total_nitrogen, cn_ratio)."""
    total_c = total_n = 0.0
    for name, qty in picks.items():
        row = mat_df[mat_df["label"] == name].iloc[0]
        total_c += row["c_val"] * qty
        total_n += row["n_val"] * qty
    if total_n == 0:
        return total_c, 0.0, float("inf")
    return total_c, total_n, total_c / total_n


def classify(cn: float):
    """Return (label, badge_class, pile_type, headline)."""
    if cn == float("inf"):
        return ("⚠️ No Nitrogen Detected", "badge-err",
                "Carbon-Rich", "Add nitrogen-rich greens — nothing can break down yet.")
    if cn < 20:
        return ("🔵 Nitrogen-Heavy", "badge-hi",
                "Nitrogen-Rich", "Too much nitrogen. Your pile may smell. Add browns.")
    if cn <= 35:
        return ("🟢 Perfectly Balanced", "badge-ok",
                "Balanced", "Ideal C:N range! Microbes are thriving. 🎉")
    return ("🟠 Carbon-Heavy", "badge-lo",
            "Carbon-Rich", "Too much carbon. Breakdown will be slow. Add greens.")


def advice(cn: float, mat_df: pd.DataFrame):
    """Return list of actionable tip strings."""
    tips = []
    if cn == float("inf") or cn > 35:
        greens = mat_df[mat_df["kind"] == "Green"]["label"].tolist()[:4]
        tips.append("🌿 **Add nitrogen-rich greens** to energise microbial activity:")
        tips += [f"   ✦ {g}" for g in greens]
        tips.append("💧 Maintain moisture like a wrung sponge (50–60 %).")
        tips.append("🔄 Turn the pile weekly to speed things up.")
    elif cn < 20:
        browns = mat_df[mat_df["kind"] == "Brown"]["label"].tolist()[:4]
        tips.append("🍂 **Add carbon-rich browns** to soak up excess nitrogen:")
        tips += [f"   ✦ {b}" for b in browns]
        tips.append("📐 Target roughly 3 parts browns to 1 part greens by volume.")
        tips.append("🌀 Aerate the pile to reduce ammonia odours.")
    else:
        tips.append("✅ Your mix is spot-on — maintain the great work!")
        tips.append("🔄 Turn every 1–2 weeks to keep oxygen flowing.")
        tips.append("💧 Check moisture weekly; water if the pile feels dry.")
        tips.append("🌡️ Expect the pile to heat up to 55–65 °C at peak activity.")
    return tips


def readiness_estimate(cn: float, n_materials: int) -> int | None:
    """Rough days-to-readiness estimate."""
    if cn == float("inf"):
        return None
    deviation = abs(cn - 27.5)
    base_days = 42 + deviation * 1.4
    variety_bonus = max(0, (5 - n_materials) * 4)
    return int(round(base_days + variety_bonus))


def green_score(cn: float, n_materials: int) -> int:
    """Eco score 0–100."""
    if cn == float("inf"):
        return 10
    ratio_score = max(0, 50 - abs(cn - 27.5) * 1.5)
    variety_score = min(n_materials * 6, 30)
    base = 20
    return min(100, int(base + ratio_score + variety_score))


# ══════════════════════════════════════════════════════════════
# INITIALISE DATABASE
# ══════════════════════════════════════════════════════════════
init_db()
mat_df     = fetch_materials()
issues_df  = fetch_issues()
benefits_df= fetch_benefits()
plants_df  = fetch_plants()


# ══════════════════════════════════════════════════════════════
# SIDEBAR NAVIGATION
# ══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:16px 0 8px;">
        <div style="font-size:3rem;">🌿</div>
        <div style="font-size:1.25rem;font-weight:800;color:#34d399;">GreenPile Studio</div>
        <div style="font-size:0.75rem;color:#6ee7b7;margin-top:2px;">Smart Compost Analyzer v1.0</div>
    </div>
    <hr style="border-color:rgba(52,211,153,0.2);margin:12px 0 20px;">
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["🏠 Pile Analyzer",
         "🌱 Plant Matcher",
         "✨ Compost Benefits",
         "🔧 Troubleshooter",
         "📋 Analysis Log",
         "📖 Composting Guide"],
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border-color:rgba(52,211,153,0.1);margin:20px 0 14px;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:0.75rem;color:rgba(52,211,153,0.45);text-align:center;padding-bottom:8px;">
        Ideal C:N ratio: <b style="color:#34d399;">25–30 : 1</b><br>
        Browns : Greens ≈ <b style="color:#34d399;">3 : 1</b>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# PAGE: PILE ANALYZER  (Home)
# ══════════════════════════════════════════════════════════════
if page == "🏠 Pile Analyzer":

    st.markdown("""
    <div class="hero">
        <h1>🌿 GreenPile Studio</h1>
        <p>Build your perfect compost mix, analyse the Carbon-to-Nitrogen ratio in real time,
        get personalised improvement tips, and track every batch.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Input panel ───────────────────────────────────────────
    st.markdown('<div class="glass"><h3>⚗️ Build Your Compost Mix</h3>', unsafe_allow_html=True)

    col_l, col_r = st.columns([2, 1], gap="large")

    with col_l:
        gardener_name = st.text_input("👤 Your name (optional)", placeholder="e.g. Ravi Sharma")
        batch_label   = st.text_input("🏷️ Batch name (optional)", placeholder="e.g. Spring Mix #1")

        chosen = st.multiselect(
            "🌾 Select organic materials for your pile",
            options=mat_df["label"].tolist(),
            default=["Autumn Leaves", "Vegetable Peels", "Fresh Grass"],
            help="Pick 2–8 materials for the best analysis."
        )

    with col_r:
        st.markdown("**⚖️ Set quantity (kg) per material**")
        quantities = {}
        for mat in chosen:
            quantities[mat] = st.number_input(
                mat, min_value=0.1, max_value=200.0, value=1.0, step=0.1,
                key=f"qty_{mat}"
            )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Analyse button ────────────────────────────────────────
    run_col, _ = st.columns([1, 3])
    with run_col:
        analyse_btn = st.button("🔬 Analyse My Pile →")

    if analyse_btn:
        if not chosen:
            st.warning("⚠️ Please select at least one material.")
        else:
            total_c, total_n, cn = calc_ratio(quantities, mat_df)
            label, badge_cls, pile_type, headline = classify(cn)
            tips_list = advice(cn, mat_df)
            days = readiness_estimate(cn, len(chosen))
            score = green_score(cn, len(chosen))

            # save to log
            save_log(
                gardener_name or "Anonymous",
                batch_label    or "Untitled",
                ", ".join(chosen),
                cn if cn != float("inf") else 9999.0,
                label,
                score
            )

            st.markdown("---")
            st.markdown("### 📊 Analysis Results")

            # Stat pills row
            cn_display = f"{cn:.1f}:1" if cn != float("inf") else "∞ : 1"
            days_display = f"{days}d" if days else "N/A"

            st.markdown(f"""
            <div class="stats-row">
                <div class="stat-pill">
                    <div class="val">{cn_display}</div>
                    <div class="lbl">C:N Ratio</div>
                </div>
                <div class="stat-pill">
                    <div class="val">{total_c:.0f}</div>
                    <div class="lbl">Total Carbon</div>
                </div>
                <div class="stat-pill">
                    <div class="val">{total_n:.1f}</div>
                    <div class="lbl">Total Nitrogen</div>
                </div>
                <div class="stat-pill">
                    <div class="val">{days_display}</div>
                    <div class="lbl">Est. Ready In</div>
                </div>
                <div class="stat-pill">
                    <div class="val">{score}/100</div>
                    <div class="lbl">Eco Score</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Status badge + headline
            st.markdown(
                f'<span class="badge {badge_cls}">{label}</span>'
                f'<p style="color:#d1fae5;margin-top:10px;">{headline}</p>',
                unsafe_allow_html=True
            )

            # Eco score bar
            st.markdown(f"**🌿 Eco Score: {score}/100**")
            st.progress(score / 100)

            # Improvement tips
            st.markdown("#### 💡 Personalised Recommendations")
            glass_tips = '<div class="glass"><h3>📝 Action Plan</h3>'
            for t in tips_list:
                glass_tips += f"<p style='color:#a7f3d0;margin-bottom:6px;'>{'<b>' if ':' in t[:6] else ''}{t}{'</b>' if ':' in t[:6] else ''}</p>"
            glass_tips += "</div>"
            st.markdown(glass_tips, unsafe_allow_html=True)

            # Material breakdown table
            st.markdown("#### 📋 Material Breakdown")
            breakdown_rows = []
            for mat, qty in quantities.items():
                row = mat_df[mat_df["label"] == mat].iloc[0]
                breakdown_rows.append({
                    "Material": mat,
                    "Qty (kg)": qty,
                    "Kind": row["kind"],
                    "Carbon": round(row["c_val"] * qty, 1),
                    "Nitrogen": round(row["n_val"] * qty, 2),
                })
            st.dataframe(pd.DataFrame(breakdown_rows), use_container_width=True, hide_index=True)

            # Pile type badge for plant/benefit cross-links
            st.info(f"🌿 Your compost type is **{pile_type}** — visit **Plant Matcher** or **Compost Benefits** for tailored advice.")


# ══════════════════════════════════════════════════════════════
# PAGE: PLANT MATCHER
# ══════════════════════════════════════════════════════════════
elif page == "🌱 Plant Matcher":

    st.markdown("""
    <div class="hero">
        <h1>🌱 Plant Matcher</h1>
        <p>Discover which plants thrive with each compost type — filter by compost category or plant group.</p>
    </div>
    """, unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        type_filter = st.selectbox(
            "🌿 Compost type",
            ["All Types", "Balanced", "Carbon-Rich", "Nitrogen-Rich"]
        )
    with col_b:
        group_opts = ["All Groups"] + sorted(plants_df["group_"].unique().tolist())
        group_filter = st.selectbox("🪴 Plant group", group_opts)

    # apply filters
    view = plants_df.copy()
    if type_filter != "All Types":
        view = view[view["pile_type"] == type_filter]
    if group_filter != "All Groups":
        view = view[view["group_"] == group_filter]

    st.markdown(f"<p style='color:#6ee7b7;'>Showing <b>{len(view)}</b> plant match(es)</p>", unsafe_allow_html=True)

    cols = st.columns(2)
    for i, (_, row) in enumerate(view.iterrows()):
        with cols[i % 2]:
            st.markdown(f"""
            <div class="rec-card">
                <h4>{row['emoji']} {row['plant']}</h4>
                <span class="chip">{row['pile_type']} Compost</span>
                <span class="chip" style="background:rgba(99,102,241,0.2);color:#a5b4fc;">{row['group_']}</span>
                <p><b>Why it works:</b> {row['why']}</p>
                <p style="margin-top:8px;">🌿 <b>Care tip:</b> {row['tip']}</p>
            </div>
            """, unsafe_allow_html=True)

    # Quick-reference comparison table
    st.markdown("---")
    st.markdown("### 📊 Compost Type Snapshot")
    snap = pd.DataFrame({
        "Type":         ["Balanced", "Carbon-Rich", "Nitrogen-Rich"],
        "C:N Range":    ["20–35 : 1", "> 35 : 1",   "< 20 : 1"],
        "Ready In":     ["6–8 weeks", "3–6 months",  "4–6 weeks"],
        "Best Plants":  ["Tomatoes, roses, peppers, herbs",
                         "Carrots, garlic, succulents, lavender",
                         "Spinach, lettuce, corn, bananas, lawn"],
        "Nutrient Level":["High & balanced","Low N","High N"],
    })
    st.dataframe(snap, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════
# PAGE: COMPOST BENEFITS
# ══════════════════════════════════════════════════════════════
elif page == "✨ Compost Benefits":

    st.markdown("""
    <div class="hero">
        <h1>✨ Compost Benefits</h1>
        <p>Explore how different compost types improve soil health, the environment, and your harvest.</p>
    </div>
    """, unsafe_allow_html=True)

    scope_tabs = st.tabs(["🌍 Universal", "⚖️ Balanced", "🍂 Carbon-Rich", "🥬 Nitrogen-Rich"])
    scope_map  = {
        0: "All Types",
        1: "Balanced",
        2: "Carbon-Rich",
        3: "Nitrogen-Rich",
    }

    for tab_idx, tab in enumerate(scope_tabs):
        with tab:
            scope_rows = benefits_df[benefits_df["scope"] == scope_map[tab_idx]]
            for _, row in scope_rows.iterrows():
                st.markdown(f"""
                <div class="glass">
                    <h3>{row['title']}</h3>
                    <p>{row['detail']}</p>
                </div>
                """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# PAGE: TROUBLESHOOTER
# ══════════════════════════════════════════════════════════════
elif page == "🔧 Troubleshooter":

    st.markdown("""
    <div class="hero">
        <h1>🔧 Pile Troubleshooter</h1>
        <p>Something off with your compost? Select a symptom and get a targeted fix.</p>
    </div>
    """, unsafe_allow_html=True)

    symptom = st.selectbox("🚨 What symptom are you seeing?", issues_df["symptom"].tolist())

    if symptom:
        row = issues_df[issues_df["symptom"] == symptom].iloc[0]
        st.markdown(f"""
        <div class="alert-box">
            <b>Symptom:</b> {row['symptom']}<br><br>
            <b>🔎 Root Cause:</b><br>{row['root_cause']}<br><br>
            <b>✅ Recommended Fix:</b><br>{row['fix']}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📚 Full Troubleshooting Reference")
    st.dataframe(
        issues_df[["symptom","root_cause","fix"]].rename(columns={
            "symptom":    "Symptom",
            "root_cause": "Root Cause",
            "fix":        "Fix",
        }),
        use_container_width=True, height=380, hide_index=True
    )


# ══════════════════════════════════════════════════════════════
# PAGE: ANALYSIS LOG
# ══════════════════════════════════════════════════════════════
elif page == "📋 Analysis Log":

    st.markdown("""
    <div class="hero">
        <h1>📋 Analysis Log</h1>
        <p>Every batch you analyse is saved here. Track your composting journey over time.</p>
    </div>
    """, unsafe_allow_html=True)

    log_df = fetch_log()

    if log_df.empty:
        st.info("No analyses saved yet. Head to **Pile Analyzer** to run your first batch! 🌿")
    else:
        # Summary metrics
        valid = log_df[log_df["cn_ratio"] < 9999]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📊 Total Batches",   len(log_df))
        c2.metric("👥 Unique Gardeners", log_df["gardener"].nunique())
        if not valid.empty:
            c3.metric("📈 Avg C:N Ratio", f"{valid['cn_ratio'].mean():.1f}:1")
            c4.metric("🌿 Avg Eco Score", f"{log_df['green_score'].mean():.0f}/100")

        st.markdown("<br>", unsafe_allow_html=True)

        # Display table
        show = log_df[["logged_at","gardener","batch_name","materials","cn_ratio","verdict","green_score"]].copy()
        show["cn_ratio"] = show["cn_ratio"].apply(
            lambda x: "∞:1" if x >= 9999 else f"{x:.1f}:1"
        )
        show.columns = ["Time","Gardener","Batch","Materials Used","C:N Ratio","Verdict","Eco Score"]
        st.dataframe(show, use_container_width=True, height=400, hide_index=True)


# ══════════════════════════════════════════════════════════════
# PAGE: COMPOSTING GUIDE
# ══════════════════════════════════════════════════════════════
elif page == "📖 Composting Guide":

    st.markdown("""
    <div class="hero">
        <h1>📖 Composting Guide</h1>
        <p>Everything you need to know about composting — from the biology to the bin.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="learn-block">
        <h4>🌍 What Is Composting?</h4>
        <p>Composting is the controlled biological decomposition of organic matter by microorganisms
        (bacteria, fungi, actinomycetes) into a stable, humus-rich soil amendment.<br><br>
        The end product — <b>compost</b> — improves soil structure, feeds plants, suppresses disease,
        and diverts waste from landfill where it would otherwise produce methane, a potent greenhouse gas. 🌿</p>
    </div>

    <div class="learn-block">
        <h4>⚖️ The C:N Ratio Explained</h4>
        <p>The Carbon-to-Nitrogen ratio is the single most critical factor in successful composting.</p>
        <ul>
            <li><b>Ideal range: 25 : 1 – 30 : 1</b> — microbes thrive, pile heats to 55–65 °C</li>
            <li><b>Too much carbon (> 35:1)</b> — decomposition crawls; microbes starve for nitrogen</li>
            <li><b>Too much nitrogen (< 20:1)</b> — ammonia smell; anaerobic conditions develop</li>
        </ul>
        <p>Simple rule of thumb: <b>3 parts browns to 1 part greens</b> by volume.</p>
    </div>

    <div class="learn-block">
        <h4>🍂 Browns vs Greens</h4>
        <p>
        <b>Browns (Carbon-rich):</b> Dry leaves, cardboard, straw, sawdust, newspaper, wood chips.<br>
        <b>Greens (Nitrogen-rich):</b> Vegetable peels, fruit scraps, fresh grass, coffee grounds, food waste.<br><br>
        When in doubt, layer: one part green, then three parts brown. Repeat until the bin is full.
        </p>
    </div>

    <div class="learn-block">
        <h4>🔑 The 4 Pillars of a Healthy Pile</h4>
        <ol>
            <li><b>C:N Ratio</b> — target 25–30:1</li>
            <li><b>Moisture</b> — like a wrung-out sponge (50–60 % water)</li>
            <li><b>Aeration</b> — turn every 1–2 weeks to keep oxygen flowing</li>
            <li><b>Particle Size</b> — smaller pieces = faster breakdown</li>
        </ol>
    </div>

    <div class="learn-block">
        <h4>📅 Composting Timeline</h4>
        <ul>
            <li><b>Week 1–2:</b> Pile heats up; mesophilic bacteria dominate</li>
            <li><b>Week 2–4:</b> Thermophilic phase (55–70 °C); pathogens and weed seeds destroyed</li>
            <li><b>Week 4–8:</b> Temperature drops; curing phase begins</li>
            <li><b>Week 8–12:</b> Mature, dark, crumbly compost — ready to use! 🌱</li>
        </ul>
    </div>

    <div class="learn-block">
        <h4>🚫 What NOT to Compost</h4>
        <ul>
            <li>Meat, fish, bones — attract pests and create odours</li>
            <li>Dairy products — same issues as above</li>
            <li>Diseased plants — can spread disease back to the garden</li>
            <li>Pet waste — contains harmful pathogens</li>
            <li>Treated or painted wood — releases toxins</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📋 Full Material Reference Database")
    ref = mat_df[["label","c_val","n_val","kind"]].copy()
    ref.columns = ["Material","Carbon Value","Nitrogen Value","Type"]
    st.dataframe(ref, use_container_width=True, height=420, hide_index=True)


# ══════════════════════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════════════════════
st.markdown("""
<div class="footer">
    🌿 GreenPile Studio &nbsp;|&nbsp; Smart Compost Analyzer
    &nbsp;·&nbsp; Built with Python · Streamlit · SQLite
    &nbsp;·&nbsp; Happy Composting! 🌍
</div>
""", unsafe_allow_html=True)
