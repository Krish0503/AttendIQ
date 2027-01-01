from datetime import date

import streamlit as st


def footer_home():
    st.html(f'<div class="iq-footer">© {date.today().year} AttendIQ</div>')


def footer_dashboard():
    footer_home()
