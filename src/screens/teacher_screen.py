from datetime import UTC, datetime

import numpy as np
import pandas as pd

import streamlit as st
from src.components.dialog_add_photo import add_photos_dialog
from src.components.dialog_attendance_results import (
    attendance_result_dialog,
    prepare_review,
)
from src.components.dialog_create_subject import create_subject_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_voice_attendance import voice_attendance_dialog
from src.components.footer import footer_dashboard
from src.components.header import account_header, role_icon, sign_in_header
from src.components.subject_card import subject_card
from src.database.db import (
    DATABASE_ERRORS,
    check_teacher_exists,
    create_teacher,
    get_attendance_for_teacher,
    get_roster,
    get_teacher_subjects,
    teacher_login,
)
from src.pipelines.face_pipeline import predict_attendance
from src.ui.base_layout import (
    empty_state,
    metrics,
    style_background_dashboard,
    style_base_layout,
)


def teacher_screen():

    style_background_dashboard()
    style_base_layout()

    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif (
        "teacher_login_type" not in st.session_state
        or st.session_state.teacher_login_type == "login"
    ):
        teacher_screen_login()
    elif st.session_state.teacher_login_type == "register":
        teacher_screen_register()


def teacher_dashboard():
    teacher_data = st.session_state.teacher_data
    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = "take_attendance"

    pages = (
        (
            "take_attendance",
            "Take attendance",
            ":material/fact_check:",
            teacher_tab_take_attendance,
        ),
        ("manage_subjects", "Manage subjects", ":material/menu_book:", teacher_tab_manage_subjects),
        (
            "attendance_records",
            "Attendance records",
            ":material/bar_chart:",
            teacher_tab_attendance_records,
        ),
    )
    with st.sidebar:
        account_header("Teacher", teacher_data["name"])
        for tab, label, icon, _ in pages:
            kind = "primary" if st.session_state.current_teacher_tab == tab else "tertiary"
            if st.button(label, type=kind, width="stretch", icon=icon):
                st.session_state.current_teacher_tab = tab
                st.rerun()

        st.divider()
        if st.button(
            "Log out",
            icon=":material/logout:",
            width="stretch",
            type="tertiary",
            key="loginbackbtn",
        ):
            st.session_state["is_logged_in"] = False
            del st.session_state.teacher_data
            st.session_state.pop("user_role", None)
            _clear_capture()
            st.session_state.pop("capture_subject", None)
            st.session_state.pop("current_teacher_tab", None)
            st.rerun()

    if st.session_state.pop("subject_created", False):
        st.success("Subject created. Open Manage subjects to share its code.")
    if st.session_state.pop("attendance_saved", False):
        st.success("Attendance saved. View it in Attendance records.")

    for tab, _, _, render in pages:
        if st.session_state.current_teacher_tab == tab:
            render()

    footer_dashboard()


def _clear_capture():
    st.session_state.attendance_images = []
    st.session_state.voice_attendance_results = None


