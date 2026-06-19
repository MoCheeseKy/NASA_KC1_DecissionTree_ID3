import streamlit as st

def load_css():
    st.markdown("""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded');

    :root{
        --bg:#020617;
        --surface:#0f172a;
        --surface-2:#111827;
        --border:#1e293b;

        --primary:#8b5cf6;
        --secondary:#6366f1;
        --success:#10b981;

        --text:#f8fafc;
        --muted:#94a3b8;
    }

    html, body, [class*="css"]{
        font-family:'Inter',sans-serif;
    }

    .stApp{
        background:
        radial-gradient(
            circle at top right,
            rgba(139,92,246,.08),
            transparent 35%
        ),
        #020617;
    }

    /* =======================================
       GLOBAL
    ======================================= */

    #MainMenu{
        visibility:hidden;
    }

    footer{
        visibility:hidden;
    }

    header{
        visibility:hidden;
    }

    section[data-testid="stSidebar"]{
        display:none;
    }

    /* =======================================
       HERO
    ======================================= */

    .hero-section{
        padding-top:1rem;
        margin-bottom:2rem;
    }

    .hero-badge{
        display:inline-flex;
        align-items:center;

        padding:.45rem .9rem;

        border-radius:999px;

        background:rgba(139,92,246,.15);

        border:1px solid rgba(139,92,246,.25);

        color:#c4b5fd;

        font-size:.8rem;
        font-weight:700;

        letter-spacing:.05em;
    }

    .hero-title{
        margin-top:1rem;

        font-size:4rem;
        font-weight:800;

        color:white;

        letter-spacing:-0.04em;

        line-height:1.05;
    }

    .hero-subtitle{
        margin-top:.75rem;

        color:#94a3b8;

        font-size:1.15rem;

        max-width:850px;
    }

    .hero-meta{
        display:flex;
        gap:10px;

        flex-wrap:wrap;

        margin-top:1.5rem;
    }

    .hero-meta-item{
        padding:.55rem .9rem;

        border-radius:999px;

        background:#0f172a;

        border:1px solid #1e293b;

        color:#cbd5e1;

        font-size:.85rem;

        font-weight:500;
    }

    /* =======================================
       BEST MODEL
    ======================================= */

    .best-model-banner{

        position:relative;

        overflow:hidden;

        padding:2rem;

        border-radius:28px;

        background:
        linear-gradient(
            135deg,
            #7c3aed,
            #4f46e5
        );

        margin-bottom:2rem;

        display:flex;

        justify-content:space-between;

        align-items:center;
    }

    .best-model-banner::before{

        content:"";

        position:absolute;

        width:350px;
        height:350px;

        border-radius:50%;

        top:-150px;
        right:-100px;

        background:rgba(255,255,255,.08);
    }

    .best-label{
        font-size:.8rem;

        font-weight:700;

        letter-spacing:.12em;

        opacity:.9;
    }

    .best-title{

        margin-top:.5rem;

        font-size:2rem;

        font-weight:800;

        color:white;
    }

    .best-desc{

        margin-top:.75rem;

        color:rgba(255,255,255,.85);

        font-size:1rem;
    }

    .best-stats{

        display:flex;

        gap:2rem;

        z-index:2;
    }

    .best-stat{

        text-align:center;
    }

    .best-stat-label{

        display:block;

        color:rgba(255,255,255,.8);

        font-size:.8rem;
    }

    .best-stat-value{

        display:block;

        margin-top:.35rem;

        font-size:1.8rem;

        font-weight:800;

        color:white;
    }

    /* =======================================
       SECTION TITLE
    ======================================= */

    .section-title{

        display:flex;

        align-items:center;

        gap:12px;

        margin-bottom:1rem;

        color:white;

        font-size:1.2rem;

        font-weight:700;
    }

    .material-symbols-rounded{

        color:#a78bfa;

        font-size:24px;

        font-variation-settings:
        'FILL' 1,
        'wght' 500,
        'GRAD' 0,
        'opsz' 24;
    }

    /* =======================================
       METRIC CARDS
    ======================================= */

    div[data-testid="metric-container"]{

        background:#0f172a;

        border:1px solid #1e293b;

        border-radius:24px;

        padding:1.5rem;

        box-shadow:
        0 0 0 1px rgba(255,255,255,.02),
        0 10px 25px rgba(0,0,0,.25);

        transition:.25s;
    }

    div[data-testid="metric-container"]:hover{

        transform:translateY(-4px);

        border-color:#312e81;
    }

    div[data-testid="metric-container"] label{

        color:#94a3b8;

        font-weight:600;
    }

    div[data-testid="metric-container"] div[data-testid="stMetricValue"]{

        color:white;

        font-size:2rem;

        font-weight:800;
    }

    /* =======================================
       BENTO CARD (Glassmorphic)
    ======================================= */

    [data-testid="stVerticalBlockBorderWrapper"]{

        position:relative;

        overflow:hidden;

        background: rgba(15, 23, 42, 0.4) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;

        border: 1px solid rgba(255, 255, 255, 0.05) !important;

        border-radius:24px !important;

        padding:1.5rem !important;

        box-shadow:
        0 4px 6px -1px rgba(0,0,0,.1),
        0 2px 4px -1px rgba(0,0,0,.06),
        0 0 0 1px rgba(255,255,255,.02) inset !important;

        transition:all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }

    [data-testid="stVerticalBlockBorderWrapper"]::before{

        content:"";

        position:absolute;

        top:0;
        left:0;
        right:0;

        height:1px;

        background:
        linear-gradient(
            90deg,
            transparent,
            rgba(139,92,246,.5),
            transparent
        );
    }

    [data-testid="stVerticalBlockBorderWrapper"]:hover{

        transform:translateY(-4px);

        border-color: rgba(139, 92, 246, 0.3) !important;
        
        box-shadow:
        0 20px 25px -5px rgba(0,0,0,.25),
        0 10px 10px -5px rgba(0,0,0,.1),
        0 0 0 1px rgba(139,92,246,.1) inset !important;
    }

    /* Metric Cards Glassmorphic */
    div[data-testid="metric-container"]{
        background: rgba(15, 23, 42, 0.4);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,.1), 0 0 0 1px rgba(255,255,255,.02) inset;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    div[data-testid="metric-container"]:hover{
        transform: translateY(-4px);
        border-color: rgba(139, 92, 246, 0.3);
        box-shadow: 0 10px 15px -3px rgba(0,0,0,.2), 0 0 0 1px rgba(139,92,246,.1) inset;
    }

    </style>
    """, unsafe_allow_html=True)


