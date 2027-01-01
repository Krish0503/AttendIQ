import numpy as np

import streamlit as st
from src.components.dialog_attendance_results import (
    prepare_review,
    show_attendance_result,
)
from src.database.db import DATABASE_ERRORS, get_roster
from src.pipelines.voice_pipeline import RecordingError, process_bulk_audio


def _clear_review():
    st.session_state.voice_attendance_results = None


@st.dialog("Voice attendance", width="large", on_dismiss=_clear_review)
def voice_attendance_dialog(selected_subject_id):
    st.caption("Ask each student to say “I am present” one at a time. Pause between speakers.")
    audio = st.audio_input(
        "Record classroom audio", key=f"audio_{selected_subject_id}", on_change=_clear_review
    )
    if st.button("Analyze audio", width="stretch", type="primary", disabled=audio is None):
        _clear_review()
        with st.spinner("Checking the recording…"):
            try:
                roster = get_roster(selected_subject_id, "voice_embedding")
                if not roster:
                    st.warning("No students have enrolled in this subject yet.")
                    return

                candidates = {}
                for student in roster:
                    profile = np.asarray(student.get("voice_embedding"), dtype=float)
                    if (
                        profile.shape != (256,)
                        or not np.isfinite(profile).all()
                        or not np.isclose(np.linalg.norm(profile), 1, atol=0.01)
                    ):
                        st.error(
                            "Some students have no usable voice profile. Use classroom photos "
                            "so they aren’t marked absent by mistake."
                        )
                        return
                    candidates[student["student_id"]] = profile

                scores = process_bulk_audio(audio.getvalue(), candidates)
            except RecordingError as error:
                st.warning(str(error))
                return
            except (*DATABASE_ERRORS, ValueError, OSError, RuntimeError, ImportError):
                st.error("Couldn’t analyze this recording. Try again or use classroom photos.")
                return

            if not scores:
                st.warning(
                    "No enrolled voice matched. Record again with a pause between speakers "
                    "or use classroom photos."
                )
                return
            sources = {sid: f"{score:.3f}" for sid, score in scores.items()}
            st.session_state.voice_attendance_results = prepare_review(
                roster, selected_subject_id, sources
            )

    if review := st.session_state.get("voice_attendance_results"):
        st.divider()
        show_attendance_result(*review, voice=True)
