// One command for local development. Reuse Streamlit if it's already running.
import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { join } from 'node:path'
import { createServer, loadEnv } from 'vite'

const root = fileURLToPath(new URL('../', import.meta.url))
const windows = process.platform === 'win32'
const python = join(root, '.venv', windows ? 'Scripts/python.exe' : 'bin/python')
const env = loadEnv('development', process.cwd())
let app
let server
let closing = false

async function running() {
  try {
    const r = await fetch('http://127.0.0.1:8501/_stcore/health', {
      signal: AbortSignal.timeout(1400),
    })
    return r.ok && (await r.text()).trim() === 'ok'
  } catch {
    return false
  }
}

async function stop(code = 0) {
  if (closing) return
  closing = true
  if (app?.pid && app.exitCode === null) {
    if (windows) spawn('taskkill', ['/PID', String(app.pid), '/T', '/F'], { windowsHide: true })
    else app.kill()
  }
  await server?.close()
  process.exitCode = code
}
process.on('SIGINT', () => stop())
process.on('SIGTERM', () => stop())

try {
  if (!env.VITE_APP_URL && !(await running())) {
    if (!existsSync(python)) throw new Error('Set up the AttenIQ .venv before starting the app.')
    const args = [
      '-m',
      'streamlit',
      'run',
      'app.py',
      '--server.headless',
      'true',
      '--server.address',
      '127.0.0.1',
      '--server.port',
      '8501',
      '--browser.gatherUsageStats',
      'false',
    ]
    app = spawn(python, args, { cwd: root, stdio: 'inherit', windowsHide: true })
    app.on('error', (error) => {
      console.error(error.message)
      stop(1)
    })
    app.on('exit', (code) => stop(code ?? 1))
    for (let i = 0; i < 60 && !closing; i++) {
      if (await running()) break
      await new Promise((resolve) => setTimeout(resolve, 500))
    }
    if (!closing && !(await running())) throw new Error('Streamlit did not start on port 8501.')
  }
  if (!closing) {
    server = await createServer({ server: { host: '127.0.0.1', port: 5173, strictPort: true } })
    await server.listen()
    server.printUrls()
  }
} catch (error) {
  console.error(error.message)
  await stop(1)
}
