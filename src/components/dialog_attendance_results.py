from datetime import UTC, datetime

import pandas as pd
import streamlit as st

from src.database.db import DATABASE_ERRORS, create_attendance, get_roster


def prepare_review(roster, subject_id, sources):
    # Keep one stable session timestamp across every row and every save retry.
    timestamp = datetime.now(UTC).isoformat(timespec="microseconds")
    rows, logs = [], []
    for student in roster:
        sid = student["student_id"]
        present = sid in sources
        rows.append(
            {
                "Name": student["name"],
                "ID": sid,
                "Source": sources.get(sid, "—"),
                "Status": "✅ Present" if present else "❌ Absent",
            }
        )
        logs.append(
            {
                "student_id": sid,
                "subject_id": subject_id,
                "timestamp": timestamp,
                "is_present": present,
            }
        )
    if not any(row["is_present"] for row in logs):
        raise ValueError("A review requires at least one match from the roster.")
    return pd.DataFrame(rows), logs


def _finish_review(voice):
    st.session_state.voice_attendance_results = None
    if not voice:
        st.session_state.attendance_images = []
    st.rerun()


def show_attendance_result(df, logs, *, voice=False):
    st.caption("Check every status before saving. If a match is wrong, discard and try again.")
    st.dataframe(
        df,
        hide_index=True,
        width="stretch",
        row_height=42,
        column_config={
            "Name": "Student",
            "ID": "Student ID",
            "Source": "Voice similarity" if voice else "Photo",
        },
    )
    discard, save = st.columns(2)
    if discard.button("Discard", width="stretch"):
        _finish_review(voice)
    if save.button("Confirm and save", width="stretch", type="primary"):
        try:
            subject_id = logs[0]["subject_id"]
            current_ids = {s["student_id"] for s in get_roster(subject_id)}
            if current_ids != {log["student_id"] for log in logs}:
                st.warning("The roster changed. Discard these results and run attendance again.")
                return
            create_attendance(logs)
        except (*DATABASE_ERRORS, ValueError):
            st.error("Couldn’t confirm the save. Check your connection and retry.")
            return
        st.session_state.attendance_saved = True
        _finish_review(voice)


@st.dialog("Review attendance", width="large")
def attendance_result_dialog(df, logs):
    show_attendance_result(df, logs)
