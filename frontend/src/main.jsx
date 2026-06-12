import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

// Evict any stale service worker controlling this origin. localhost dev
// ports are shared across projects — a service worker registered by some
// OTHER app on this port can intercept and rebuild our requests (dropping
// the Authorization header). SkillConnect registers no service worker, so
// any found here is foreign: unregister it and reload once to escape it.
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.getRegistrations().then(regs => {
    if (regs.length > 0) {
      Promise.all(regs.map(r => r.unregister())).then(() => {
        console.warn(`[SkillConnect] Unregistered ${regs.length} stale service worker(s); reloading.`)
        window.location.reload()
      })
    }
  }).catch(() => { /* ignore — not critical */ })
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
