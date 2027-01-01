import logging

import streamlit as st
from httpx import HTTPError
from postgrest.exceptions import APIError

from src.screens.home_screen import home_screen


def main():
    st.set_page_config(
        page_title="AttendIQ · Attendance management",
        page_icon=":material/fact_check:",
        layout="wide",
    )
    if "login_type" not in st.session_state:
        st.session_state["login_type"] = None

    join_code = st.query_params.get("join-code")
    if join_code:
        st.session_state.login_type = "student"

    match st.session_state["login_type"]:
        case "teacher":
            from src.screens.teacher_screen import teacher_screen

            teacher_screen()

        case "student":
            from src.screens.student_screen import student_screen

            student_screen()

        case None:
            home_screen()

    if (
        join_code
        and st.session_state.get("is_logged_in")
        and st.session_state.get("user_role") == "student"
    ):
        from src.components.dialog_auto_enroll import auto_enroll_dialog

        auto_enroll_dialog(join_code)


try:
    main()
except (HTTPError, APIError) as exc:
    # Avoid rendering backend exceptions, including database payloads, in the browser.

    logging.getLogger(__name__).error("Request failed (%s)", type(exc).__name__)
    st.error("Couldn’t load this screen. Check the connection and try again.")
    if st.button("Try again"):
        st.rerun()
