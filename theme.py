"""
theme.py - PixelGuard stylesheet: Cream #F1EEE8, Deep Teal #0E4F4A, Coral #FF6F5E.
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700;800&display=swap');

/* ── Global ───────────────────────────────────────────────────── */
html, body, .stApp {
    background-color: #F1EEE8 !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
.block-container {
    padding-top: 1.5rem !important;
    max-width: 1100px !important;
}

/* ── Typography ───────────────────────────────────────────────── */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Playfair Display', Georgia, serif !important;
    color: #0E4F4A !important;
}
p, label, li {
    font-family: 'Inter', sans-serif !important;
    color: #0A3B37;
}

/* Restore Material Symbols font explicitly (prevents ligature text bleed) */
[data-testid="stIconMaterial"],
.material-symbols-rounded,
[class*="material-symbols"] {
    font-family: "Material Symbols Rounded", "Material Icons", sans-serif !important;
    font-weight: normal !important;
    font-style: normal !important;
    text-transform: none !important;
    letter-spacing: normal !important;
    font-feature-settings: 'liga' 1 !important;
    -webkit-font-feature-settings: 'liga' 1 !important;
    display: inline-block !important;
    line-height: 1 !important;
}

/* ── Sidebar (Deep Teal - 40%) ────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(195deg, #0A3B37 0%, #0E4F4A 55%, #136B63 100%) !important;
    border-right: none !important;
    box-shadow: 4px 0 24px rgba(14,79,74,0.18);
}
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] h4,
section[data-testid="stSidebar"] div {
    color: #F1EEE8 !important;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(241,238,232,0.12) !important;
    margin: 1rem 0;
}

/* ── Sidebar sliders: White Dragging Line & High-Contrast Thumb ── */
/* 1. Track Bar (line of dragging) -> Crisp WHITE */
section[data-testid="stSidebar"] [data-testid="stSlider"] .react-aria-SliderTrack > div,
section[data-testid="stSidebar"] [data-testid="stSlider"] div[class*="efbyxod5"],
section[data-testid="stSidebar"] [data-testid="stSlider"] [data-baseweb="slider"] > div > div,
section[data-testid="stSidebar"] [data-testid="stSlider"] div[style*="background: linear-gradient"],
section[data-testid="stSidebar"] [data-testid="stSlider"] div[style*="background:linear-gradient"] {
    background: #FFFFFF !important;
    height: 4px !important;
    border-radius: 4px !important;
}

/* Base track container */
section[data-testid="stSidebar"] [data-testid="stSlider"] .react-aria-SliderTrack,
section[data-testid="stSidebar"] [data-testid="stSlider"] [data-baseweb="slider"] {
    background: rgba(255, 255, 255, 0.25) !important;
    border-radius: 4px !important;
}

/* 2. Dragging Thumb (the round handle) */
section[data-testid="stSidebar"] [data-testid="stSlider"] .react-aria-SliderThumb,
section[data-testid="stSidebar"] [data-testid="stSlider"] [role="slider"],
section[data-testid="stSidebar"] [data-testid="stSlider"] div[class*="efbyxod3"] {
    background-color: #FFFFFF !important;
    border: 3px solid #FF6F5E !important;
    width: 18px !important;
    height: 18px !important;
    border-radius: 50% !important;
    box-shadow: 0 0 10px rgba(255, 255, 255, 0.8), 0 2px 8px rgba(0, 0, 0, 0.35) !important;
    cursor: grab !important;
}

section[data-testid="stSidebar"] [data-testid="stSlider"] .react-aria-SliderThumb:active,
section[data-testid="stSidebar"] [data-testid="stSlider"] [role="slider"]:active {
    cursor: grabbing !important;
    transform: scale(1.15) !important;
}

/* 3. Slider Value Numbers (e.g. 90, 0.60, 5, 0.08) */
section[data-testid="stSidebar"] [data-testid="stSlider"] div[class*="efbyxod4"],
section[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stThumbValue"] {
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 13px !important;
    font-family: 'Inter', sans-serif !important;
}

/* 4. Slider Labels (ELA Quality, Match Ratio, etc.) */
section[data-testid="stSidebar"] [data-testid="stSlider"] label,
section[data-testid="stSidebar"] [data-testid="stSlider"] label p {
    color: #F1EEE8 !important;
    font-weight: 600 !important;
    font-size: 14px !important;
}

section[data-testid="stSidebar"] .stTooltipIcon svg {
    fill: rgba(241, 238, 232, 0.7) !important;
}

/* ── Tabs (Active tab white text, Inactive tab teal text) ──────── */
[data-testid="stTabs"] [data-baseweb="tab-list"],
.stTabs [data-baseweb="tab-list"] {
    background-color: #E5E0D8;
    border-radius: 14px;
    padding: 5px;
    gap: 4px;
    border: 1px solid rgba(14, 79, 74, 0.05);
}

/* Inactive tabs */
[data-testid="stTab"],
.stTabs [data-baseweb="tab"] {
    background-color: transparent !important;
    border-radius: 10px !important;
    padding: 10px 20px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    transition: all 0.25s ease !important;
    border: none !important;
}

[data-testid="stTab"] *,
[data-testid="stTab"] p,
[data-testid="stTab"] span,
.stTabs [data-baseweb="tab"] *,
.stTabs [data-baseweb="tab"] p,
.stTabs [data-baseweb="tab"] span {
    color: #0E4F4A !important;
    font-weight: 500 !important;
}

[data-testid="stTab"]:hover,
.stTabs [data-baseweb="tab"]:hover {
    background-color: rgba(14, 79, 74, 0.08) !important;
}

/* Active tab button background */
[data-testid="stTab"][aria-selected="true"],
[data-testid="stTab"][data-selected="true"],
.stTabs [data-testid="stTab"][aria-selected="true"],
.stTabs [data-testid="stTab"][data-selected="true"] {
    background-color: #0E4F4A !important;
    box-shadow: 0 2px 10px rgba(14, 79, 74, 0.28) !important;
    border-radius: 10px !important;
}

/* Active tab text - FORCE PURE WHITE on all children */
[data-testid="stTab"][aria-selected="true"] *,
[data-testid="stTab"][data-selected="true"] *,
.stTabs [data-testid="stTab"][aria-selected="true"] *,
.stTabs [data-testid="stTab"][data-selected="true"] *,
[data-testid="stTab"][aria-selected="true"] p,
[data-testid="stTab"][data-selected="true"] p,
.stTabs [data-testid="stTab"][aria-selected="true"] p,
.stTabs [data-testid="stTab"][data-selected="true"] p,
[data-testid="stTab"][aria-selected="true"] span,
[data-testid="stTab"][data-selected="true"] span,
.stTabs [data-testid="stTab"][aria-selected="true"] span,
.stTabs [data-testid="stTab"][data-selected="true"] span {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

/* Remove default Streamlit tab underlines and highlights */
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

/* ── Buttons (Coral accent) ───────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #FF6F5E 0%, #E5584A 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 12px 28px !important;
    font-weight: 600 !important;
    font-size: 15px !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 4px 14px rgba(255,111,94,0.3);
    transition: all 0.3s ease !important;
}
.stButton > button * { color: #FFFFFF !important; }
.stButton > button:hover {
    background: linear-gradient(135deg, #E5584A 0%, #D14D3E 100%) !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(255,111,94,0.4) !important;
}

/* ── File Uploader Styling (Clean & Modern) ────────────────────── */
[data-testid="stFileUploader"] {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
}

[data-testid="stFileUploader"] > label {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    color: #0E4F4A !important;
    margin-bottom: 8px !important;
}

/* Dropzone container */
[data-testid="stFileUploaderDropzone"] {
    background-color: #FAF8F5 !important;
    border: 2px dashed rgba(14, 79, 74, 0.25) !important;
    border-radius: 16px !important;
    padding: 26px 24px !important;
    transition: all 0.25s ease !important;
    text-align: center !important;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #0E4F4A !important;
    background-color: rgba(14, 79, 74, 0.03) !important;
}

/* Browse / Upload button inside dropzone */
[data-testid="stFileUploaderDropzone"] button {
    background: linear-gradient(135deg, #0E4F4A 0%, #14655E 100%) !important;
    color: #F1EEE8 !important;
    border: none !important;
    border-radius: 9px !important;
    padding: 10px 22px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    letter-spacing: 0.01em !important;
    box-shadow: 0 2px 8px rgba(14, 79, 74, 0.2) !important;
    transition: all 0.2s ease !important;
    min-height: 40px !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 8px !important;
}

[data-testid="stFileUploaderDropzone"] button:hover {
    background: linear-gradient(135deg, #14655E 0%, #0A3B37 100%) !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(14, 79, 74, 0.3) !important;
}

[data-testid="stFileUploaderDropzone"] button * {
    color: #F1EEE8 !important;
    fill: #F1EEE8 !important;
}

/* File format instructions */
[data-testid="stFileUploaderDropzoneInstructions"] {
    color: #0A3B37 !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    opacity: 0.7 !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] * {
    color: #0A3B37 !important;
}

/* ── Metric Cards ─────────────────────────────────────────────── */
[data-testid="stMetric"] {
    background-color: #FAF8F5;
    border: 1px solid #E5E0D8;
    border-radius: 14px !important;
    padding: 20px !important;
    box-shadow: 0 1px 4px rgba(14,79,74,0.06);
    transition: all 0.25s ease;
}
[data-testid="stMetric"]:hover {
    box-shadow: 0 4px 16px rgba(14,79,74,0.1);
    transform: translateY(-2px);
}
[data-testid="stMetricValue"] {
    color: #FF6F5E !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important;
}
[data-testid="stMetricLabel"] {
    color: #0E4F4A !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    font-size: 0.72rem !important;
    letter-spacing: 0.06em;
}

/* ── Slider (main area) ───────────────────────────────────────── */
.stSlider [role="slider"] {
    background-color: #FF6F5E !important;
    border: 2px solid white !important;
}

/* ── Divider ──────────────────────────────────────────────────── */
hr { border-color: #E5E0D8 !important; }

/* ── Images ───────────────────────────────────────────────────── */
[data-testid="stImage"] {
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(14,79,74,0.06);
    transition: box-shadow 0.3s ease;
}
[data-testid="stImage"]:hover {
    box-shadow: 0 4px 16px rgba(14,79,74,0.12);
}
[data-testid="stImage"] > div > p {
    color: #1A6B64 !important;
    text-align: center;
    font-size: 13px !important;
    font-weight: 500 !important;
}

/* ── Scrollbar ────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #F1EEE8; }
::-webkit-scrollbar-thumb { background: #E5E0D8; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #1A6B64; }

/* ── Alerts ───────────────────────────────────────────────────── */
.stAlert {
    border-radius: 10px !important;
    border: none !important;
}

/* ── Animations ───────────────────────────────────────────────── */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ══ Effects ══════════════════════════════════════════════════ */
[data-testid="stFileUploaderDropzone"] button path[fill="none"] { fill: none !important; }
.stApp {
    background-image:
        radial-gradient(circle at 12% 8%, rgba(255,111,94,0.13), transparent 38%),
        radial-gradient(circle at 88% 22%, rgba(14,79,74,0.13), transparent 42%),
        linear-gradient(rgba(14,79,74,0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(14,79,74,0.035) 1px, transparent 1px);
    background-size: auto, auto, 34px 34px, 34px 34px;
    background-attachment: fixed;
}
header[data-testid="stHeader"] { background: transparent !important; }

.pg-hero {
    position: relative; overflow: hidden; border-radius: 24px; padding: 28px 24px 24px;
    text-align: center; margin-bottom: 16px;
    background: linear-gradient(120deg, #0A3B37, #0E4F4A, #136B63, #0E4F4A, #0A3B37);
    background-size: 300% 100%;
    animation: pgDrift 14s ease-in-out infinite, fadeIn .6s ease-out;
    box-shadow: 0 18px 44px rgba(14,79,74,0.28);
}
.pg-hero::before, .pg-hero::after {
    content: ""; position: absolute; border-radius: 50%; filter: blur(38px); pointer-events: none;
}
.pg-hero::before { width: 220px; height: 220px; background: rgba(255,111,94,0.42); top: -90px; right: -30px;
    animation: pgFloat 9s ease-in-out infinite; }
.pg-hero::after { width: 180px; height: 180px; background: rgba(241,238,232,0.16); bottom: -90px; left: -30px;
    animation: pgFloat 11s ease-in-out infinite reverse; }
.pg-hero h1 { color: #F1EEE8 !important; font-size: clamp(1.8rem, 6vw, 2.3rem) !important; margin: 6px 0 0; padding: 0; line-height: 1.2; }
.pg-hero p { color: #F1EEE8 !important; opacity: .82; max-width: 560px; margin: 8px auto 0; }
.pg-logo { width: 62px; height: 62px; border-radius: 15px; box-shadow: 0 0 0 0 rgba(255,111,94,.6);
    animation: pgPulse 2.8s ease-out infinite; }
.pg-chips { display: flex; justify-content: center; flex-wrap: wrap; gap: 10px; margin-top: 18px; }
.pg-chip { color: #F1EEE8; border: 1px solid rgba(241,238,232,.28); background: rgba(241,238,232,.09);
    border-radius: 50px; padding: 5px 15px; font-size: 12px; font-weight: 600; backdrop-filter: blur(6px);
    transition: transform .2s, background .2s, border-color .2s; }
.pg-chip:hover { transform: translateY(-3px); background: rgba(255,111,94,.3); border-color: #FF6F5E; }

.pg-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin: 18px 0; }
.pg-card { background: rgba(250,248,245,.82); border: 1px solid #E5E0D8; border-radius: 18px; padding: 20px;
    backdrop-filter: blur(8px); transition: transform .25s, box-shadow .25s, border-color .25s;
    animation: fadeIn .5s ease-out both; }
.pg-card:nth-child(2) { animation-delay: .08s; } .pg-card:nth-child(3) { animation-delay: .16s; }
.pg-card:nth-child(4) { animation-delay: .24s; }
.pg-card:hover { transform: translateY(-6px); border-color: #FF6F5E; box-shadow: 0 14px 30px rgba(14,79,74,.14); }
.pg-card b { display: block; color: #0E4F4A; font-size: 15px; margin-bottom: 6px; }
.pg-card span { color: #0A3B37; font-size: 13px; opacity: .72; line-height: 1.5; }
.pg-num { display: inline-flex; width: 30px; height: 30px; border-radius: 9px; align-items: center;
    justify-content: center; background: #FF6F5E; color: #fff; font-weight: 700; margin-bottom: 12px; }

.pg-scan { position: relative; max-width: 420px; margin: 14px auto; border-radius: 16px; overflow: hidden;
    border: 2px solid #0E4F4A; }
.pg-scan img { display: block; width: 100%; filter: saturate(.7); }
.pg-scan::after { content: ""; position: absolute; left: 0; right: 0; height: 70px;
    background: linear-gradient(180deg, transparent, rgba(255,111,94,.55), #FF6F5E);
    animation: pgScan 1.4s linear infinite; }

.pg-verdict { --accent: #0E4F4A; display: flex; flex-wrap: wrap; gap: 26px; align-items: center;
    border-radius: 22px; padding: 26px 30px; margin: 18px 0; background: rgba(250,248,245,.9);
    border: 1.5px solid var(--accent); box-shadow: 0 12px 34px rgba(14,79,74,.12);
    animation: pgPop .55s cubic-bezier(.2,1.3,.4,1); }
.pg-verdict.bad { --accent: #FF6F5E; }
.pg-verdict.review { border: 2px dashed #FF6F5E; }
.pg-verdict.review .pg-badge { background: #F1EEE8; color: #FF6F5E; border: 3px solid #FF6F5E; }
.pg-badge { width: 74px; height: 74px; border-radius: 50%; background: var(--accent); color: #fff;
    display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700; }
.pg-verdict.bad .pg-badge { animation: pgPulse 1.8s ease-out infinite; }
.pg-verdict .body { flex: 1; min-width: 240px; }
.pg-verdict h2 { margin: 0; padding: 0; color: var(--accent) !important; font-size: 1.6rem !important; }
.pg-verdict ul { margin: 8px 0 0; padding-left: 18px; font-size: 13px; }
.pg-stat { text-align: center; min-width: 96px; }
.pg-stat strong { display: block; font-size: 28px; color: var(--accent); line-height: 1.1; }
.pg-stat small { font-size: 10px; letter-spacing: .1em; text-transform: uppercase; color: #0A3B37; opacity: .55; }

[data-testid="stImage"]:hover { transform: translateY(-4px); }
[data-testid="stImage"] { transition: transform .25s ease, box-shadow .25s ease; }
.stDownloadButton > button { background: #0E4F4A !important; border: none !important; border-radius: 10px !important;
    transition: transform .2s, background .2s !important; width: 100%; }
.stDownloadButton > button * { color: #F1EEE8 !important; }
.stDownloadButton > button:hover { background: #FF6F5E !important; transform: translateY(-2px); }

@keyframes pgDrift { 0%,100% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } }
@keyframes pgFloat { 0%,100% { transform: translate(0,0); } 50% { transform: translate(-30px,34px); } }
@keyframes pgPulse { 0% { box-shadow: 0 0 0 0 rgba(255,111,94,.55); } 75%,100% { box-shadow: 0 0 0 16px rgba(255,111,94,0); } }
@keyframes pgScan { from { top: -70px; } to { top: 100%; } }
@keyframes pgPop { from { opacity: 0; transform: scale(.94) translateY(14px); } to { opacity: 1; transform: none; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }

/* ══ Spacing and small screens ════════════════════════════════ */
.pg-verdict h2 { line-height: 1.3; }
.pg-verdict li { line-height: 1.5; }
.pg-stats { display: flex; gap: 22px; }
[data-testid="stRadio"] [role="radiogroup"] { column-gap: 18px; row-gap: 6px; }
[data-testid="stTabs"] [data-baseweb="tab-list"], [data-testid="stTabs"] [role="tablist"] { overflow-x: auto; scrollbar-width: none; }
[data-testid="stTab"] { flex: 0 0 auto; white-space: nowrap; }
@media (max-width: 640px) {
    .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
    .pg-hero { padding: 22px 16px 18px; }
    .pg-chip { font-size: 11px; padding: 4px 11px; }
    .pg-verdict { padding: 20px; gap: 14px; }
    .pg-verdict .body { min-width: 100%; }
    .pg-badge { width: 56px; height: 56px; font-size: 26px; }
    [data-testid="stTab"] { padding: 8px 12px !important; }
}
.block-container { padding-top: 3.25rem !important; }
[data-testid="stFileUploaderDropzone"] { flex-wrap: wrap !important; row-gap: 8px; }
[data-testid="stFileUploaderDropzone"] > * { min-width: 0; max-width: 100%; }
[data-testid="stFileUploaderDropzoneInstructions"] span { white-space: normal !important; }
</style>
"""
