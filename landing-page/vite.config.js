import { defineConfig, loadEnv } from 'vite'

export default defineConfig(({ mode }) => {
  const { VITE_APP_URL: target } = loadEnv(mode, process.cwd(), 'VITE_')
  if (mode === 'deploy' || target) {
    let url
    try {
      url = new URL(target)
    } catch {
      throw new Error('Set VITE_APP_URL to the full URL of the hosted Streamlit app.')
    }
    if (url.username || url.password || !['http:', 'https:'].includes(url.protocol)) {
      throw new Error('VITE_APP_URL must be a public web address without credentials.')
    }
    if (mode === 'deploy' && (url.protocol !== 'https:' ||
      ['localhost', '127.0.0.1', '[::1]', '0.0.0.0'].includes(url.hostname))) {
      throw new Error('The deployed landing page needs a public HTTPS app URL.')
    }
  }
  return {}
})
