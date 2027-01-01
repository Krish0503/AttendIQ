import streamlit as st

from src.database.db import DATABASE_ERRORS, create_subject


@st.dialog("Create a subject")
def create_subject_dialog(teacher_id):
    st.caption("Use a unique subject code. Students will enter it exactly as shown.")
    with st.form("create_subject", border=False):
        sub_id = st.text_input("Subject code", placeholder="CS101").strip()
        sub_name = st.text_input("Subject name", placeholder="Introduction to Computer Science").strip()
        sub_section = st.text_input("Section", placeholder="A").strip()
        submit = st.form_submit_button("Create subject", type="primary", width="stretch")

    if not submit:
        return
    if not (sub_id and sub_name and sub_section):
        st.warning("Enter the code, name and section.")
        return

    try:
        create_subject(sub_id, sub_name, sub_section, teacher_id)
    except DATABASE_ERRORS as error:
        code = getattr(error, "code", None)
        if code == "23505":
            st.warning("That code is already in use. Choose a different subject code.")
        elif code == "42501":
            st.error("The database denied subject creation. Check your project’s access policies.")
        else:
            st.error("Couldn’t create the subject. Check the details and your connection.")
        return

    st.session_state.subject_created = True
    st.rerun()
