from html import escape

import streamlit as st

from src.components.dialog_enroll import enrollment_error
from src.database.config import supabase
from src.database.db import DATABASE_ERRORS, enroll_student_to_subject


def _clear_invite():
    if "join-code" in st.query_params:
        del st.query_params["join-code"]


@st.dialog("Join a subject", on_dismiss=_clear_invite)
def auto_enroll_dialog(subject_code):
    student_id = st.session_state.student_data['student_id']
    try:
        res = supabase.table('subjects').select('subject_id, name').eq('subject_code', subject_code).execute()
        if len(res.data) != 1:
            st.error("This invitation doesn’t identify a single subject. Ask your teacher for a new code.")
            if st.button("Close"):
                _clear_invite()
                st.rerun()
            return

        subject = res.data[0]
        check = supabase.table('subject_students').select('*').eq('subject_id', subject['subject_id']).eq('student_id', student_id).execute()
    except DATABASE_ERRORS as error:
        enrollment_error(error)
        return

    if check.data:
        st.info("You’re already enrolled in this subject.")
        if st.button("Got it"):
            _clear_invite()
            st.rerun()
        return

    st.caption("Would you like to enroll in this subject?")
    st.html(f'<div class="iq-subject-name">{escape(str(subject["name"]))}</div>')
    st.code(subject_code, language="text")
    decline, accept = st.columns(2)
    if decline.button("No thanks", width="stretch"):
        _clear_invite()
        st.rerun()
    if accept.button("Enroll now", type="primary", width="stretch"):
        try:
            enroll_student_to_subject(student_id, subject['subject_id'])
        except DATABASE_ERRORS as error:
            enrollment_error(error)
            return
        _clear_invite()
        st.session_state.enrollment_notice = "Enrollment complete."
        st.rerun()
