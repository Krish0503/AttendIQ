from base64 import b64encode
from datetime import date
from html import escape

import streamlit as st


def _image(svg, css_class=""):
    """Embed our static artwork locally as images supported by st.html."""
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    encoded = b64encode(svg.encode()).decode("ascii")
    return f'<img class="{css_class}" alt="" src="data:image/svg+xml;base64,{encoded}">'


_LOGO = _image("""<svg viewBox="0 0 40 40" width="40" height="40" aria-hidden="true">
        <rect width="40" height="40" rx="12" fill="#5146df"/>
        <path d="M8 29 18 10h4l5 9M29 24l3 5" fill="none" stroke="white"
              stroke-width="3.7" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="m15.5 24 5 5 12-14" fill="none" stroke="#c7ceff"
              stroke-width="3.7" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""")
_BRAND = f"""
<div class="iq-brand">
    {_LOGO}
    <span>Attend<span>IQ</span></span>
</div>
"""

_ICONS = {
    "student": """
        <path d="m2 12 14-7 14 7-14 7z" fill="currentColor" fill-opacity=".09"/>
        <path d="M7 15v7c5 4 13 4 18 0v-7M29 13v8"/>
        <circle cx="29" cy="23" r="1" fill="currentColor"/>
    """,
    "teacher": """
        <path d="M5 11V5h24v17H18M13 10h10m-6 5h4"/>
        <circle cx="9" cy="16" r="3.5"/>
        <path d="M2 27v-1a7 5 0 0 1 14 0v1m-2-5 6-5"/>
    """,
}


def role_icon(role):
    color = "#5146df" if role == "student" else "#28436e"
    svg = f"""<svg viewBox="0 0 32 32" width="32" height="32" stroke="currentColor"
             stroke-width="2" stroke-linecap="round" stroke-linejoin="round"
             fill="none" aria-hidden="true">{_ICONS[role]}</svg>"""
    icon = _image(svg.replace("currentColor", color))
    return f'<div class="iq-icon iq-{role}">{icon}</div>'


