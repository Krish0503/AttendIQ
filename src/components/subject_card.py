from html import escape

import streamlit as st


def subject_card(name, code, section, stats=None, footer_callback=None):
    def text(value):
        return escape(str(value))

    details = "".join(
        f"<span>{text(icon)} {text(label)} <strong>{text(value)}</strong></span>"
        for icon, label, value in (stats or [])
    )
    with st.container(key=f"course_{code}"):
        st.html(f"""
            <div class="iq-subject">
                <span class="iq-code">{text(code)}</span> Section {text(section)}
                <h3>{text(name)}</h3>
                <div class="iq-stats">{details}</div>
            </div>
        """)
        if footer_callback:
            footer_callback()