def teacher_tab_take_attendance():
    teacher_id = st.session_state.teacher_data["teacher_id"]
    st.title("Take attendance", anchor=False)
    st.caption(
        "Choose a subject and use classroom photos or a voice recording. Review the results before saving."
    )

    if "attendance_images" not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subjects(teacher_id)
    if not subjects:
        empty_state(
            "Create your first subject",
            "Create a subject and share its code with students before taking attendance.",
        )
        if st.button("Create subject", type="primary", icon=":material/add:"):
            create_subject_dialog(teacher_id)
        return

    subject_options = {f"{s['subject_code']} - {s['name']}": s["subject_id"] for s in subjects}
    selected_subject_label = st.selectbox("Subject", options=list(subject_options.keys()))
    selected_subject_id = subject_options[selected_subject_label]
    if st.session_state.get("capture_subject") != selected_subject_id:
        _clear_capture()
        st.session_state.capture_subject = selected_subject_id
    selected = next(s for s in subjects if s["subject_id"] == selected_subject_id)
    metrics(
        ("Students enrolled", selected["total_students"]),
        ("Classes recorded", selected["total_classes"]),
        ("Photos added", len(st.session_state.attendance_images)),
    )

    if not selected["total_students"]:
        st.info("No students have joined yet. Share the subject code, then refresh the roster.")
        share, refresh = st.columns(2)
        if share.button("Share code", icon=":material/share:", width="stretch"):
            share_subject_dialog(selected["name"], selected["subject_code"])
        refresh.button("Refresh roster", icon=":material/refresh:", width="stretch")

    photo, voice = st.columns(2)
    with photo, st.container(key="capture"):
        st.subheader(":material/photo_camera:  Classroom photos", anchor=False)
        st.caption("Take a photo or upload JPG or PNG files.")
        if st.button("Add photos", icon=":material/add_a_photo:", width="stretch"):
            add_photos_dialog()
    with voice, st.container(key="voice"):
        st.subheader(":material/mic:  Voice attendance", anchor=False)
        st.caption("Everyone in the subject needs a voice profile.")
        if st.button("Use voice attendance", icon=":material/mic:", width="stretch"):
            st.session_state.voice_attendance_results = None
            voice_attendance_dialog(selected_subject_id)

    has_photos = bool(st.session_state.attendance_images)
    if has_photos:
        with st.container(key="gallery"):
            st.subheader("Added photos", anchor=False)
            gallery_cols = st.columns(4)
            for idx, img in enumerate(st.session_state.attendance_images):
                with gallery_cols[idx % 4]:
                    st.image(img, width="stretch", caption=f"Photo {idx + 1}")

    c1, c2 = st.columns(2)
    with c1:
        if st.button(
            "Clear all photos",
            width="stretch",
            type="tertiary",
            icon=":material/delete:",
            disabled=not has_photos,
        ):
            st.session_state.attendance_images = []
            st.rerun()

    with c2:
        if st.button(
            "Run face analysis",
            width="stretch",
            type="primary",
            icon=":material/face:",
            disabled=not has_photos,
        ):
            with st.spinner("Checking classroom photos…"):
                try:
                    roster = get_roster(selected_subject_id)
                    if not roster:
                        st.warning("No students have enrolled in this subject yet.")
                        return
                    enrolled = {int(student["student_id"]) for student in roster}
                    sources = {}
                    for index, image in enumerate(st.session_state.attendance_images, start=1):
                        detected, known, count = predict_attendance(
                            np.asarray(image.convert("RGB"))
                        )
                        if not enrolled.issubset(known):
                            st.warning(
                                "Some students have no usable face profile. Refresh the roster and try again."
                            )
                            return
                        if not count:
                            st.warning(
                                f"No faces detected in photo {index}. Retake it in better light."
                            )
                            return
                        for sid in enrolled.intersection(detected):
                            sources.setdefault(sid, []).append(f"Photo {index}")
                    if not sources:
                        st.warning(
                            "No enrolled students matched. Check the subject and retake the photos."
                        )
                        return
                    review = prepare_review(
                        roster,
                        selected_subject_id,
                        {sid: ", ".join(labels) for sid, labels in sources.items()},
                    )
                except (*DATABASE_ERRORS, OSError, ValueError, ImportError, RuntimeError):
                    st.error("Couldn’t check these photos. Verify the connection and try again.")
                    return
                attendance_result_dialog(*review)


def teacher_tab_manage_subjects():
    teacher_id = st.session_state.teacher_data["teacher_id"]
    title, action = st.columns([3, 1.35], vertical_alignment="center")
    with title:
        st.title("Manage subjects", anchor=False)
    with action:
        if st.button("Create subject", icon=":material/add:", type="primary", width="stretch"):
            create_subject_dialog(teacher_id)

    subjects = get_teacher_subjects(teacher_id)
    if not subjects:
        empty_state(
            "No subjects yet", "Create a subject to get a join code and QR code for your students."
        )
        return

    st.caption(
        "Share a subject code or QR code to invite students. Select Manage subjects again to refresh enrollment counts."
    )
    with st.container(key="subjects"):
        cols = st.columns(2)
        for i, sub in enumerate(subjects):
            stats = [
                ("", "Students", sub["total_students"]),
                ("", "Classes", sub["total_classes"]),
            ]

            def share_btn(sub=sub):
                if st.button(
                    "Share code",
                    key=f"share_{sub['subject_id']}",
                    icon=":material/share:",
                    width="stretch",
                ):
                    share_subject_dialog(sub["name"], sub["subject_code"])

            with cols[i % 2]:
                subject_card(
                    name=sub["name"],
                    code=sub["subject_code"],
                    section=sub["section"],
                    stats=stats,
                    footer_callback=share_btn,
                )


