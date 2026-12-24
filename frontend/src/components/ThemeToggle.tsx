import { useState } from 'react'
import { Moon, Sun } from 'lucide-react'
import { useTranslation } from 'react-i18next'

function readTheme() {
  return document.documentElement.dataset.theme === 'dark'
}

export default function ThemeToggle() {
  const { t } = useTranslation('common')
  const [dark, setDark] = useState(readTheme)

  function toggleTheme() {
    const next = !readTheme()
    document.documentElement.dataset.theme = next ? 'dark' : 'light'
    localStorage.setItem('hotelconnect_theme', next ? 'dark' : 'light')
    setDark(next)
  }

  return (
    <button
      type="button"
      className="theme-toggle"
      onClick={toggleTheme}
      aria-label={t(dark ? 'theme.switchToLight' : 'theme.switchToDark')}
      title={t(dark ? 'theme.switchToLight' : 'theme.switchToDark')}
      aria-pressed={dark}
    >
      {dark ? <Sun size={18} aria-hidden="true" /> : <Moon size={18} aria-hidden="true" />}
    </button>
  )
}
