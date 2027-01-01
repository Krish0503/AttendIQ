-- Bootstrap a new, empty Supabase demo project. This is not a migration.
begin;

create table public.teachers (
    teacher_id bigint generated always as identity primary key,
    username text not null unique check (btrim(username) <> ''),
    password text not null,
    name text not null check (btrim(name) <> '')
);

create table public.students (
    student_id bigint generated always as identity primary key,
    name text not null check (btrim(name) <> ''),
    face_embedding double precision[] not null check (cardinality(face_embedding) = 128),
    voice_embedding double precision[] check (cardinality(voice_embedding) = 256)
);

create table public.subjects (
    subject_id bigint generated always as identity primary key,
    teacher_id bigint not null references public.teachers,
    subject_code text not null unique check (btrim(subject_code) <> ''),
    name text not null check (btrim(name) <> ''),
    section text not null check (btrim(section) <> '')
);
create index subjects_by_teacher on public.subjects (teacher_id);

create table public.subject_students (
    student_id bigint not null references public.students,
    subject_id bigint not null references public.subjects,
    primary key (student_id, subject_id)
);
create index enrollment_by_subject on public.subject_students (subject_id);

-- Historical marks survive unenrollment. All rows of one class share a UTC instant.
create table public.attendance_logs (
    student_id bigint not null references public.students,
    subject_id bigint not null references public.subjects,
    "timestamp" timestamptz not null,
    is_present boolean not null,
    primary key (subject_id, "timestamp", student_id)
);
create index attendance_by_student on public.attendance_logs (student_id);

-- Only the Python backend accesses these tables. No browser-facing policies.
alter table public.teachers enable row level security;
alter table public.students enable row level security;
alter table public.subjects enable row level security;
alter table public.subject_students enable row level security;
alter table public.attendance_logs enable row level security;
revoke all on public.teachers, public.students, public.subjects,
    public.subject_students, public.attendance_logs from public, anon, authenticated;
grant select, insert on public.teachers, public.students, public.subjects,
    public.subject_students, public.attendance_logs to service_role;
grant delete on public.subject_students to service_role;
grant usage on sequence public.teachers_teacher_id_seq, public.students_student_id_seq,
    public.subjects_subject_id_seq to service_role;
commit;
