from datetime import date

import streamlit as st


def style_background_home():
    st.html("""
    <style>
    .iq-hero {
        position: relative;
        isolation: isolate;
        overflow: hidden;
        display: flex;
        align-items: center;
        min-height: clamp(215px, 26vh, 275px);
        padding: 32px 4.6%;
        margin: 10px 0 8px;
        background: linear-gradient(105deg, #f0f1ff, #e8ebff);
        border: 1px solid #dfe3fb;
        border-radius: 24px;
    }
    .iq-hero .iq-campus {
        position: absolute;
        width: 52%;
        max-height: 98%;
        object-fit: contain;
        object-position: right bottom;
        bottom: 0;
        right: 0;
        z-index: -1;
    }
    .stApp .iq-hero h1 {
        font-size: clamp(32px, 4vw, 48px);
        letter-spacing: -.052em;
        margin-bottom: 12px;
    }
    .iq-hero h1 span { color: var(--iq-accent); }
    .stApp .iq-hero p { color: #525d78; font-size: 18px; }
    .st-key-portal_teacher, .st-key-portal_student {
        padding: clamp(24px, 3vw, 36px);
        height: 100%;
    }
    .stApp .st-key-portals h2 { font-size: 26px; margin: 20px 0 7px; }
    .stApp .st-key-portals p { font-size: 16px; }
    .st-key-portals .stButton { margin-top: 10px; }
    .st-key-portals .stButton button[kind="primary"] {
        min-height: 48px;
        gap: 12px;
        border-radius: 12px;
    }
    .st-key-portal_teacher .stButton button[kind="primary"] {
        background: var(--iq-ink);
        border-color: var(--iq-ink);
    }
    .st-key-portal_teacher .stButton button[kind="primary"]:hover { background: #304166; }
    @media (min-width: 641px) and (max-width: 1110px) {
        .st-key-portals .stHtml p { min-height: 3em; }
    }
    @media (max-width: 850px) {
        .stApp .iq-hero h1 { max-width: 9em; }
        .iq-hero .iq-campus { width: 49%; }
        .stApp .iq-hero p { font-size: 16px; }
    }
    @media (max-width: 640px) {
        .iq-hero { padding: 26px 20px 124px; text-align: center; justify-content: center; }
        .stApp .iq-hero h1 { max-width: none; font-size: 29px; }
        .iq-hero .iq-campus { width: 300px; }
    }
    </style>
    """)


def style_background_dashboard():
    st.html("""
    <style>
    [data-testid="stSidebar"] {
        background: white;
        border-right: 1px solid var(--iq-line);
    }
    [data-testid="stSidebarUserContent"] { padding: 0 8px 24px; }
    .iq-brand, .iq-account strong { color: var(--iq-ink); }
    [data-testid="stSidebar"] hr { border-color: var(--iq-line); margin-block: 6px; }
    [data-testid="stSidebarHeader"] { height: 52px; }
    .iq-account {
        display: flex;
        align-items: center;
        gap: 12px;
        padding-block: 22px;
        border-block: 1px solid var(--iq-line);
        margin: 14px 0 24px;
        overflow-wrap: anywhere;
    }
    .iq-account small { display: block; color: var(--iq-muted); font-size: 14px; }
    .iq-avatar {
        display: grid;
        place-items: center;
        flex: 0 0 42px;
        height: 42px;
        border-radius: 50%;
        color: var(--iq-accent);
        background: #efefff;
        font-weight: 700;
    }
    .iq-nav-label {
        color: var(--iq-muted);
        font-size: 12px;
        letter-spacing: .11em;
        text-transform: uppercase;
        font-weight: 650;
        padding-left: 12px;
    }
    [data-testid="stSidebar"] .stButton button {
        justify-content: flex-start;
        padding: 12px 14px;
        gap: 10px;
    }
    [data-testid="stSidebar"] .stButton button > div {
        justify-content: flex-start;
        text-align: left;
        gap: 10px;
    }
    [data-testid="stSidebar"] .stButton button[kind="primary"] {
        background: #efefff;
        border-color: transparent;
        color: #4538c6;
        box-shadow: none;
    }
    [data-testid="stSidebar"] .stButton button[kind="primary"]:hover {
        background: #e2e1ff;
        color: #362ca4;
    }
    .st-key-sign_in {
        width: min(100%, 530px) !important;
        margin: 0 auto;
        padding: clamp(24px, 3.4vw, 40px);
    }
    .stApp .st-key-sign_in h1 { font-size: 30px; margin: 14px 0 6px; }
    .st-key-sign_in .stFormSubmitButton button { margin-top: 6px; }
    .st-key-sign_in .stButton button[kind="tertiary"] { color: var(--iq-accent); }
    .st-key-subjects [class*="st-key-course_"], .st-key-capture, .st-key-voice {
        padding: 24px;
    }
    .iq-subject { overflow-wrap: anywhere; }
    .stApp .iq-subject h3 { margin: 14px 0; font-size: 21px; }
    .iq-code {
        display: inline-block;
        font-size: 13px;
        font-weight: 650;
        color: var(--iq-accent);
        background: #efefff;
        padding: 4px 10px;
        border-radius: 7px;
        margin-right: 10px;
    }
    .iq-stats {
        display: flex;
        flex-wrap: wrap;
        gap: 12px 24px;
        border-top: 1px solid var(--iq-line);
        padding-top: 16px;
        font-size: 14px;
    }
    .iq-stats strong { color: var(--iq-ink); font-size: 19px; margin-left: 5px; }
    .iq-empty {
        text-align: center;
        padding: 48px 24px;
        background: white;
        border-radius: 16px;
        border: 1px dashed #cbd3e5;
    }
    .stApp .iq-empty h3 { margin-bottom: 6px; }
    .st-key-gallery img { border-radius: 12px; }
    </style>
    """)


