from urllib.parse import parse_qs, urlsplit

import streamlit as st

from src.database.config import supabase
from src.database.db import DATABASE_ERRORS, enroll_student_to_subject


def _subject_code(value):
    value = value.strip()
    if value.lower().startswith(("http://", "https://")):
        try:
            return parse_qs(urlsplit(value).query).get("join-code", [""])[-1]
        except ValueError:
            return ""
    return value


def enrollment_error(error):
    code = getattr(error, "code", None)
    if code == "23505":
        st.info("You’re already enrolled in this subject.")
    elif code == "42501":
        st.error("The database denied enrollment. Ask your teacher to check access.")
    else:
        st.error("Couldn’t verify enrollment. Check your connection and try again.")


@st.dialog("Enroll in a subject")
def enroll_dialog():
    st.caption("Use the subject code or paste the full class link from your teacher.")
    with st.form("enroll_subject", border=False):
        value = st.text_input("Subject code or class link", placeholder="e.g. CS101")
        submit = st.form_submit_button("Enroll now", type="primary", width="stretch")
    if not submit:
        return

    join_code = _subject_code(value)
    if not join_code:
        st.warning("Enter a subject code or a link containing a join code.")
        return

    try:
        res = supabase.table('subjects').select('subject_id, name, subject_code').eq('subject_code', join_code).execute()
        if not res.data:
            st.warning("No subject matches this code. Check spelling and capitalization.")
            return
        if len(res.data) > 1:
            st.warning("Multiple subjects use this code. Ask your teacher for a unique code.")
            return

        subject = res.data[0]
        student_id = st.session_state.student_data['student_id']
        check = supabase.table('subject_students').select('*').eq('subject_id', subject['subject_id']).eq('student_id', student_id).execute()
        if check.data:
            st.info("You’re already enrolled in this subject.")
            return
        enroll_student_to_subject(student_id, subject['subject_id'])
    except DATABASE_ERRORS as error:
        enrollment_error(error)
        return

    st.session_state.enrollment_notice = "Enrollment complete."
    st.rerun()