def _campus():
    """Local, decorative artwork for the portal and sign-in pages."""
    windows = "".join(
        f'<path d="M{x} {y}v-13a5 5 0 0 1 10 0v13z" fill="#666ac1"/>'
        f'<path d="M{x+5} {y}v-17m-5 6h10" stroke="#ccd1ff" stroke-width="1.4"/>'
        for x in (145, 167, 189, 211, 233, 373, 395, 417, 439, 461)
        for y in (177, 209)
    )
    columns = "".join(
        f'<path d="M{x} 161h10v50h-10z" fill="#fff"/>'
        f'<path d="M{x+7} 161h3v50h-3z" fill="#c0c7ff"/>'
        f'<path d="M{x-2} 161h14m-14 50h14" stroke="#e5e8ff" stroke-width="4"/>'
        for x in (253, 273, 293, 313, 333, 353)
    )
    trees = "".join(
        f'<g transform="translate({x} 226) scale({scale})">'
        '<path d="M0 0C-34-9-8-108 0-108S34-9 0 0" fill="#858ae5"/>'
        '<path d="M0 0V-108C8-108 34-9 0 0" fill="#6366ce"/>'
        '<path d="M0 5V-74m0 46-8-15m8-3 7-12" fill="none" stroke="#484ba4" stroke-width="2"/>'
        '</g>'
        for x, scale in ((82, .73), (113, 1.17), (154, .56), (461, .7), (498, 1.26), (531, .88))
    )
    return _image(f"""
    <svg viewBox="0 0 580 242" fill="none" aria-hidden="true">
        <circle cx="377" cy="143" r="115" fill="#dce0ff"/>
        <circle cx="406" cy="79" r="37" fill="#fff"/>
        <path fill="#fff" d="M94 111q3-12 18-10a21 21 0 0 1 40-4q18-2 21 14z
            M182 78q3-8 10-7a12 12 0 0 1 23-2q11 0 14 9zM456 116q4-11 17-9a18 18 0 0 1 35-3q14-2 18 12z"/>
        <path d="M187 109q7-3 11 3 1-7 8-8m6-14q6-1 8 3 2-6 8-6m232-24q7-3 11 4 1-8 9-10"
            stroke="#7478d3" stroke-width="2.3" stroke-linecap="round"/>
        <path fill="#d3d8ff" d="M0 236q32-42 75-38v-46h22v-18h34v49l31-37 72 14 184-9 28-22 50 13 17 29v-27h37v-17h30v115H0z"/>
        <path fill="#b9c1fc" d="M30 242q2-43 36-46 8-42 53-22l347 25q23-56 65-19 9-38 49-39v101z"/>
        <!-- Two wings and the central clock tower -->
        <path fill="#e5e9ff" d="M124 140h368v84H124z"/>
        <path fill="#b5bff9" d="M124 142h368v11H124zm0 40h368v4H124zm0 32h368v10H124z"/>
        <path fill="#7073d6" d="M117 143l30-29h322l30 29z"/>
        <path d="M117 143h382" stroke="#4949a6" stroke-width="5"/>
        {windows}
        <path fill="#eff1ff" d="M282 64h52v60h-52z"/>
        <path fill="#b7bffa" d="M326 64h8v60h-8zM282 67h52v6h-52z"/>
        <path d="M308 46V10" stroke="#4546a6" stroke-width="2.5"/>
        <path d="M309 10c10-6 19 6 30 0v14c-11 6-20-6-30 0z" fill="#5556cb"/>
        <path fill="#6466d1" d="M279 65l29-33 29 33z"/>
        <path fill="#46489f" d="M308 32l29 33h-19zM277 63h62v5h-62z"/>
        <circle cx="308" cy="90" r="14" fill="white" stroke="#5458b7" stroke-width="3"/>
        <path d="M308 81v9l6 3" stroke="#5458b7" stroke-width="2.8" stroke-linecap="round"/>
        <!-- Portico, arched entrance and steps -->
        <path fill="#9099e6" d="M248 146h120v70H248z"/>
        <path fill="#4649a0" d="M296 219v-31a12 12 0 0 1 24 0v31z"/>
        <path fill="#646ac5" d="M265 212v-27a10 10 0 0 1 20 0v27zm66 0v-27a10 10 0 0 1 20 0v27z"/>
        {columns}
        <path fill="#fafbff" d="M231 147l77-43 77 43v5H231zM244 154h128v6H244z"/>
        <path fill="#b9c2fb" d="M252 142l56-31 56 31zM241 151h134v4H241z"/>
        <path d="M230 148l78-44 78 44" stroke="#4d4faf" stroke-width="6" stroke-linejoin="round"/>
        <circle cx="308" cy="130" r="7" fill="#7479d2" stroke="white" stroke-width="2"/>
        <path d="M246 216h124m-132 6h140m-149 6h158" stroke="#fafaff" stroke-width="6"/>
        <path d="M246 218h124m-132 6h140m-149 6h158" stroke="#a9b0ed" stroke-width="2"/>
        {trees}
        <path fill="#858be2" d="M0 242q22-25 49-18c7-33 44-37 54-6q20-11 29 5 19-34 40-5 19-15 38 6h23v18zm382 0v-19q14-25 36-10 23-29 42 4 19-15 33 3 14-31 39-20 17-24 48-18v60z"/>
        <path fill="#5256b8" d="M27 242q10-22 38-14 23-34 50-1 30-12 41 3 19-16 41 1h43l-21 11zm366 0-22-11h51q29-24 52-3 18-13 38-4 30-37 68-8v26z"/>
        <path fill="#c8cefe" d="M244 231h128l26 11H214z"/>
    </svg>
    """, "iq-campus")


def _top_bar():
    today = date.today()
    calendar = _image("""<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"
                     fill="none" stroke="#596781" stroke-width="1.8" stroke-linecap="round">
                    <rect x="3" y="5" width="18" height="16" rx="3"/>
                    <path d="M7 3v4m10-4v4M3 10h18m-13 5h2m4 0h2"/>
                </svg>""")
    st.html(f"""
        <div class="iq-top">
            {_BRAND}
            <div class="iq-date">
                {calendar}
                {today:%A}, {today:%B} {today.day}, {today.year}
            </div>
        </div>
    """)


def header_home():
    _top_bar()
    st.html(f"""
        <div class="iq-hero">
            <div>
                <h1>Welcome to <span>AttendIQ</span></h1>
                <p>Choose your portal to get started.</p>
            </div>
            {_campus()}
        </div>
    """)


def header_dashboard():
    st.html(_BRAND)


def sign_in_header():
    _top_bar()
    if st.button("Back to portals", key="loginbackbtn", type="tertiary",
                 icon=":material/arrow_back:"):
        if "join-code" in st.query_params:
            del st.query_params["join-code"]
        st.session_state.pop("teacher_login_type", None)
        st.session_state["login_type"] = None
        st.rerun()


def account_header(role, name):
    header_dashboard()
    st.html(f"""
        <div class="iq-account">
            <div class="iq-avatar">{escape(str(name)[:1].upper())}</div>
            <div><strong>{escape(str(name))}</strong><small>{role} portal</small></div>
        </div>
        <div class="iq-nav-label">Workspace</div>
    """)
