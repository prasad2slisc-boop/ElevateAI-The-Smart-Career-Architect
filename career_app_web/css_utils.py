import streamlit as st

def load_custom_css():
    st.markdown("""
        <style>
        /* ── FONTS & RESET ── */
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Serif+Display&display=swap');
        
        :root {
            --primary: #2563EB;
            --primary-dark: #1E40AF;
            --slate-900: #0F172A;
            --slate-50: #F8FAFC;
            --white: #FFFFFF;
            --success: #10B981;
        }

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif !important;
            color: #334155;
        }

        .stApp {
            background: var(--slate-50);
            background-image: radial-gradient(at 0% 0%, rgba(37,99,235,0.05) 0px, transparent 50%);
        }

        header, footer, #MainMenu, .stDeployButton { visibility: hidden; }
        .block-container { padding: 2rem 2rem 3rem !important; max-width: 1200px; }

        h1 { font-family: 'DM Serif Display', serif !important; font-size: 2.2rem !important; color: var(--slate-900); }
        h2, h3 { font-weight: 700 !important; color: var(--slate-900); letter-spacing: -0.5px; }

        /* ── TOASTS ── */
        div[data-testid="stToast"] {
            background-color: var(--slate-900) !important;
            color: var(--white) !important;
            border-left: 6px solid var(--success) !important;
            border-radius: 8px !important;
            padding: 16px 20px !important;
        }
        
        div[data-testid="stToast"] div {
            font-size: 0.95rem !important;
            font-weight: 600 !important;
            color: #F1F5F9 !important;
        }

        /* ── BUTTONS (Fixed Spacing & Removed Uppercase) ── */
        div.stButton > button {
            border-radius: 8px !important;
            font-weight: 700 !important;
            /* text-transform: uppercase !important;  <-- REMOVED THIS */
            letter-spacing: 0.5px !important;
            padding: 0.5rem 1rem !important; /* Reduced padding slightly to fit better */
            transition: all 0.2s ease-in-out !important;
            border: none !important;
        }

        div.stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%) !important;
            color: white !important;
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.3) !important;
        }
        div.stButton > button[kind="primary"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 15px rgba(37, 99, 235, 0.4) !important;
        }

        div.stButton > button[kind="secondary"] {
            background: white !important;
            color: #475569 !important;
            border: 1px solid #CBD5E1 !important;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05) !important;
        }
        div.stButton > button[kind="secondary"]:hover {
            border-color: var(--primary) !important;
            color: var(--primary) !important;
            background: #F8FAFC !important;
        }

        /* Download Button */
        div.stDownloadButton > button {
            background: white !important;
            color: var(--slate-900) !important;
            border: 1px solid #CBD5E1 !important;
            font-weight: 600 !important;
        }

        /* ── CARDS ── */
        div[data-testid="stVerticalBlockBorderWrapper"],
        div[data-testid="stMetric"],
        div[data-testid="stExpander"] {
            background: white !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04) !important;
        }

        div[data-testid="stMetricValue"] {
            font-family: 'DM Serif Display', serif !important;
            font-size: 2rem !important;
            color: var(--primary-dark) !important;
        }

        /* ── INPUTS ── */
        input, textarea, select, div[data-baseweb="select"] > div {
            border-radius: 8px !important;
            border: 1px solid #CBD5E1 !important;
            background-color: white !important;
        }
        input:focus, textarea:focus, div[data-baseweb="select"]:focus-within > div {
            border-color: var(--primary) !important;
            box-shadow: 0 0 0 3px rgba(37,99,235,0.1) !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 20px;
            background: transparent !important;
            border-bottom: 2px solid #E2E8F0 !important;
            margin-bottom: 1.5rem;
        }
        .stTabs [data-baseweb="tab"] {
            font-weight: 600 !important;
            color: #64748B !important;
            border: none !important;
            background: transparent !important;
        }
        .stTabs [aria-selected="true"] {
            color: var(--primary) !important;
            border-bottom: 3px solid var(--primary) !important;
        }
        
        /* ============================================================
           AUTOMOTIVE LOGIN PAGE (GLASSMORPHISM)
        ============================================================ */
        
        /* The container holding the auth form */
        .auth-container {
            background: rgba(15, 23, 42, 0.6) !important; /* Dark frosted glass */
            backdrop-filter: blur(16px) !important;
            -webkit-backdrop-filter: blur(16px) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 24px !important;
            padding: 2.2rem !important;
            margin-top: 3.2rem !important;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5) !important;
            color: white !important;
        }

        /* Make text inside auth white */
        .auth-container h2, .auth-container h3, .auth-container p, .auth-container label {
            color: #F8FAFC !important;
        }

        /* Specialized sleek inputs for the dark login */
        .auth-container input {
            background: rgba(0, 0, 0, 0.2) !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            color: white !important;
        }
        .auth-container input:focus {
            border-color: #3B82F6 !important;
            background: rgba(0, 0, 0, 0.4) !important;
        }

        /* Hide Streamlit's default empty elements on the auth page */
        [data-testid="stVerticalBlock"] > [style*="flex-direction: column;"] > [data-testid="stVerticalBlock"] {
            gap: 0 !important;
        }
        /* Side hero and social buttons for the auth area */
        .auth-hero {
            padding: 1.2rem 1.2rem 1.2rem 1.2rem;
            border-radius: 16px;
            background: linear-gradient(135deg, rgba(99,102,241,0.08), rgba(16,185,129,0.03));
            margin-bottom: 1rem;
            display:flex;
            align-items:center;
            justify-content:space-between;
        }
        .social-row { display:flex; gap:12px; margin-top:10px; }
        .social-btn {
            display:inline-flex; align-items:center; gap:8px; padding:8px 12px; border-radius:10px; font-weight:700;
            background: white; color: #0F172A; border: 1px solid #E6E7EB;
        }
        .social-btn.google { background: linear-gradient(90deg,#FFFFFF,#F8FAFC); }
        .social-btn.linkedin { background: linear-gradient(90deg,#0A66C2,#0A58A8); color: white; }

        .avatar-circle {
            width:72px; height:72px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;
            font-weight:800; color:white; font-size:20px; margin-bottom:8px;
            background: linear-gradient(135deg,#3B82F6 0%, #06B6D4 100%);
            box-shadow: 0 6px 18px rgba(2,6,23,0.2);
            margin-top:18px !important;
        }

        /* Subtle animated accent */
        @keyframes accentPulse { 0% { transform: translateY(0) } 50% { transform: translateY(-6px) } 100% { transform: translateY(0) } }
        .accent-pulse { animation: accentPulse 3s ease-in-out infinite; }
        /* tighten spacing in the auth side column so the avatar aligns with fields */
        .auth-container .stMarkdown { margin-bottom: 0 !important; }
        </style>
    """, unsafe_allow_html=True)