def teacher_tab_attendance_records():
    st.title("Attendance records", anchor=False)
    st.caption(
        "Each row shows one class, with the most recent class first. Times are shown in UTC."
    )

    teacher_id = st.session_state.teacher_data["teacher_id"]
    records = get_attendance_for_teacher(teacher_id)

    if not records:
        empty_state(
            "No attendance records yet",
            "After you confirm and save attendance, the class will appear here.",
        )
        return

    data = []

    for r in records:
        ts = r.get("timestamp")

        if not ts:
            continue
        when = datetime.fromisoformat(ts)
        if when.tzinfo is not None:
            when = when.astimezone(UTC)
        data.append(
            {
                "ts_group": when.isoformat(),
                "Time": when.strftime("%Y-%m-%d %I:%M %p"),
                "Subject": r["subjects"]["name"],
                "Subject Code": r["subjects"]["subject_code"],
                "is_present": bool(r.get("is_present", False)),
            }
        )

    if not data:
        st.warning("No dated records available.")
        return
    df = pd.DataFrame(data)

    summary = (
        df.groupby(["ts_group", "Time", "Subject", "Subject Code"])
        .agg(Present_Count=("is_present", "sum"), Total_Count=("is_present", "count"))
        .reset_index()
    )

    summary["Attendance Stats"] = (
        summary["Present_Count"].astype(str) + " / " + summary["Total_Count"].astype(str)
    )

    display_df = summary.sort_values(by="ts_group", ascending=False)[
        ["Time", "Attendance Stats", "Subject Code", "Subject"]
    ]

    metrics(
        ("Classes recorded", len(summary)),
        ("Subjects", summary["Subject Code"].nunique()),
        ("Present marks", summary["Present_Count"].sum()),
    )
    st.subheader("Class history", anchor=False)
    st.html('<div class="iq-table-hint">Swipe across the table to see all columns.</div>')
    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
        row_height=44,
        column_config={
            "Time": "Date and time",
            "Subject Code": "Code",
            "Attendance Stats": "Present / total",
        },
    )


def login_teacher(username, password):
    if not username or not password or len(password.encode("utf-8")) > 72:
        return False

    teacher = teacher_login(username, password)

    if teacher:
        st.session_state.user_role = "teacher"
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True

    return False


def teacher_screen_login():
    sign_in_header()
    with st.container(key="sign_in"):
        st.html(f"""
            {role_icon("teacher")}
            <h1>Teacher sign-in</h1>
            <p>Enter your AttendIQ username and password.</p>
        """)
        if st.session_state.pop("teacher_registered", False):
            st.success("Account created. Sign in to continue.")
        with st.form("teacher_login", border=False):
            teacher_username = st.text_input("Username", placeholder="Your username").strip()
            teacher_pass = st.text_input("Password", type="password", placeholder="Your password")
            submit = st.form_submit_button(
                "Sign in",
                type="primary",
                icon=":material/arrow_forward:",
                icon_position="right",
                width="stretch",
            )
        if submit:
            if not teacher_username or not teacher_pass:
                st.error("Enter your username and password.")
            elif len(teacher_pass.encode("utf-8")) > 72:
                st.error("Password is too long. Use at most 72 bytes.")
            else:
                try:
                    signed_in = login_teacher(teacher_username, teacher_pass)
                except (*DATABASE_ERRORS, ValueError):
                    st.error("Unable to sign in right now. Check your connection and try again.")
                else:
                    if signed_in:
                        st.toast("Welcome back!")
                        st.rerun()
                    st.error("Check your username and password and try again.")

        if st.button("Create a teacher account", type="tertiary", width="stretch"):
            st.session_state.teacher_login_type = "register"
            st.rerun()

    footer_dashboard()


def register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm):
    teacher_username = teacher_username.strip()
    teacher_name = teacher_name.strip()
    if not all((teacher_username, teacher_name, teacher_pass, teacher_pass_confirm)):
        return False, "Complete all four fields."
    if teacher_pass != teacher_pass_confirm:
        return False, "The passwords do not match."
    if len(teacher_pass.encode("utf-8")) > 72:
        return False, "Password is too long. Use at most 72 bytes."

    try:
        if check_teacher_exists(teacher_username):
            return False, "That username is taken. Try another."
        create_teacher(teacher_username, teacher_pass, teacher_name)
        return True, "Account created. Sign in to continue."
    except (*DATABASE_ERRORS, ValueError):
        return False, "We couldn’t create your account. Check your connection and try again."


def teacher_screen_register():
    sign_in_header()
    with st.container(key="sign_in"):
        st.html(f"""
            {role_icon("teacher")}
            <h1>Create a teacher account</h1>
            <p>Use your username to sign in to AttendIQ.</p>
        """)
        with st.form("teacher_register", border=False):
            teacher_username = st.text_input("Username", placeholder="Choose a username")
            teacher_name = st.text_input("Full name", placeholder="Your full name")
            teacher_pass = st.text_input(
                "Password", type="password", placeholder="Create a password"
            )
            teacher_pass_confirm = st.text_input(
                "Confirm password", type="password", placeholder="Repeat your password"
            )

            submit = st.form_submit_button("Register now", type="primary", width="stretch")
        if submit:
            success, message = register_teacher(
                teacher_username, teacher_name, teacher_pass, teacher_pass_confirm
            )
            if success:
                st.session_state.teacher_registered = True
                st.session_state.teacher_login_type = "login"
                st.rerun()
            else:
                st.error(message)

        if st.button("Already registered? Sign in", type="tertiary", width="stretch"):
            st.session_state.teacher_login_type = "login"
            st.rerun()

    footer_dashboard()
