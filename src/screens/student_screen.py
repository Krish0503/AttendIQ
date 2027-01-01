from urllib.parse import urlsplit

import numpy as np
from PIL import Image
from streamlit.errors import StreamlitAPIException

import streamlit as st
from src.components.dialog_enroll import enroll_dialog
from src.components.footer import footer_dashboard
from src.components.header import account_header, role_icon, sign_in_header
from src.components.subject_card import subject_card
from src.database.db import (
    DATABASE_ERRORS,
    create_student,
    get_all_students,
    get_student_attendance,
    get_student_subjects,
    unenroll_student_to_subject,
)
from src.pipelines.face_pipeline import (
    get_face_embeddings,
    predict_attendance,
    train_classifier,
)
from src.pipelines.voice_pipeline import RecordingError, get_voice_embedding
from src.ui.base_layout import (
    empty_state,
    metrics,
    style_background_dashboard,
    style_base_layout,
)


@st.dialog("Unenroll from subject?")
def _confirm_unenroll(student_id, sid, name):
    st.caption("You’ll need the subject code to enroll again.")
    st.write("Subject", name)
    cancel, confirm = st.columns(2)
    if cancel.button("Cancel", width="stretch"):
        st.rerun()
    if confirm.button("Unenroll", type="primary", width="stretch"):
        try:
            unenroll_student_to_subject(student_id, sid)
        except DATABASE_ERRORS:
            st.error("Couldn’t unenroll. Check your connection and try again.")
            return
        st.session_state.enrollment_notice = "Unenrolled from subject."
        st.rerun()


def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data["student_id"]
    with st.sidebar:
        account_header("Student", student_data["name"])
        enroll_from_sidebar = st.button(
            "Enroll in subject",
            type="primary",
            width="stretch",
            icon=":material/add:",
            key="enroll_sidebar",
        )
        st.divider()
        if st.button(
            "Log out",
            icon=":material/logout:",
            width="stretch",
            type="tertiary",
            key="loginbackbtn",
        ):
            st.session_state["is_logged_in"] = False
            del st.session_state.student_data
            st.session_state.pop("user_role", None)
            st.rerun()

    heading, action = st.columns([3, 1.4], vertical_alignment="center")
    heading.title("My attendance", anchor=False)
    enroll_from_page = action.button(
        "Enroll in subject",
        type="primary",
        width="stretch",
        icon=":material/add:",
        key="enroll_page",
    )
    if (enroll_from_page or enroll_from_sidebar) and not st.query_params.get("join-code"):
        enroll_dialog()
    if notice := st.session_state.pop("enrollment_notice", None):
        st.success(notice)
    st.caption("Review your attendance or join a subject with a code or link from your teacher.")

    with st.spinner("Loading your subjects…"):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}

    for log in logs:
        sid = log["subject_id"]

        if sid not in stats_map:
            stats_map[sid] = {"total": 0, "attended": 0}

        stats_map[sid]["total"] += 1

        if log.get("is_present"):
            stats_map[sid]["attended"] += 1

    metrics(
        ("Subjects enrolled", len(subjects)),
        ("Classes recorded", len(logs)),
        ("Classes attended", sum(s["attended"] for s in stats_map.values())),
    )

    if not subjects:
        empty_state(
            "No subjects yet", "Select Enroll in subject and enter the code from your teacher."
        )
    else:
        st.subheader("Enrolled subjects", anchor=False)

    with st.container(key="subjects"):
        cols = st.columns(2)
        for i, sub_node in enumerate(subjects):
            sub = sub_node["subjects"]
            sid = sub["subject_id"]
            stats = stats_map.get(sid, {"total": 0, "attended": 0})

            def unenroll_button(sid=sid, sub=sub):
                if st.button(
                    "Unenroll from subject",
                    type="tertiary",
                    width="stretch",
                    key=f"unenroll_{sid}",
                    icon=":material/logout:",
                ):
                    _confirm_unenroll(student_id, sid, sub["name"])

            with cols[i % 2]:
                subject_card(
                    name=sub["name"],
                    code=sub["subject_code"],
                    section=sub["section"],
                    stats=[("", "Classes", stats["total"]), ("", "Attended", stats["attended"])],
                    footer_callback=unenroll_button,
                )
    footer_dashboard()


