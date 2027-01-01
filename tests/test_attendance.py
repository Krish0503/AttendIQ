"""Run from the repository root. Tests never connect to a real Supabase project."""

import io
import os
import unittest
import wave
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image
from streamlit.testing.v1 import AppTest

with (
    patch.dict(os.environ, SUPABASE_URL="https://example.invalid", SUPABASE_KEY="test"),
    patch("supabase.create_client"),
):
    from src.components import dialog_attendance_results as review
    from src.components import dialog_voice_attendance as audio
    from src.components.dialog_enroll import _subject_code
    from src.database import db
    from src.pipelines import face_pipeline as faces
    from src.pipelines import voice_pipeline as voice
    from src.screens import teacher_screen as teacher


def recording(seconds):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as stream:
        stream.setparams((1, 2, 16000, 0, "NONE", "NONE"))
        stream.writeframes(bytes(int(32000 * seconds)))
    return buffer.getvalue()


def button(app, label):
    return next(item for item in app.button if item.label == label)


def click(app, label):
    button(app, label).click().run()
    if app.exception:
        raise AssertionError(app.exception[0].message)


def roster():
    return [
        {"name": "Student A", "student_id": 1, "voice_embedding": np.eye(1, 256)[0].tolist()},
        {"name": "Student B", "student_id": 2, "voice_embedding": np.eye(1, 256, 1)[0].tolist()},
    ]


class RecognitionTests(unittest.TestCase):
    def test_invalid_enrollment_audio(self):
        for data in (b"", b"invalid", recording(0.2), recording(2)):
            with self.subTest(length=len(data)), self.assertRaises(voice.RecordingError):
                voice.get_voice_embedding(data)

    def test_silence_cannot_match(self):
        with self.assertRaises(voice.RecordingError):
            voice.process_bulk_audio(recording(2), {1: np.ones(256)})

    def test_empty_voice_activity_is_never_encoded(self):
        with (
            patch("resemblyzer.preprocess_wav", return_value=np.array([])),
            patch.object(voice, "load_voice_encoder") as load,
        ):
            self.assertIsNone(voice._encode(np.ones(16000)))
            load.assert_not_called()

    def test_speaker_threshold(self):
        self.assertEqual(voice.identify_speaker([1, 0], {3: [1, 0]})[0], 3)
        self.assertIsNone(voice.identify_speaker([1, 0], {3: [0, 1]})[0])

    def test_one_student_and_multiple_faces(self):
        a, b = np.zeros(128), np.ones(128)
        records = [{"student_id": 1, "face_embedding": a.tolist()}]
        self.addCleanup(faces.get_trained_model.clear)
        with (
            patch.object(faces, "get_all_students", return_value=records),
            patch.object(faces, "get_face_embeddings", return_value=[a, a, b]),
        ):
            faces.train_classifier()
            self.assertEqual(faces.predict_attendance(None), ({1: True}, [1], 3))
            records.append({"student_id": 2, "face_embedding": b.tolist()})
            faces.train_classifier()
            self.assertEqual(faces.predict_attendance(None)[0], {1: True, 2: True})

    def test_class_link(self):
        self.assertEqual(_subject_code("https://example.org/?join-code=CS+1%2B"), "CS 1+")
        self.assertEqual(_subject_code("https://example.org/"), "")

    def test_hash_and_verify(self):
        hashed = db.hash_pass("demo")
        self.assertNotEqual(hashed, "demo")
        self.assertTrue(db.check_pass("demo", hashed))
        self.assertFalse(db.check_pass("other", hashed))


class AttendanceTests(unittest.TestCase):
    def setUp(self):
        self.students = roster()
        subject = {
            "subject_id": 5,
            "subject_code": "DEMO",
            "name": "Demo",
            "total_classes": 0,
            "total_students": 2,
        }
        for module in (review, teacher, audio):
            self.enterContext(patch.object(module, "get_roster", return_value=self.students))
        self.enterContext(patch.object(teacher, "get_teacher_subjects", return_value=[subject]))
        self.save = self.enterContext(patch.object(review, "create_attendance"))
        self.app = AppTest.from_file("../app.py", default_timeout=45)
        self.app.session_state.login_type = "teacher"
        self.app.session_state.teacher_data = {"teacher_id": 2, "name": "Teacher"}
        self.app.run()
        self.assertFalse(self.app.exception)

    def analyze(self, data):
        click(self.app, "Use voice attendance")
        self.assertTrue(button(self.app, "Analyze audio").disabled)
        self.app.audio_input[0].upload("test.wav", data)
        self.app.run()
        click(self.app, "Analyze audio")

    def assert_blocked(self):
        self.assertTrue(self.app.warning or self.app.error)
        self.assertNotIn("Confirm and save", [b.label for b in self.app.button])
        self.save.assert_not_called()

    def test_silence_cannot_save(self):
        self.analyze(recording(2))
        self.assert_blocked()

    def test_corrupt_audio_cannot_save(self):
        self.analyze(b"bad audio")
        self.assert_blocked()

    def test_incomplete_voice_roster(self):
        self.students[1]["voice_embedding"] = None
        with patch.object(audio, "process_bulk_audio") as process:
            self.analyze(recording(2))
            process.assert_not_called()
        self.assert_blocked()

    def test_no_matches_cannot_save(self):
        with patch.object(audio, "process_bulk_audio", return_value={}):
            self.analyze(recording(2))
        self.assert_blocked()

    def test_voice_review_and_retry(self):
        with patch.object(audio, "process_bulk_audio", return_value={1: 0.92345}):
            self.analyze(recording(2))
        self.save.assert_not_called()
        self.assertEqual(self.app.dataframe[0].value.iloc[0]["Source"], "0.923")
        self.save.side_effect = [ConnectionError(), True]
        click(self.app, "Confirm and save")
        self.assertTrue(self.app.error)
        click(self.app, "Confirm and save")
        self.assertEqual(self.save.call_args_list[0], self.save.call_args_list[1])
        logs = self.save.call_args.args[0]
        self.assertEqual([row["is_present"] for row in logs], [True, False])
        self.assertEqual(logs[0]["timestamp"], logs[1]["timestamp"])

    def test_changed_roster(self):
        with patch.object(audio, "process_bulk_audio", return_value={1: 0.93}):
            self.analyze(recording(2))
        self.students.pop()
        click(self.app, "Confirm and save")
        self.save.assert_not_called()
        self.assertTrue(self.app.warning)

    def test_existing_save_is_idempotent(self):
        _, logs = review.prepare_review(self.students, 5, {1: "Photo 1"})
        client = Mock()
        query = client.table.return_value
        query.select.return_value.eq.return_value.eq.return_value.execute.return_value.data = logs
        with patch.object(db, "supabase", client):
            db.create_attendance(logs)
        query.insert.assert_not_called()

    def test_empty_or_unrelated_photos(self):
        for matches, count in [({}, 0), ({9: True}, 1)]:
            self.app.session_state.attendance_images = [Image.new("RGB", (100, 100))]
            self.app.run()
            with patch.object(teacher, "predict_attendance", return_value=(matches, [1, 2], count)):
                click(self.app, "Run face analysis")
            self.assert_blocked()

    def test_discard_photo_results(self):
        self.app.session_state.attendance_images = [Image.new("RGB", (100, 100))]
        self.app.run()
        with patch.object(teacher, "predict_attendance", return_value=({1: True}, [1, 2], 1)):
            click(self.app, "Run face analysis")
        click(self.app, "Discard")
        self.assertFalse(self.app.session_state.attendance_images)
        self.save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
