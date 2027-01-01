# AttendIQ landing page

From this folder, use Node.js 22 and run `npm ci` once, then `npm start`.
Open http://127.0.0.1:5173. The launcher reuses the app on port 8501 or starts
the parent project's Streamlit app with its existing Python virtual environment.
Ctrl+C stops the servers started by this command.

- `npm run dev` runs the landing page alone.
- `npm run build` produces a static site in `dist/`.
- `npm run preview` serves the build on port 5173 after the dev server stops.

For a separate deployment, set `VITE_APP_URL` in `.env.local` to the public
Streamlit URL and run `npm run build:deploy`. The deploy build rejects missing, loopback and HTTP URLs. Only deploy the contents of `dist/`. Keep Python
credentials on the application server. The landing page uses local fonts,
illustrative portraits and fictional classroom data. It never requests camera
or microphone access.
