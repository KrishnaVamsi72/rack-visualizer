"""
Rack Visualizer — Streamlit App
Accepts scanner input, manual entry, supports multiple rack types,
Close Rack, and Print functionality.
"""

import streamlit as st
import random
from datetime import datetime

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Rack Visualizer",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Constants ─────────────────────────────────────────────────────────────────
TOTAL_SLOTS = 72
COLS = 12

RACK_TYPES = {
    "SN":   {"label": "Standard",    "color": "#2563eb", "bg": "#eff6ff", "border": "#93c5fd", "prefix": "SN-SMPL-"},
    "XAUS": {"label": "Extended",    "color": "#16a34a", "bg": "#f0fdf4", "border": "#86efac", "prefix": "XAUS-SMPL-"},
    "QC":   {"label": "QC Control",  "color": "#7c3aed", "bg": "#faf5ff", "border": "#c4b5fd", "prefix": "QC-SMPL-"},
    "CTRL": {"label": "Control",     "color": "#ea580c", "bg": "#fff7ed", "border": "#fdba74", "prefix": "CTRL-SMPL-"},
    "CAL":  {"label": "Calibration", "color": "#0d9488", "bg": "#f0fdfa", "border": "#5eead4", "prefix": "CAL-SMPL-"},
}

SCAN_ERRORS = [
    "Barcode checksum mismatch — rescan required.",
    "Label unreadable — possible damage or smearing.",
    "Sample ID not found in LIMS database.",
    "Duplicate sample detected — already registered in slot.",
    "Sample type does not match rack format.",
    "Barcode symbology not supported.",
    "Read timeout — scanner lost signal.",
]

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Sidebar */
section[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e2e2e2; }
section[data-testid="stSidebar"] * { color: #111 !important; }

/* Main background */
.stApp { background: #f6f6f6; }

/* Header strip */
.rack-header {
    background: white; border: 1px solid #e2e2e2;
    border-radius: 10px; padding: 1rem 1.25rem;
    margin-bottom: 1rem;
    display: flex; align-items: center; gap: 1rem;
}
.rack-header h2 { margin: 0; font-size: 1.2rem; font-weight: 700; }
.rack-id-badge {
    font-family: 'JetBrains Mono', monospace; font-weight: 700;
    font-size: 1rem; padding: 0.25rem 0.75rem;
    border-radius: 6px; border: 1.5px solid;
}
.rack-error-banner {
    background: #fef2f2; border: 1px solid #fecaca;
    border-radius: 8px; padding: 0.6rem 0.9rem;
    color: #b91c1c; font-size: 0.85rem;
    display: flex; align-items: center; gap: 0.5rem;
    margin-bottom: 0.75rem;
}

/* Stat cards */
.stat-card {
    background: white; border: 1px solid #e2e2e2;
    border-radius: 8px; padding: 0.85rem 0.75rem;
    text-align: center;
}
.stat-val { font-size: 1.8rem; font-weight: 700; line-height: 1; font-family: 'JetBrains Mono', monospace; }
.stat-lbl { font-size: 0.62rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.7px; color: #999; margin-top: 0.2rem; }

/* Progress bar */
.prog-bg { background: #f0f0f0; border-radius: 999px; height: 6px; overflow: hidden; margin-bottom: 4px; }
.prog-fill { height: 6px; border-radius: 999px; transition: width 0.4s ease; }

/* Grid card */
.grid-card {
    background: white; border: 1px solid #e2e2e2;
    border-radius: 10px; padding: 1.25rem;
}

/* Slot cells */
.slot-cell {
    width: 100%; aspect-ratio: 1; border-radius: 6px; border: 1.5px solid;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    font-family: 'JetBrains Mono', monospace; font-size: 0.62rem; font-weight: 600;
    cursor: default; transition: transform 0.1s;
    position: relative;
}
.slot-empty  { background: #f6f6f6; border-color: #e2e2e2; color: #ccc; }
.slot-error  { background: #fef2f2; border-color: #f87171; color: #dc2626; animation: errBorder 1.8s infinite; }
@keyframes errBorder { 0%,100%{border-color:#f87171} 50%{border-color:#dc2626} }

/* Scan feedback banner */
.scan-ok  { background:#f0fdf4; border:1px solid #bbf7d0; border-radius:8px; padding:0.5rem 0.85rem; color:#15803d; font-size:0.82rem; margin-bottom:0.5rem; display:flex; align-items:center; gap:0.5rem; }
.scan-err { background:#fef2f2; border:1px solid #fecaca; border-radius:8px; padding:0.5rem 0.85rem; color:#b91c1c; font-size:0.82rem; margin-bottom:0.5rem; display:flex; align-items:center; gap:0.5rem; }

/* Error log */
.error-log-item {
    background: #fef2f2; border: 1px solid #fecaca;
    border-radius: 6px; padding: 0.5rem 0.7rem; margin-bottom: 0.4rem;
}
.error-time { font-family:'JetBrains Mono',monospace; color:#dc2626; font-size:0.65rem; }
.error-slot { float:right; color:#555; font-size:0.65rem; font-weight:600; }
.error-id   { font-family:'JetBrains Mono',monospace; font-size:0.7rem; font-weight:600; color:#111; margin-top:0.1rem; }
.error-msg  { font-size:0.72rem; color:#7f1d1d; margin-top:0.1rem; }

/* Legend */
.legend { display:flex; flex-wrap:wrap; gap:0.5rem; margin-top:0.5rem; }
.legend-pill { display:flex; align-items:center; gap:0.4rem; background:white; border:1px solid #e2e2e2; border-radius:999px; padding:0.2rem 0.65rem; font-size:0.72rem; font-weight:500; color:#444; }
.leg-dot { width:9px; height:9px; border-radius:2px; display:inline-block; }

/* Closed rack banner */
.closed-banner { background:#fff7ed; border:1px solid #fdba74; border-radius:8px; padding:0.65rem 1rem; color:#92400e; font-weight:600; font-size:0.9rem; margin-bottom:0.75rem; }

/* Sidebar buttons */
.stButton > button { border-radius:8px !important; font-weight:600 !important; transition:all 0.15s !important; }
.stButton > button:hover { transform:translateY(-1px) !important; }
.stTextInput > div > input { font-family:'JetBrains Mono',monospace !important; font-size:0.9rem !important; border-radius:8px !important; }

/* Print styles */
@media print {
    section[data-testid="stSidebar"], .stApp > header, .element-container:has(.stButton), .scan-ok, .scan-err { display:none !important; }
    .grid-card { border:none !important; padding:0 !important; }
    .stApp { background:white !important; }
}
</style>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
def _init():
    defaults = {
        "samples": {},
        "error_log": [],
        "rack_id": "SN-RACK-001",
        "rack_closed": False,
        "last_scan": None,   # {"ok": bool, "msg": str}
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init()


# ── Helpers ───────────────────────────────────────────────────────────────────
def get_rack_type(rack_id: str) -> str:
    uid = rack_id.strip().upper()
    for key in RACK_TYPES:
        if uid.startswith(key + "-"):
            return key
    return "UNKNOWN"


def validate_rack_id(rack_id: str) -> str | None:
    t = rack_id.strip()
    if not t:
        return "Rack ID cannot be empty."
    if get_rack_type(t) == "UNKNOWN":
        return f"Unknown rack type. Supported prefixes: {', '.join(RACK_TYPES.keys())}."
    return None


def next_slot() -> int | None:
    for s in range(1, TOTAL_SLOTS + 1):
        if s not in st.session_state.samples:
            return s
    return None


def process_scan(barcode: str, force_error: bool = False):
    slot = next_slot()
    if slot is None:
        st.session_state.last_scan = {"ok": False, "msg": "Rack is full — all 72 slots scanned."}
        return

    rtype = get_rack_type(st.session_state.rack_id)
    tdef  = RACK_TYPES.get(rtype, RACK_TYPES["SN"])
    sid   = barcode.strip() if barcode.strip() else f"{tdef['prefix']}{random.randint(1000,9999)}"
    is_err = force_error or (random.random() < 0.06)
    err_msg = random.choice(SCAN_ERRORS) if is_err else None
    status  = "error" if is_err else "ok"

    st.session_state.samples[slot] = {
        "id": sid, "type": rtype, "status": status,
        "error_msg": err_msg, "time": datetime.now().strftime("%H:%M:%S"),
    }

    if is_err:
        st.session_state.error_log.insert(0, {
            "time": datetime.now().strftime("%H:%M:%S"),
            "slot": slot, "id": sid, "msg": err_msg,
        })
        st.session_state.last_scan = {"ok": False, "msg": f"Slot {slot} — {err_msg}"}
    else:
        st.session_state.last_scan = {"ok": True, "msg": f"Slot {slot} — {sid} scanned OK."}


def mock_scan_all():
    while next_slot() is not None:
        rtype = get_rack_type(st.session_state.rack_id)
        tdef  = RACK_TYPES.get(rtype, RACK_TYPES["SN"])
        process_scan(f"{tdef['prefix']}{random.randint(1000,9999)}")


def reset_rack():
    st.session_state.samples   = {}
    st.session_state.error_log = []
    st.session_state.rack_closed = False
    st.session_state.last_scan   = None


def slot_html(slot_num: int) -> str:
    s = st.session_state.samples.get(slot_num)
    rtype = get_rack_type(st.session_state.rack_id)

    if s is None:
        cls   = "slot-empty"
        icon  = "○"
        title = f"Slot {slot_num} — Empty"
        style = ""
    elif s["status"] == "error":
        cls   = "slot-error"
        icon  = "✕"
        title = f"Slot {slot_num} | {s['id']} | ⚠ {s['error_msg']}"
        style = ""
    else:
        tdef  = RACK_TYPES.get(s["type"], RACK_TYPES["SN"])
        cls   = ""
        icon  = "✓"
        title = f"Slot {slot_num} | {s['id']} | {tdef['label']} | {s['time']}"
        style = (
            f"background:{tdef['bg']};border-color:{tdef['border']};"
            f"color:{tdef['color']};"
        )

    return (
        f'<div class="slot-cell {cls}" style="{style}" title="{title}">'
        f'{slot_num}<br>{icon}</div>'
    )


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🧪 Rack Visualizer")
    st.markdown("---")

    # Rack ID
    new_rack = st.text_input(
        "Rack ID",
        value=st.session_state.rack_id,
        placeholder="e.g. SN-RACK-001",
        help="Prefixes: SN, XAUS, QC, CTRL, CAL",
        disabled=st.session_state.rack_closed,
    )
    rack_err = validate_rack_id(new_rack)
    if rack_err:
        st.markdown(
            f'<div class="rack-error-banner">⚠️ {rack_err}</div>',
            unsafe_allow_html=True,
        )
    elif new_rack != st.session_state.rack_id:
        st.session_state.rack_id = new_rack
        reset_rack()
        st.rerun()

    rtype = get_rack_type(st.session_state.rack_id)
    tdef  = RACK_TYPES.get(rtype)
    if tdef:
        st.markdown(
            f"**Type:** <span style='color:{tdef['color']};font-weight:700'>"
            f"{rtype} — {tdef['label']}</span>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown("**Type:** <span style='color:#dc2626'>Unknown</span>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### Scanner Input")

    # Barcode scanner field
    scanned = st.text_input(
        "Scan barcode (press Enter to submit)",
        value="",
        key="scanner_field",
        placeholder="Point scanner here or type…",
        disabled=st.session_state.rack_closed or bool(rack_err) or next_slot() is None,
        label_visibility="collapsed",
    )
    if scanned:
        process_scan(scanned)
        st.rerun()

    st.caption("📡 Each scan or Enter keystroke submits automatically.")

    # Manual entry
    st.markdown("**Manual Sample ID**")
    col_m1, col_m2 = st.columns([3, 1])
    with col_m1:
        manual_id = st.text_input(
            "Manual ID", label_visibility="collapsed",
            placeholder="Type sample ID…",
            disabled=st.session_state.rack_closed or bool(rack_err) or next_slot() is None,
            key="manual_id_input",
        )
    with col_m2:
        if st.button("Add", disabled=not manual_id or st.session_state.rack_closed or bool(rack_err)):
            process_scan(manual_id)
            st.rerun()

    st.markdown("---")

    # Mock test
    if st.button(
        "🧫  Run Mock Test",
        use_container_width=True,
        disabled=st.session_state.rack_closed or bool(rack_err) or next_slot() is None,
        type="primary",
    ):
        with st.spinner("Running mock scan…"):
            mock_scan_all()
        st.rerun()

    st.markdown("")

    # Close Rack
    col_c, col_p = st.columns(2)
    with col_c:
        if st.button(
            "🔒 Close Rack",
            use_container_width=True,
            disabled=st.session_state.rack_closed or len(st.session_state.samples) == 0,
        ):
            st.session_state.rack_closed = True
            st.session_state.last_scan = {
                "ok": True,
                "msg": f"Rack {st.session_state.rack_id} closed — "
                       f"{len(st.session_state.samples)} slots recorded.",
            }
            st.rerun()

    with col_p:
        st.markdown(
            """<button onclick="window.print()" style="
                width:100%;padding:0.45rem;border-radius:8px;
                border:1px solid #e2e2e2;background:white;
                font-size:0.82rem;font-weight:600;cursor:pointer;
                font-family:Inter,sans-serif;
            ">🖨️ Print</button>""",
            unsafe_allow_html=True,
        )

    st.markdown("")
    if st.button("🔄 Reset", use_container_width=True):
        reset_rack()
        st.rerun()

    st.markdown("---")

    # Legend
    st.markdown("**Rack Types**")
    legend_html = '<div class="legend">'
    legend_html += '<div class="legend-pill"><span class="leg-dot" style="background:#e2e2e2;border:1px solid #ccc"></span> Empty</div>'
    for key, td in RACK_TYPES.items():
        legend_html += f'<div class="legend-pill"><span class="leg-dot" style="background:{td["color"]}"></span> {key}</div>'
    legend_html += '<div class="legend-pill"><span class="leg-dot" style="background:#dc2626"></span> Error</div>'
    legend_html += "</div>"
    st.markdown(legend_html, unsafe_allow_html=True)


# ── Main area ─────────────────────────────────────────────────────────────────
samples     = st.session_state.samples
ok_count    = sum(1 for s in samples.values() if s["status"] == "ok")
err_count   = sum(1 for s in samples.values() if s["status"] == "error")
total       = len(samples)
remaining   = TOTAL_SLOTS - total
pct_total   = int(total / TOTAL_SLOTS * 100)

# Closed banner
if st.session_state.rack_closed:
    st.markdown(
        f'<div class="closed-banner">🔒 Rack Closed — '
        f'{total} slots recorded ({ok_count} OK, {err_count} errors). '
        f'Reset to start a new rack.</div>',
        unsafe_allow_html=True,
    )

# Rack header
rtype  = get_rack_type(st.session_state.rack_id)
tdef   = RACK_TYPES.get(rtype)
color  = tdef["color"] if tdef else "#dc2626"
label  = tdef["label"] if tdef else "Unknown"
st.markdown(f"""
<div class="rack-header">
  <span style="font-size:1.6rem">🧬</span>
  <div>
    <h2>Rack Visualizer</h2>
    <span style="font-size:0.8rem;color:#777">Physical Slot Layout Map</span>
  </div>
  <div style="flex:1"></div>
  <div class="rack-id-badge" style="color:{color};border-color:{color}40;background:{tdef['bg'] if tdef else '#fef2f2'}">
    {st.session_state.rack_id or "—"}
  </div>
  <span style="font-size:0.78rem;color:{color};font-weight:600;background:{tdef['bg'] if tdef else '#fef2f2'};
    padding:0.2rem 0.6rem;border-radius:999px;border:1px solid {color}40">
    {label}
  </span>
</div>
""", unsafe_allow_html=True)

# Last scan feedback
if st.session_state.last_scan:
    ls = st.session_state.last_scan
    cls = "scan-ok" if ls["ok"] else "scan-err"
    ico = "✅" if ls["ok"] else "⚠️"
    st.markdown(
        f'<div class="{cls}">{ico} {ls["msg"]}</div>',
        unsafe_allow_html=True,
    )

# Stat cards
c1, c2, c3, c4 = st.columns(4)
cards = [
    (c1, total,     "#2563eb", "Total"),
    (c2, ok_count,  "#16a34a", "OK"),
    (c3, err_count, "#dc2626", "Errors"),
    (c4, remaining, "#555555", "Remaining"),
]
for col, val, clr, lbl in cards:
    with col:
        st.markdown(f"""<div class="stat-card">
          <div class="stat-val" style="color:{clr}">{val}</div>
          <div class="stat-lbl">{lbl}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

# Progress
pct_ok  = int(ok_count  / TOTAL_SLOTS * 100)
pct_err = int(err_count / TOTAL_SLOTS * 100)
st.markdown(f"""
<div style="background:white;border:1px solid #e2e2e2;border-radius:10px;padding:0.9rem 1.1rem;margin-bottom:0.85rem">
  <div style="display:flex;justify-content:space-between;font-size:0.78rem;font-weight:600;margin-bottom:0.35rem">
    <span style="color:#555">Overall Progress</span>
    <span style="color:#2563eb">{total} / {TOTAL_SLOTS} ({pct_total}%)</span>
  </div>
  <div class="prog-bg"><div class="prog-fill" style="width:{pct_total}%;background:#2563eb"></div></div>
  <div style="display:flex;gap:2rem;margin-top:0.6rem">
    <div>
      <div style="display:flex;justify-content:space-between;font-size:0.7rem;font-weight:600;margin-bottom:0.2rem">
        <span style="color:#555">OK</span><span style="color:#16a34a">{pct_ok}%</span>
      </div>
      <div class="prog-bg" style="width:160px"><div class="prog-fill" style="width:{pct_ok}%;background:#16a34a"></div></div>
    </div>
    <div>
      <div style="display:flex;justify-content:space-between;font-size:0.7rem;font-weight:600;margin-bottom:0.2rem">
        <span style="color:#555">Errors</span><span style="color:#dc2626">{pct_err}%</span>
      </div>
      <div class="prog-bg" style="width:160px"><div class="prog-fill" style="width:{pct_err}%;background:#dc2626"></div></div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# Slot grid
st.markdown(f"""
<div class="grid-card">
  <div style="font-weight:700;font-size:0.9rem;color:#111;margin-bottom:0.85rem">
    Physical Layout — {TOTAL_SLOTS} Slots ({COLS} × {TOTAL_SLOTS // COLS})
  </div>
  <div style="display:grid;grid-template-columns:repeat({COLS},1fr);gap:5px">
    {''.join(slot_html(i) for i in range(1, TOTAL_SLOTS + 1))}
  </div>
  <p style="font-size:0.68rem;color:#aaa;text-align:center;margin-top:0.75rem">
    💡 Hover over a slot to see sample details and error messages
  </p>
</div>
""", unsafe_allow_html=True)

# Error log
if st.session_state.error_log:
    st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)
    with st.expander(f"⚠️ Scan Error Log ({len(st.session_state.error_log)} entries)", expanded=True):
        for entry in st.session_state.error_log[:30]:
            st.markdown(f"""
<div class="error-log-item">
  <span class="error-time">{entry['time']}</span>
  <span class="error-slot">Slot {entry['slot']}</span>
  <div class="error-id">{entry['id']}</div>
  <div class="error-msg">⚠ {entry['msg']}</div>
</div>""", unsafe_allow_html=True)

# Sample detail table
if samples:
    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    with st.expander("📋 Scanned Sample Details", expanded=False):
        rows = []
        for slot_num in sorted(samples.keys()):
            s = samples[slot_num]
            td = RACK_TYPES.get(s["type"], {})
            rows.append({
                "Slot": slot_num,
                "Sample ID": s["id"],
                "Type": f"{s['type']} — {td.get('label', '')}",
                "Status": "✅ OK" if s["status"] == "ok" else "❌ Error",
                "Error Message": s.get("error_msg") or "—",
                "Time": s["time"],
            })
        st.dataframe(rows, use_container_width=True, hide_index=True)
