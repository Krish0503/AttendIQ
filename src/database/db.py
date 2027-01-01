import bcrypt
from httpx import HTTPError
from postgrest.exceptions import APIError

from src.database.config import supabase

DATABASE_ERRORS = (HTTPError, APIError, ConnectionError, TimeoutError)


def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hashed):
    return bcrypt.checkpw(pwd.encode(), hashed.encode())


def check_teacher_exists(username):
    response = supabase.table("teachers").select("username").eq("username", username).execute()
    return len(response.data) > 0


def create_teacher(username, password, name):

    data = {"username": username, "password": hash_pass(password), "name": name}
    response = supabase.table("teachers").insert(data).execute()
    return response.data


def teacher_login(username, password):
    response = supabase.table("teachers").select("*").eq("username", username).execute()
    if response.data:
        teacher = response.data[0]
        if check_pass(password, teacher["password"]):
            return {"teacher_id": teacher["teacher_id"], "name": teacher["name"]}
    return None


def get_all_students():
    response = supabase.table("students").select("student_id,name,face_embedding").execute()
    return response.data


def create_student(new_name, face_embedding=None, voice_embedding=None):
    data = {"name": new_name, "face_embedding": face_embedding, "voice_embedding": voice_embedding}
    response = supabase.table("students").insert(data).execute()
    return response.data


def create_subject(subject_code, name, section, teacher_id):
    data = {
        "subject_code": subject_code,
        "name": name,
        "section": section,
        "teacher_id": teacher_id,
    }
    response = supabase.table("subjects").insert(data).execute()
    return response.data


def get_teacher_subjects(teacher_id):
    response = (
        supabase.table("subjects")
        .select("*, subject_students(count), attendance_logs(timestamp)")
        .eq("teacher_id", teacher_id)
        .execute()
    )
    subjects = response.data

    for sub in subjects:
        sub["total_students"] = (
            sub.get("subject_students", [{}])[0].get("count", 0)
            if sub.get("subject_students")
            else 0
        )
        attendance = sub.get("attendance_logs", [])
        unique_sessions = len({log["timestamp"] for log in attendance})
        sub["total_classes"] = unique_sessions

        sub.pop("subject_students", None)
        sub.pop("attendance_logs", None)

    return subjects


def enroll_student_to_subject(student_id, subject_id):
    data = {"student_id": student_id, "subject_id": subject_id}
    response = supabase.table("subject_students").insert(data).execute()
    return response.data


def unenroll_student_to_subject(student_id, subject_id):
    response = (
        supabase.table("subject_students")
        .delete()
        .eq("student_id", student_id)
        .eq("subject_id", subject_id)
        .execute()
    )
    return response.data


def get_student_subjects(student_id):
    response = (
        supabase.table("subject_students")
        .select("*, subjects(*)")
        .eq("student_id", student_id)
        .execute()
    )
    return response.data


def get_student_attendance(student_id):
    response = (
        supabase.table("attendance_logs")
        .select("*, subjects(*)")
        .eq("student_id", student_id)
        .execute()
    )
    return response.data


def get_roster(subject_id, embedding=None):
    fields = "student_id,name"
    if embedding in ("face_embedding", "voice_embedding"):
        fields += "," + embedding
    result = (
        supabase.table("subject_students")
        .select(f"students({fields})")
        .eq("subject_id", subject_id)
        .execute()
    )
    return [row["students"] for row in result.data]


def create_attendance(logs):
    if not logs or not any(row["is_present"] for row in logs):
        raise ValueError("Cannot save an empty attendance session.")
    # A timed-out insert may already have committed. Compare the exact session on retry.
    first = logs[0]
    existing = (
        supabase.table("attendance_logs")
        .select("student_id,is_present")
        .eq("subject_id", first["subject_id"])
        .eq("timestamp", first["timestamp"])
        .execute()
        .data
    )
    if existing:
        marks = {(row["student_id"], row["is_present"]) for row in existing}
        if marks != {(row["student_id"], row["is_present"]) for row in logs}:
            raise ValueError("Conflicting attendance session.")
        return existing
    return supabase.table("attendance_logs").insert(logs).execute().data


def get_attendance_for_teacher(teacher_id):
    response = (
        supabase.table("attendance_logs")
        .select("*, subjects!inner(*)")
        .eq("subjects.teacher_id", teacher_id)
        .execute()
    )
    return response.data
