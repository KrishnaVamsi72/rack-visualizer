"""
Rack Visualizer — Streamlit App
Enter a rack number (SN- or XAUS- prefix) and simulate scanning slots.
"""

import streamlit as st
import random
import time
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Rack Visualizer",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Constants ─────────────────────────────────────────────────────────────────
TOTAL_SLOTS = 72
COLS = 12

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Dark sidebar */
    section[data-testid="stSidebar"] {
        background: #0f172a;
        color: #e2e8f0;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {
        color: #e2e8f0 !important;
    }

    /* Main background */
    .stApp {
        background: #f8fafc;
    }

    /* Header strip */
    .rack-header {
        background: linear-gradient(135deg, #1e3a5f 0%, #1e40af 100%);
        color: white;
        padding: 1.25rem 2rem;
        border-radius: 14px;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 1rem;
        box-shadow: 0 4px 20px rgba(30,64,175,0.3);
    }
    .rack-header h1 {
        margin: 0;
        font-size: 1.6rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .rack-header .rack-id-badge {
        background: rgba(255,255,255,0.15);
        border: 1px solid rgba(255,255,255,0.25);
        border-radius: 8px;
        padding: 0.3rem 0.9rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.1rem;
        font-weight: 700;
        letter-spacing: 1px;
        backdrop-filter: blur(4px);
    }
    .rack-type-sn    { color: #60a5fa; }
    .rack-type-xaus  { color: #34d399; }
    .rack-type-uk    { color: #f87171; }

    /* Slot grid card */
    .grid-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 1px 8px rgba(0,0,0,0.06), 0 0 0 1px rgba(0,0,0,0.04);
    }

    /* Individual slot cells */
    .slot-cell {
        width: 100%;
        aspect-ratio: 1;
        border-radius: 8px;
        border: 2px solid;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-size: 0.7rem;
        font-weight: 600;
        cursor: default;
        transition: transform 0.15s ease;
        font-family: 'JetBrains Mono', monospace;
    }
    .slot-empty   { background:#f1f5f9; border-color:#e2e8f0; color:#94a3b8; }
    .slot-sn      { background:#eff6ff; border-color:#3b82f6; color:#1d4ed8; }
    .slot-xaus    { background:#ecfdf5; border-color:#10b981; color:#047857; }
    .slot-error   { background:#fff1f2; border-color:#ef4444; color:#b91c1c; animation: pulse 1.2s infinite; }
    @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.6} }

    /* Stat cards */
    .stat-card {
        background: white;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        box-shadow: 0 1px 6px rgba(0,0,0,0.06);
        text-align: center;
    }
    .stat-value { font-size: 2rem; font-weight: 700; line-height: 1; }
    .stat-label { font-size: 0.72rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.8px; color: #94a3b8; margin-top: 0.3rem; }

    /* Legend pills */
    .legend { display:flex; gap:0.75rem; flex-wrap:wrap; margin-bottom:1rem; }
    .legend-pill {
        display:flex; align-items:center; gap:0.4rem;
        background:#f8fafc; border:1px solid #e2e8f0;
        border-radius:999px; padding:0.2rem 0.75rem;
        font-size:0.75rem; font-weight:600; color:#475569;
    }
    .dot { width:10px; height:10px; border-radius:3px; display:inline-block; }
    .dot-sn   { background:#3b82f6; }
    .dot-xaus { background:#10b981; }
    .dot-err  { background:#ef4444; }
    .dot-emp  { background:#e2e8f0; border:1px solid #cbd5e1; }

    /* Error log */
    .error-log-item {
        background:#fff1f2; border:1px solid #fecdd3;
        border-radius:8px; padding:0.5rem 0.75rem;
        margin-bottom:0.4rem;
        font-size:0.8rem;
    }
    .error-time { font-family:'JetBrains Mono',monospace; color:#f43f5e; font-size:0.7rem; }
    .error-msg  { color:#881337; font-weight:500; }

    /* Progress bar custom */
    .prog-bar-bg { background:#f1f5f9; border-radius:999px; height:8px; overflow:hidden; }
    .prog-bar-fill { height:8px; border-radius:999px; transition:width 0.4s ease; }

    /* Sidebar buttons */
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.15s ease !important;
    }
    .stButton > button:hover { transform: translateY(-1px); }

    /* Input style */
    .stTextInput > div > input {
        font-family: 'JetBrains Mono', monospace !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        border-radius: 10px !important;
    }

    /* Divider */
    hr { border-color: #1e293b !important; opacity: 0.3; }
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
if "samples" not in st.session_state:
    st.session_state.samples = {}          # slot_num -> {id, type, status}
if "error_log" not in st.session_state:
    st.session_state.error_log = []
if "rack_id" not in st.session_state:
    st.session_state.rack_id = "SN-RACK-001"


# ── Helpers ───────────────────────────────────────────────────────────────────
def rack_type(rack_id: str) -> str:
    uid = rack_id.strip().upper()
    if uid.startswith("XAUS-"):
        return "XAUS"
    elif uid.startswith("SN-"):
        return "SN"
    return "UNKNOWN"


def next_empty_slot() -> int | None:
    for s in range(1, TOTAL_SLOTS + 1):
        if s not in st.session_state.samples:
            return s
    return None


def scan_sample(force_error: bool = False):
    slot = next_empty_slot()
    if slot is None:
        st.warning("Rack is full — all 72 slots scanned.")
        return

    rtype = rack_type(st.session_state.rack_id)
    prefix = "XAUS-SMPL-" if rtype == "XAUS" else "SN-SMPL-"
    sample_id = f"{prefix}{random.randint(1000, 9999)}"
    is_error = force_error or (random.random() < 0.05)
    status = "error" if is_error else "scanned"

    st.session_state.samples[slot] = {
        "id": sample_id,
        "type": rtype,
        "status": status,
    }

    if is_error:
        st.session_state.error_log.insert(0, {
            "time": datetime.now().strftime("%H:%M:%S"),
            "msg": f"Slot {slot}: Invalid barcode — {sample_id}",
        })


def auto_scan_all():
    """Scan all remaining empty slots with a short delay (simulated)."""
    while next_empty_slot() is not None:
        scan_sample()
        time.sleep(0.05)


def reset_rack():
    st.session_state.samples = {}
    st.session_state.error_log = []


def slot_html(slot_num: int) -> str:
    sample = st.session_state.samples.get(slot_num)
    if sample is None:
        cls = "slot-empty"
        icon = "○"
    elif sample["status"] == "error":
        cls = "slot-error"
        icon = "✕"
    elif sample["type"] == "SN":
        cls = "slot-sn"
        icon = "✓"
    elif sample["type"] == "XAUS":
        cls = "slot-xaus"
        icon = "✓"
    else:
        cls = "slot-empty"
        icon = "?"
    return f'<div class="slot-cell {cls}" title="Slot {slot_num}{": " + sample["id"] if sample else " — Empty"}">{slot_num}<br>{icon}</div>'


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧪 Rack Visualizer")
    st.markdown("---")

    # Rack ID input
    new_rack_id = st.text_input(
        "Enter Rack Number",
        value=st.session_state.rack_id,
        placeholder="e.g. SN-RACK-001 or XAUS-RACK-042",
        help="Prefix SN- for Standard, XAUS- for Extended format",
    )
    if new_rack_id != st.session_state.rack_id:
        st.session_state.rack_id = new_rack_id
        reset_rack()
        st.rerun()

    rtype = rack_type(st.session_state.rack_id)
    color = {"SN": "#3b82f6", "XAUS": "#10b981", "UNKNOWN": "#ef4444"}.get(rtype, "#ef4444")
    st.markdown(f"**Rack Type:** <span style='color:{color};font-weight:700'>{rtype}</span>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Scanner Controls")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("📡  Manual Scan", use_container_width=True,
                     disabled=next_empty_slot() is None,
                     help="Scan the next empty slot"):
            scan_sample()
            st.rerun()
    with col2:
        if st.button("⚠️  Force Error", use_container_width=True,
                     disabled=next_empty_slot() is None,
                     help="Scan next slot and force an error"):
            scan_sample(force_error=True)
            st.rerun()

    st.markdown("")

    if st.button("▶️  Auto-Scan All Slots", use_container_width=True,
                 disabled=next_empty_slot() is None,
                 type="primary"):
        with st.spinner("Auto-scanning all slots…"):
            auto_scan_all()
        st.rerun()

    st.markdown("")
    if st.button("🔄  Reset Rack", use_container_width=True):
        reset_rack()
        st.rerun()

    st.markdown("---")
    st.markdown("### Legend")
    st.markdown("""
<div class="legend" style="flex-direction:column;gap:0.4rem;">
  <div class="legend-pill"><span class="dot dot-emp"></span> Empty</div>
  <div class="legend-pill"><span class="dot dot-sn"></span> SN- Format</div>
  <div class="legend-pill"><span class="dot dot-xaus"></span> XAUS- Format</div>
  <div class="legend-pill"><span class="dot dot-err"></span> Error</div>
</div>
""", unsafe_allow_html=True)


# ── Main area ─────────────────────────────────────────────────────────────────
samples = st.session_state.samples
scanned_count = sum(1 for s in samples.values() if s["status"] == "scanned")
error_count   = sum(1 for s in samples.values() if s["status"] == "error")
total_scanned = len(samples)

# Header
rtype = rack_type(st.session_state.rack_id)
type_class = {"SN": "rack-type-sn", "XAUS": "rack-type-xaus"}.get(rtype, "rack-type-uk")
st.markdown(f"""
<div class="rack-header">
  <span style="font-size:2rem;">🧬</span>
  <div>
    <h1>Rack Visualizer</h1>
    <span style="opacity:0.8;font-size:0.85rem;">Physical Slot Layout Map</span>
  </div>
  <div style="flex:1"></div>
  <div class="rack-id-badge {type_class}">{st.session_state.rack_id or "—"}</div>
</div>
""", unsafe_allow_html=True)

# Stat cards
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""<div class="stat-card">
      <div class="stat-value" style="color:#1e40af">{total_scanned}</div>
      <div class="stat-label">Total Scanned</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class="stat-card">
      <div class="stat-value" style="color:#047857">{scanned_count}</div>
      <div class="stat-label">Successful</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""<div class="stat-card">
      <div class="stat-value" style="color:#b91c1c">{error_count}</div>
      <div class="stat-label">Errors</div>
    </div>""", unsafe_allow_html=True)
with c4:
    remaining = TOTAL_SLOTS - total_scanned
    st.markdown(f"""<div class="stat-card">
      <div class="stat-value" style="color:#6b7280">{remaining}</div>
      <div class="stat-label">Remaining</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

# Progress bars
pct_ok  = int(scanned_count / TOTAL_SLOTS * 100)
pct_err = int(error_count   / TOTAL_SLOTS * 100)
pct_tot = int(total_scanned / TOTAL_SLOTS * 100)

st.markdown(f"""
<div style="background:white;border-radius:12px;padding:1rem 1.25rem;box-shadow:0 1px 6px rgba(0,0,0,0.06);margin-bottom:1rem;">
  <div style="display:flex;justify-content:space-between;font-size:0.82rem;font-weight:600;margin-bottom:0.4rem;">
    <span style="color:#475569">Overall Progress</span>
    <span style="color:#1e40af">{total_scanned} / {TOTAL_SLOTS} &nbsp;({pct_tot}%)</span>
  </div>
  <div class="prog-bar-bg">
    <div class="prog-bar-fill" style="width:{pct_tot}%;background:linear-gradient(90deg,#3b82f6,#06b6d4)"></div>
  </div>
  <div style="display:flex;gap:2rem;margin-top:0.75rem;">
    <div>
      <div style="display:flex;justify-content:space-between;font-size:0.76rem;font-weight:600;margin-bottom:0.25rem;">
        <span style="color:#6b7280">Successful</span><span style="color:#047857">{pct_ok}%</span>
      </div>
      <div class="prog-bar-bg" style="width:180px;">
        <div class="prog-bar-fill" style="width:{pct_ok}%;background:#10b981"></div>
      </div>
    </div>
    <div>
      <div style="display:flex;justify-content:space-between;font-size:0.76rem;font-weight:600;margin-bottom:0.25rem;">
        <span style="color:#6b7280">Errors</span><span style="color:#b91c1c">{pct_err}%</span>
      </div>
      <div class="prog-bar-bg" style="width:180px;">
        <div class="prog-bar-fill" style="width:{pct_err}%;background:#ef4444"></div>
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Slot grid ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="grid-card">
  <div style="font-weight:700;font-size:1rem;color:#1e293b;margin-bottom:1rem;">
    Physical Layout Map — {TOTAL_SLOTS} Slots ({COLS} columns × {TOTAL_SLOTS // COLS} rows)
  </div>
  <div style="display:grid;grid-template-columns:repeat({COLS},1fr);gap:6px;">
    {''.join(slot_html(i) for i in range(1, TOTAL_SLOTS + 1))}
  </div>
</div>
""", unsafe_allow_html=True)

# ── Error log ─────────────────────────────────────────────────────────────────
if st.session_state.error_log:
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    with st.expander(f"⚠️ Error Log ({len(st.session_state.error_log)} entries)", expanded=True):
        for entry in st.session_state.error_log[:20]:
            st.markdown(f"""
<div class="error-log-item">
  <span class="error-time">{entry['time']}</span><br>
  <span class="error-msg">❌ {entry['msg']}</span>
</div>""", unsafe_allow_html=True)

# ── Sample detail table ───────────────────────────────────────────────────────
if samples:
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    with st.expander("📋 Scanned Sample Details", expanded=False):
        rows = []
        for slot_num in sorted(samples.keys()):
            s = samples[slot_num]
            rows.append({
                "Slot": slot_num,
                "Sample ID": s["id"],
                "Type": s["type"],
                "Status": "✅ OK" if s["status"] == "scanned" else "❌ Error",
            })
        st.dataframe(rows, use_container_width=True, hide_index=True)