def student_screen():
    style_background_dashboard()
    style_base_layout()

    if "student_data" in st.session_state:
        student_dashboard()
        return

    sign_in_header()
    with st.container(key="sign_in"):
        st.html(f"""
            {role_icon("student")}
            <h1>Student sign-in</h1>
            <p>Take a photo to sign in with your face. New students can create a profile after this step.</p>
        """)
        if code := st.query_params.get("join-code"):
            st.caption("Subject invitation · Sign in to review and confirm enrollment.")
            st.code(code, language="text")
        origin = urlsplit(st.context.url or "")
        if origin.scheme == "http" and origin.hostname not in {"localhost", "127.0.0.1", "::1"}:
            st.warning(
                "Phone browsers block the camera on HTTP. Use the HTTPS version of AttendIQ, "
                "or sign in on the computer running AttendIQ at localhost and enter your subject code."
            )

        show_registration = False
        photo_source = st.camera_input("Center your face in the frame")

        if photo_source:
            try:
                with st.spinner("Checking your photo…"):
                    img = np.array(Image.open(photo_source).convert("RGB"))
                    detected, _, num_faces = predict_attendance(img)
            except (*DATABASE_ERRORS, OSError, ValueError, RuntimeError, ImportError):
                st.error("Couldn’t check the photo. Retake it or check your connection.")
                return
            if num_faces == 0:
                st.warning("No face detected. Try again in better light.")
            elif num_faces > 1:
                st.warning(
                    "More than one face detected. Retake the photo with only you in the frame."
                )
            else:
                if detected:
                    student_id = next(iter(detected))
                    all_students = get_all_students()
                    student = next((s for s in all_students if s["student_id"] == student_id), None)

                    if student:
                        st.session_state.is_logged_in = True
                        st.session_state.user_role = "student"
                        st.session_state.student_data = {
                            "student_id": student_id,
                            "name": student["name"],
                        }
                        st.toast(f"Welcome back, {student['name']}")
                        st.rerun()
                else:
                    st.info("No match found. Retake your photo or create a student profile.")
                    show_registration = True
        if show_registration:
            with st.container():
                st.subheader("Create your student profile", anchor=False)
                new_name = st.text_input("Full name", placeholder="Your full name").strip()

                st.subheader("Voice enrollment (optional)", anchor=False)
                st.caption(
                    "Voice attendance requires a voice profile for every student. You can still use photos if you skip this."
                )

                audio_data = None

                try:
                    audio_data = st.audio_input("Say your name followed by “I am present.”")
                except StreamlitAPIException:
                    st.error("Recording unavailable. You can still create your profile.")

                if st.button("Create account", type="primary", width="stretch"):
                    if new_name:
                        with st.spinner("Creating your profile…"):
                            encodings = get_face_embeddings(img)
                            if encodings:
                                face_emb = encodings[0].tolist()

                                voice_emb = None
                                if audio_data:
                                    try:
                                        voice_emb = get_voice_embedding(audio_data.getvalue())
                                    except RecordingError as error:
                                        st.warning(
                                            f"{error} You can also clear the recording to skip voice enrollment."
                                        )
                                        return
                                    except (ImportError, RuntimeError, OSError, ValueError):
                                        st.error(
                                            "Voice enrollment failed. Record again or clear the recording to skip it."
                                        )
                                        return

                                response_data = create_student(
                                    new_name, face_embedding=face_emb, voice_embedding=voice_emb
                                )

                                if response_data:
                                    train_classifier()
                                    st.session_state.is_logged_in = True
                                    st.session_state.user_role = "student"
                                    st.session_state.student_data = {
                                        "student_id": response_data[0]["student_id"],
                                        "name": new_name,
                                    }
                                    st.toast(f"Welcome to AttendIQ, {new_name}!")
                                    st.rerun()
                                else:
                                    st.error(
                                        "Registration couldn’t be confirmed. Try signing in again."
                                    )
                            else:
                                st.error("Please retake your photo with your face centered.")

                    else:
                        st.warning("Enter your full name to continue.")

    footer_dashboard()
