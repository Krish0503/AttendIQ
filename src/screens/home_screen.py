import streamlit as st
from src.components.footer import footer_home
from src.components.header import header_home, role_icon
from src.ui.base_layout import style_background_home, style_base_layout


def home_screen():
    style_base_layout()
    style_background_home()
    header_home()

    portals = (
        ("student", "Join subjects and track your attendance."),
        ("teacher", "Take attendance, manage subjects and view reports."),
    )
    with st.container(key="portals"):
        for column, (role, description) in zip(st.columns(2, gap="medium"), portals):
            with column, st.container(key=f"portal_{role}"):
                st.html(f"""
                    {role_icon(role)}
                    <h2>{role.title()} portal</h2>
                    <p>{description}</p>
                """)
                if st.button(
                    f"Continue as {role}", type="primary", width="stretch",
                    icon=":material/arrow_forward:", icon_position="right",
                ):
                    st.session_state["login_type"] = role
                    st.rerun()

    footer_home()
