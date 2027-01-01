<h1 align="center">
  <img src="landing-page/public/attendiq.svg" alt="" width="40" height="40"><br>
  AttendIQ
</h1>

<p align="center">
  <strong>Take attendance with a class photo or a spoken roll call.</strong><br>
  AttendIQ suggests who’s present. The teacher reviews every mark before saving.
</p>

<p align="center">
  <a href="https://attend-iq-05.vercel.app/"><strong>Explore the live demo ↗</strong></a>
  &nbsp; · &nbsp;
  <a href="https://attendiq-05.streamlit.app/"><strong>Open the app ↗</strong></a>
  &nbsp; · &nbsp;
  <a href="#run-locally">Run locally</a>
  &nbsp; · &nbsp;
  <a href="#how-recognition-works">How it works</a>
</p>

[![AttendIQ landing page showing a sample face match, voice waveform and three students marked present](docs/landing.webp)](https://attend-iq-05.vercel.app/)

## From roll call to class history

A student in the back row is hidden in the first photo and visible in the second. AttendIQ combines matches across both photos, shows which photo supports each match and gives each student **one mark per class**. The teacher checks the list before saving.

| Step | Teacher portal | Student portal |
|---|---|---|
| **Sign in** | Create an account with a username and password. | Sign in with a face photo or create a profile and optionally enroll a voice sample. |
| **Enrollment** | Create a subject and section, then share a code or QR invitation. | Enter the code or open the invitation and confirm enrollment. |
| **Take attendance** | Analyze up to eight photos or record a roll call with a pause between speakers. | Look toward the camera or speak individually during roll call. |
| **See the result** | Check each proposed mark, confirm or discard the review, and browse class history. | Track attendance across enrolled subjects. |

> [!TIP]
> **Try it without signing up.** The [interactive walkthrough](https://attend-iq-05.vercel.app/#how-it-works) uses fictional student records. For a hands-on demo, use separate browser profiles for the teacher and student, an isolated database and consenting participants.

## How recognition works

The [React landing page](landing-page/src/main.jsx) opens a separate [Streamlit application](app.py). Python handles recognition, review and database access. Both recognition paths produce the same review screen.

```mermaid
flowchart LR
    P[Class photos] --> F[Face matching]
    A[Roll call] --> V[Speaker matching]
    F --> R[Teacher review]
    V --> R
    R -->|Discard| X[No record]
    R -->|Confirm| C[Recheck roster]
    C -->|Unchanged| D[(Class history)]
    C -->|Changed| N[Run again]
```

| Stage | [Face matching](src/pipelines/face_pipeline.py) | [Speaker matching](src/pipelines/voice_pipeline.py) |
|---|---|---|
| **Input** | Up to eight JPG or PNG photos | Up to three minutes of audio, converted to 16 kHz mono |
| **Representation** | dlib encodes each detected face as 128 numbers. | librosa splits the recording at pauses. WebRTC filters out non-speech, then Resemblyzer encodes each usable segment as 256 numbers. |
| **Decision** | A linear SVM proposes an identity. The app accepts a candidate only within a Euclidean distance of **0.6** from the stored profile. | The app compares each segment with the enrolled voices and keeps the strongest match per student at a cosine similarity of **0.65** or higher. |
| **Edge case** | With one registered identity, the app checks distance directly. It filters classroom matches against the selected subject. | Everyone on the roster needs a voice profile. If anyone is missing one, the teacher can use photos instead. |

The face and voice encoders are pretrained. AttendIQ fits the SVM to registered face profiles. Voice matching uses the sound of a person's voice, so it doesn't need a transcript of their name. The thresholds control which matches pass. Neither measures real-world accuracy.

## When recognition fails

**A silent microphone should never mark a whole class absent.** Here’s how AttendIQ handles missing evidence and interrupted saves.

| Situation | What the app does |
|---|---|
| The recording is silent, damaged or too short. | Requests a new recording before attempting to save anything. |
| Nobody on the roster matches. | Blocks the review. An all-absent result cannot be saved through this flow. |
| Only some students match. | Shows unmatched students as absent. The teacher can discard the result and try again if a student was missed. |
| A student joins or leaves during review. | Compares the current roster with the reviewed IDs and stops the save if they differ. |
| A save succeeds but the connection drops. | Reuses the same session timestamp on retry. A database key prevents duplicate marks for that session. |

[Review logic](src/components/dialog_attendance_results.py) · [Database operations](src/database/db.py) · [Regression tests](tests/test_attendance.py)

## Technology

| Layer | Tools and responsibilities |
|---|---|
| **Landing page** | HTML, CSS, JavaScript, React and Vite · Responsive walkthrough hosted on Vercel |
| **Application** | Python 3.12, Streamlit, pandas and Segno · Portals, camera and microphone input, class history and QR invitations |
| **Recognition** | dlib, scikit-learn, NumPy and Pillow for faces · PyTorch, Resemblyzer, librosa and WebRTC VAD for voices |
| **Storage** | Supabase and PostgreSQL · Teacher accounts with bcrypt password hashes, student profiles, subjects, enrollments and attendance logs |

<details>
<summary><strong>Inside the database</strong> · How class history survives unenrollment</summary>

A teacher owns subjects. The `subject_students` table connects students to subjects and prevents duplicate enrollment. The separate `attendance_logs` table keeps past marks when a student leaves a subject.

Each confirmed class shares one UTC timestamp. The primary key `(subject_id, timestamp, student_id)` allows one mark per student in that session. Starting a fresh analysis creates a new session.

[Read the SQL schema](database/schema.sql)

</details>

## Run locally

Use **Python 3.12** for the application. **Node.js 22** is needed only for the React landing page.

```sh
git clone https://github.com/Krish0503/AttenIQ.git
cd AttenIQ
```

### 1. Connect Supabase

Run [database/schema.sql](database/schema.sql) once in a **new, empty Supabase project**. Copy [.streamlit/secrets.toml.example](.streamlit/secrets.toml.example) to `.streamlit/secrets.toml` and fill in the two values. The app also accepts environment variables with the same names.

```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_KEY = "YOUR_SERVER_ONLY_SECRET_KEY"
```

Keep the [server key](https://supabase.com/docs/guides/getting-started/api-keys) in Python's environment or Streamlit secrets. Never commit it or put it in a `VITE_` variable. The SQL schema restricts direct browser access to the tables.

### 2. Start the application

<details>
<summary><strong>Windows · PowerShell</strong></summary>

Install MSVC C++ Build Tools or make MinGW-w64 GCC available on your PATH to compile WebRTC VAD.

```powershell
.\setup-windows.ps1
.\.venv\Scripts\python.exe -m streamlit run app.py
```

</details>

<details>
<summary><strong>Linux · x86-64</strong></summary>

Install a C compiler, Python development headers, libsndfile and libgomp. The [Python requirements](requirements.txt) select a CPU-only PyTorch wheel for this platform.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -m streamlit run app.py
```

</details>

Open [the local app](http://127.0.0.1:8501/) to choose a portal.

### 3. Launch the landing page (optional)

In another terminal, run these commands from the repository root.

```sh
cd landing-page
npm ci
npm start
```

Open [the local landing page](http://127.0.0.1:5173/) and select **Start AI Attendance**. The [launcher](landing-page/start.js) reuses a running Streamlit server or starts one from `.venv` when `VITE_APP_URL` is unset. Press Ctrl+C to stop the processes it started.

## Tests

The [16 regression tests](tests/test_attendance.py) use synthetic inputs and mocked database calls. They cover recognition thresholds, invalid audio, unrelated photos, incomplete voice enrollment, review and discard, roster changes and save retries.

Run from the repository root with the virtual environment activated.

```sh
python -m unittest discover -s tests -v
```

## Deployment

| Service | Configuration |
|---|---|
| [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) | Select `Krish0503/AttenIQ` or your fork, branch `main`, entry point `app.py` and Python **3.12**. Add both Supabase values to [Secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management). Check the build logs and app visibility. |
| [Vercel](https://vercel.com/docs/builds/configure-a-build) | Choose `landing-page` as the root, **Vite** as the framework, `npm ci` to install, `npm run build:deploy` to build and `dist` as the output. Set `VITE_APP_URL` to the deployed Streamlit HTTPS URL before building. |

<details>
<summary>Other landing page commands</summary>

Run these in `landing-page/` after `npm ci`.

| Command | Purpose |
|---|---|
| `npm run dev` | Start only the Vite development server. |
| `npm run build` | Create a local production build. |
| `npm run preview` | Preview the build on port 5173 after stopping the development server. |
| `npm run build:deploy` | Validate the hosted app URL and build the static site. |

</details>

## Privacy and limitations

- **Biometric data.** The app stores face and voice vectors in PostgreSQL. Raw photos and recordings stay out of database writes. Treat the vectors as sensitive and use a private instance for enrollment.
- **Identity.** Face sign-in has no liveness check. A photo can fool it. This project is a portfolio demonstration and should not be used for high-stakes identity checks.
- **Capture quality.** Each photo is limited to 20 MB and 24 megapixels. The app scales classroom images to fit within 1920 × 1920. Overlapping voices can merge into a single segment.
- **Evaluation.** The tests verify application behavior. Measuring recognition accuracy requires separate enrollment and test samples across devices, rooms and lighting conditions.

---

<p align="center">
  Built by <a href="https://github.com/Krish0503"><strong>Krish0503</strong></a>
  &nbsp; · &nbsp; <a href="https://attend-iq-05.vercel.app/">Live demo</a>
  &nbsp; · &nbsp; <a href="https://attendiq-05.streamlit.app/">Open the app</a>
</p>
