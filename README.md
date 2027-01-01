# AttendIQ

AttendIQ lets a teacher take attendance from classroom photos or a spoken roll call. Students sign in with a photo, join a subject by code or link, and see their attendance history. The teacher reviews the proposed marks before anything is saved.

![AttendIQ landing page with illustrative face recognition and attendance previews](docs/landing.webp)

**Scope** — A portfolio project for a supervised demonstration with consenting participants and an isolated database. Face matching has no liveness check. Voice matching assumes one speaker at a time. Keep real student records out of this demo.

[Interview walkthrough](docs/interview.md) · [Database setup](database/schema.sql) · [Regression tests](tests/test_attendance.py)

## How it fits together

| Layer | Implementation |
| --- | --- |
| Landing page | HTML, CSS, JavaScript and React, bundled by Vite. The start links navigate to a separate Streamlit app. All preview records are fictional. |
| Application | Python and Streamlit render the teacher and student screens. Session state holds the active account, subject and pending review. |
| Enrollment | A teacher creates a subject and shares a code, an invitation URL or a Segno QR code. Students confirm an invitation before enrollment. |
| Face matching | Pillow normalizes images. Dlib finds faces and extracts 128 numbers per face. A linear scikit-learn SVM proposes an identity when multiple profiles exist. A distance check rejects weak matches. |
| Voice matching | librosa decodes 16 kHz mono audio and splits it at pauses. WebRTC voice detection and Resemblyzer on PyTorch produce speaker vectors. The app compares them with enrolled profiles. |
| Persistence | Supabase Postgres stores five related tables. bcrypt hashes teacher passwords. pandas groups a teacher’s attendance rows into class records. |

## Run locally

Use Python 3.12, Node.js 22 and a separate Supabase project for the demo. The model packages are large. Allow time for installation and the first recognition request.

1. In a **new, empty** Supabase project, execute [database/schema.sql](database/schema.sql) once. It creates tables and constraints and denies direct anonymous and authenticated client access. It deliberately fails if the tables already exist.
2. Copy [.streamlit/secrets.toml.example](.streamlit/secrets.toml.example) to `.streamlit/secrets.toml`. Set `SUPABASE_URL` and `SUPABASE_KEY` to the project URL and a **server-only secret key**. Alternatively, set both as environment variables. The app also supports the original local `streamlit/secrets.toml` location. Never commit either credentials file.
3. Install the Python environment. On Windows, use PowerShell from the repository root. The native WebRTC package needs MSVC C++ Build Tools or MinGW-w64 GCC on PATH.

```powershell
.\setup-windows.ps1
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On Linux x86-64, use a Python 3.12 environment with a C compiler, Python headers, libsndfile and libgomp. The requirements select CPU-only PyTorch automatically for this Linux target.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
```

4. Start the two local servers from the repository root.

```sh
cd landing-page
npm ci
npm start
```

Open [the landing page](http://127.0.0.1:5173/) and select **Start AI Attendance**. The launcher starts or reuses [Streamlit](http://127.0.0.1:8501/). The Python app can also run independently with `python -m streamlit run app.py` from the repository root in the activated environment.

## Deploy on Streamlit Community Cloud

The Python app runs directly from the repository root. Community Cloud installs the Python packages from `requirements.txt` and Linux packages from `packages.txt`. The React landing page is a separate static site and is optional.

1. Prepare an isolated Supabase demo project as described above. Keep the app private for an interview, since it accepts face and voice enrollment.
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/), select **Create app**, and choose **Yup, I have an app**. Connect the GitHub account that has access to this repository.
3. Select repository `Krish0503/AttenIQ`, branch `main`, and main file `app.py`. On a fork, select your own repository.
4. Under **Advanced settings**, select **Python 3.12**. Copy the two entries from the [secrets template](.streamlit/secrets.toml.example) into **Secrets** and replace the placeholders there. Use a [server-only key](https://supabase.com/docs/guides/getting-started/api-keys) for the new demo schema. Never paste credentials into GitHub or the React configuration.
5. Save the settings, select **Deploy**, then verify the app visibility in sharing settings. Check the build logs and open each portal. Test a class invitation in a second browser session, both attendance paths, discard, confirm and history with consenting participants.
6. To connect the separate landing page, set `VITE_APP_URL` to the actual HTTPS address assigned by Streamlit. In `landing-page`, run `npm ci` followed by `npm run build:deploy`. Publish only `dist/`. [Vite client variables](https://vite.dev/guide/env-and-mode) are visible to visitors.

See the official [deployment steps](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) and [secrets guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management). If the first recognition request is slow, allow time for the pretrained model to load. Rehearse on the hosted instance before the interview.

## Data and reliability

- The application writes face and optional voice embeddings, names and attendance records to Postgres. Its database writes exclude raw photos and recordings. Embeddings are sensitive biometric data.
- The server accepts up to eight classroom photos per analysis, with a 20 MB upload limit per file and a 24 megapixel image limit. It scales classroom images to fit within 1920 × 1920 before recognition.
- Recordings are limited to three minutes. If a student has no usable voice profile, use photos for that class. Silence, undecodable input, or a session with no matches cannot create an all-absent record.
- A partial match can still miss a student. Review the whole roster and discard incorrect results. There is no manual override or automatic speaker separation.
- Each confirmed review uses one UTC timestamp. The save path rechecks membership and compares any existing rows for that session before retrying. A fresh schema enforces uniqueness for each student, subject and timestamp.
- Automated tests run without database credentials and mock external writes. They test application behavior, not recognition accuracy in unfamiliar classrooms.

## Repository map

```text
app.py                    Streamlit entry point and role routing
src/screens/              Teacher and student workflows
src/components/           Dialogs, sharing, review and reusable UI
src/pipelines/            Face and voice processing
src/database/             Server-side configuration and queries
src/ui/                   Shared Streamlit styling
database/schema.sql       Fresh Supabase database bootstrap
landing-page/             React site and local launcher
tests/                    Isolated unit and Streamlit regression tests
docs/interview.md         Demo sequence, design decisions and limitations
```

Author — Krish
