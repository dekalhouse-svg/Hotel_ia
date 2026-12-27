import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import AdminApp from './AdminApp'
import './i18n'
import './style.css'
import 'leaflet/dist/leaflet.css'

const savedTheme = localStorage.getItem('hotelconnect_theme')
document.documentElement.dataset.theme = savedTheme === 'dark' ? 'dark' : 'light'

const root = window.location.pathname.startsWith('/administration') ? <AdminApp /> : <App />
ReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode>{root}</React.StrictMode>)

if ('serviceWorker' in navigator && import.meta.env.PROD) { window.addEventListener('load', () => { navigator.serviceWorker.register('/service-worker.js').catch(() => {}) }) }
