# AttendIQ

Teachers can take attendance from classroom photos or a spoken roll call, review the proposed marks, and save a class record. Students sign in with a photo, join subjects by code or QR invitation, and track their attendance.

![AttendIQ landing page with a sample face match and class roster](docs/landing.webp)

[Local setup](#local-setup) · [Community Cloud](#streamlit-community-cloud) · [Database schema](database/schema.sql) · [Tests](tests/test_attendance.py)

## How it works

| Step | Implementation |
| --- | --- |
| Open the app | The [React landing page](landing-page/src/main.jsx) links to a [Streamlit app](app.py) with separate teacher and student portals. |
| Create a class | Teachers register with a bcrypt-hashed password, create a subject and share a code or a Segno QR invitation. Students confirm enrollment. |
| Match faces | [Dlib](src/pipelines/face_pipeline.py) produces a 128-dimensional vector per face. A linear SVM proposes an identity, and a distance check rejects weak matches. A single profile uses distance alone. |
| Match voices | The [voice pipeline](src/pipelines/voice_pipeline.py) uses librosa and WebRTC to isolate speech. Resemblyzer on PyTorch compares 256-dimensional speaker vectors against the subject roster. |
| Review and save | The teacher checks the results and confirms or discards them. The app rechecks enrollment before saving. Supabase stores one row per student and class, and pandas groups rows into class history. |

## Local setup

Use **Python 3.12** for the app and **Node.js 22** for the optional landing page.

### 1. Configure Supabase

Run [database/schema.sql](database/schema.sql) once in a **new, empty** Supabase project. The schema restricts direct browser access. Copy the [secrets template](.streamlit/secrets.toml.example) to `.streamlit/secrets.toml` and set `SUPABASE_URL` and `SUPABASE_KEY`. You can also supply both as environment variables.

Keep the [server-only key](https://supabase.com/docs/guides/getting-started/api-keys) in the Python environment. Never commit it or expose it in a Vite variable.

### 2. Install and test

**Windows PowerShell** requires MSVC C++ Build Tools or MinGW-w64 GCC on PATH for WebRTC.

```powershell
.\setup-windows.ps1
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

<details>
<summary>Linux x86-64</summary>

Install a C compiler, Python headers, libsndfile and libgomp. The requirements select CPU-only PyTorch on this platform.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
```

</details>

### 3. Start the app

For Streamlit alone, activate the virtual environment and run `python -m streamlit run app.py` from the repository root. Open [the app](http://127.0.0.1:8501/).

To run both the landing page and Streamlit, use the local launcher from the repository root.

```sh
cd landing-page
npm ci
npm start
```

Open [the landing page](http://127.0.0.1:5173/) and select **Start AI Attendance**. The launcher reuses an existing Streamlit server. Ctrl+C stops the processes the launcher started.

## Streamlit Community Cloud

1. In [Community Cloud](https://share.streamlit.io/), choose **Create app** and select `Krish0503/AttenIQ`, branch `main`, entry point `app.py`. If you forked the project, select your own repository.
2. In **Advanced settings**, select Python 3.12 and add the two Supabase values to [Secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).
3. Select **Deploy**, check the logs, and verify app visibility. Keep the demo private when enrolling participants. Test both portals in separate browser sessions.

[Deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [Python packages](requirements.txt) · [Linux packages](packages.txt)

<details>
<summary>Optional React landing page</summary>

Run the following commands from `landing-page/` after `npm ci`.

| Command | Purpose |
| --- | --- |
| `npm run dev` | Run only the Vite development server. |
| `npm run build` | Create a local production build. |
| `npm run preview` | Preview that build on port 5173 after stopping the development server. |
| `npm run build:deploy` | Validate the hosted app URL and build the static site. |

For a separate static deployment, set `VITE_APP_URL` to the hosted Streamlit HTTPS URL in `.env.local` or the static host’s build settings. Publish only `dist/`. The landing page uses fictional sample records and requests no camera or microphone access.

</details>

## Limits and privacy

- Use an isolated demo database and consenting participants. Facial and voice embeddings are sensitive. The app stores embeddings in Postgres and keeps raw photos and recordings out of database writes. Face sign-in has no liveness check.
- Upload up to eight photos per analysis, each up to 20 MB and 24 megapixels. Classroom images are resized to fit within 1920 × 1920.
- Record one speaker at a time for up to three minutes. Use photos if any student lacks a voice profile. Silence, unreadable audio and sessions with no matches cannot produce an all-absent record.
- Partial matches can miss students. Review the whole roster and discard incorrect results. The automated tests cover application behavior with isolated data. Recognition accuracy in a real classroom requires separate evaluation.