def section_title(icon, title, size="1.2rem", margin_bottom="1rem"):
    st.markdown(f"""
<div class="section-title" style="margin-bottom:{margin_bottom}; font-size:{size};">
    <span class="material-symbols-rounded" style="font-size:calc({size} * 1.3);">
        {icon}
    </span>
    <span>{title}</span>
</div>
""", unsafe_allow_html=True)


def render_header(title, subtitle):
    st.markdown(f"""
<div class="hero-section">
    <div class="hero-title">
        {title}
    </div>
    <div class="hero-subtitle">
        {subtitle}
    </div>
</div>
""", unsafe_allow_html=True)


def render_best_model_banner(best_row):
    st.markdown(f"""
<div class="best-model-banner">
    <div>
        <div class="best-label">
            BEST MODEL
        </div>
        <div class="best-title">
            {best_row['Experiment']}
        </div>
        <div class="best-desc">
            Highest recall and strongest balance across all evaluated experiments.
        </div>
    </div>
    <div class="best-stats">
        <div class="best-stat">
            <span class="best-stat-label">
                Recall
            </span>
            <span class="best-stat-value">
                {best_row['Recall']*100:.2f}%
            </span>
        </div>
        <div class="best-stat">
            <span class="best-stat-label">
                F1 Score
            </span>
            <span class="best-stat-value">
                {best_row['F1_Score']*100:.2f}%
            </span>
        </div>
        <div class="best-stat">
            <span class="best-stat-label">
                Depth
            </span>
            <span class="best-stat-value">
                {best_row['Actual_Depth']}
            </span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