def style_base_layout():
    st.html("""
    <style>
    :root {
        --iq-ink: #172541;
        --iq-accent: #5146df;
        --iq-muted: #596781;
        --iq-line: #e0e5ef;
        --iq-font: "Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .stApp, [data-testid="stDialog"] {
        color-scheme: light;
        color: var(--iq-ink);
        font-family: var(--iq-font);
    }
    .stApp { background: #f7f9fd; }
    [data-testid="stHeader"] { background: transparent; pointer-events: none; }
    [data-testid="stAppDeployButton"], [data-testid="stDecoration"],
    [data-testid="stToolbarActions"], #MainMenu { display: none; }
    [data-testid="stExpandSidebarButton"] { pointer-events: auto; background: white; }
    [data-testid="stExpandSidebarButton"] span,
    [data-testid="stSidebarHeader"] button span { color: var(--iq-ink); }
    .stApp:has([data-testid="stExpandSidebarButton"]) [data-testid="stMainBlockContainer"],
    .stApp:has([data-testid="stSidebar"][aria-expanded="false"]) [data-testid="stMainBlockContainer"] {
        padding-top: 64px;
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 1160px;
        padding: clamp(22px, 4vh, 42px) clamp(20px, 4vw, 52px) 24px;
    }
    .stApp :is(h1,h2,h3), [data-testid="stDialog"] :is(h1,h2,h3) {
        font-family: var(--iq-font);
        color: var(--iq-ink);
        letter-spacing: -.035em;
        line-height: 1.2;
        padding: 0;
        margin: 0;
        font-weight: 700;
    }
    .stApp h1 { font-size: clamp(29px, 3vw, 36px); }
    .stApp h2 { font-size: 23px; }
    .stApp h3 { font-size: 19px; margin-bottom: 12px; }
    .stApp :is(.st-key-capture, .st-key-voice) h3 { margin-bottom: 0; }
    .stApp p, .stApp input, [data-testid="stDialog"] p { font-family: var(--iq-font); }
    .stApp .stHtml p, .iq-subject, .iq-footer, .stApp [data-testid="stCaptionContainer"] p,
    [data-testid="stDialog"] [data-testid="stCaptionContainer"] p {
        color: var(--iq-muted);
        margin: 0;
        font-size: 15px;
        line-height: 1.55;
    }
    .stCaption, [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
        opacity: 1;
    }
    [data-testid="stCaptionContainer"] { padding: 4px 0 16px; }
    [data-testid="stDialog"] [data-testid="stCaptionContainer"] { padding: 0 0 6px; }
    .iq-top, .iq-brand, .iq-date, .iq-icon {
        display: flex;
        align-items: center;
    }
    .iq-top { justify-content: space-between; padding: 2px 0 4px; }
    .iq-brand { gap: 10px; font-size: 26px; font-weight: 750; letter-spacing: -.05em; }
    .iq-brand span span { color: var(--iq-accent); }
    .iq-date { gap: 9px; font-size: 14px; font-weight: 500; color: var(--iq-muted); }
    .iq-icon {
        justify-content: center;
        height: 58px;
        width: 58px;
        border-radius: 16px;
        background: #eeedff;
        color: var(--iq-accent);
    }
    .iq-teacher { background: #eaf0fa; color: #28436e; }
    .iq-footer {
        margin-top: 20px;
        padding-top: 20px;
        border-top: 1px solid var(--iq-line);
        font-size: 13px;
        text-align: center;
    }
    .st-key-sign_in, .st-key-portal_student, .st-key-portal_teacher,
    .st-key-capture, .st-key-voice, [class*="st-key-course_"], [data-testid="stMetric"] {
        background: #fff;
        border: 1px solid var(--iq-line);
        border-radius: 20px;
        box-shadow: 0 4px 10px #1d315204, 0 10px 28px #1d315205;
    }
    [data-testid="stMetric"] { padding: 18px 22px; border-radius: 15px; }
    [data-testid="stMetricLabel"] p { color: var(--iq-muted); font-weight: 500; }
    [data-testid="stMetricValue"] {
        color: var(--iq-ink);
        font-size: 32px;
        font-weight: 650;
        letter-spacing: -.04em;
        font-variant-numeric: tabular-nums;
    }
    .stFormSubmitButton button, .stButton button {
        border-radius: 10px;
        min-height: 42px;
        padding: 8px 16px;
        font-family: var(--iq-font);
        color: var(--iq-ink);
        border-color: var(--iq-line);
        background: #fff;
    }
    .stFormSubmitButton button p, .stButton button p { color: inherit; font-size: 15px; font-weight: 600; }
    .stButton button[kind="tertiary"] {
        background: transparent;
        border-color: transparent;
        color: var(--iq-muted);
    }
    .stButton button:hover { background: #f0f2ff; color: #4338ca; border-color: #d5d8ff; }
    .stFormSubmitButton button, .stButton button[kind="primary"] {
        background: var(--iq-accent);
        border-color: var(--iq-accent);
        color: white;
    }
    .stFormSubmitButton button:hover, .stButton button[kind="primary"]:hover { background: #4137c6; }
    :is(.stButton, .stFormSubmitButton) button:focus-visible {
        outline: 3px solid #5146df;
        outline-offset: 3px;
    }
    :is(.stButton, .stFormSubmitButton) button[kind]:disabled {
        background: #edf0f6;
        color: #596781;
        border-color: #d9dfeb;
        opacity: 1;
        cursor: not-allowed;
    }
    [data-testid="stWidgetLabel"] p { font-weight: 550; color: var(--iq-ink); }
    [data-testid="stTextInputRootElement"], .stSelectbox [role="group"] {
        min-height: 44px;
        background: white;
        border: 1px solid #ccd5e5;
        border-radius: 10px;
        color: var(--iq-ink);
    }
    .stTextInput :is(input,button,svg), .stSelectbox :is(input,button,svg) {
        background: transparent;
        color: var(--iq-ink);
        -webkit-text-fill-color: currentColor;
    }
    .stTextInput input::placeholder, .stSelectbox input::placeholder { color: #63718a; opacity: 1; }
    [data-testid="stTextInputRootElement"]:focus-within, .stSelectbox [role="group"]:focus-within {
        border-color: var(--iq-accent);
        box-shadow: 0 0 0 3px #5146df14;
    }
    [data-testid="stDialog"] hr { margin-block: 4px; }
    [data-testid="stDialog"] [role="dialog"] {
        background: white;
        color: var(--iq-ink);
        border-radius: 20px;
        box-shadow: 0 20px 70px #17254130;
    }
    [data-testid="stDialog"] [role="dialog"] h2 { padding: 20px 56px 0 24px; }
    [data-testid="stDialog"] .iq-subject-name {
        font-size: 18px;
        font-weight: 600;
        color: var(--iq-ink);
        overflow-wrap: anywhere;
    }
    [data-testid="stDialog"] .stCode :is(pre,code,span,button) {
        color: var(--iq-ink);
        background: #f1f4fc;
    }
    [data-testid="stDialog"] .stExpander :is(summary,summary p) {
        background: white;
        color: var(--iq-ink);
    }
    [data-testid="stDialog"] [aria-label="Close"],
    [data-testid="stSpinner"] p { color: var(--iq-ink); }

    /* Keep every message legible even with a saved dark Streamlit preference. */
    .stAlert [data-testid="stAlertContainer"] {
        --notice-bg: #eff6ff;
        --notice-border: #bfd9fa;
        --notice-text: #1e4480;
        background: var(--notice-bg);
        color: var(--notice-text);
        border: 1px solid var(--notice-border);
        border-radius: 10px;
        padding: 12px 15px;
        overflow-wrap: anywhere;
    }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
        --notice-bg: #fff1f2;
        --notice-border: #fecdd3;
        --notice-text: #991b32;
    }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
        --notice-bg: #fffbeb;
        --notice-border: #f7db92;
        --notice-text: #804106;
    }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {
        --notice-bg: #ecfdf5;
        --notice-border: #a7e8cd;
        --notice-text: #116043;
    }
    [data-testid="stAlertContainer"] :is([data-testid^="stAlertContent"], p, a) {
        color: var(--notice-text);
        line-height: 1.5;
    }
    .iq-table-hint { display: none; }
    [data-testid="stDataFrame"] { border-radius: 12px; }
    [data-testid="stDataFrame"] canvas { border-radius: 10px; }
    @media (max-width: 640px) {
        .iq-date { display: none; }
        .iq-brand { font-size: 23px; }
        .st-key-sign_in, .st-key-portal_student, .st-key-portal_teacher,
        .st-key-subjects [class*="st-key-course_"], .st-key-capture, .st-key-voice {
            padding: 20px;
        }
        .stApp .st-key-sign_in h1 { font-size: 26px; }
        .stTextInput input, .stSelectbox input { font-size: 16px; }
        .stButton button, .stFormSubmitButton button { min-height: 44px; }
        .iq-code { max-width: 100%; overflow-wrap: anywhere; }
        .stApp:has([data-testid="stSidebar"]) [data-testid="stMainBlockContainer"] {
            padding-top: 64px;
        }
        .stApp h1 { margin-bottom: 10px; }
        .st-key-dashboard_metrics [data-testid="stHorizontalBlock"] {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 8px;
        }
        .st-key-dashboard_metrics [data-testid="stColumn"] { width: 100%; min-width: 0; }
        [data-testid="stMetric"] { padding: 12px 8px; }
        .stSelectbox input { text-overflow: ellipsis; }
        .iq-table-hint {
            display: block;
            color: var(--iq-muted);
            font-size: 14px;
            margin-bottom: 8px;
        }
        .st-key-dashboard_metrics [data-testid="stMetricLabel"] {
            min-height: 38px;
            align-items: flex-start;
        }
        .st-key-dashboard_metrics [data-testid="stMetricLabel"] p {
            font-size: 13px;
            line-height: 1.35;
            white-space: normal;
            overflow-wrap: anywhere;
        }
        [data-testid="stMetricValue"] { font-size: 24px; }
        [data-testid="stMainBlockContainer"] { padding: 32px 18px 18px; }
    }
    </style>
    """)


def empty_state(title, guidance):
    st.html(f'<div class="iq-empty"><h3>{title}</h3><p>{guidance}</p></div>')


def metrics(*items):
    with st.container(key="dashboard_metrics"):
        for column, (label, count) in zip(st.columns(len(items)), items):
            column.metric(label, count)


def footer():
    st.html(f'<div class="iq-footer">© {date.today().year} AttendIQ</div>')
