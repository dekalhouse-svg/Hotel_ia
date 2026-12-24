import { useTranslation } from 'react-i18next'
import './LanguageSwitcher.css'

export default function LanguageSwitcher() {
  const { i18n, t } = useTranslation('common')
  const language = i18n.resolvedLanguage?.startsWith('en') ? 'en' : 'fr'

  return (
    <label className="language-switcher">
      <span className="language-switcher-label">{t('language.label')}</span>
      <select
        aria-label={t('language.label')}
        value={language}
        onChange={(event) => void i18n.changeLanguage(event.target.value)}
      >
        <option value="fr">{t('language.french')}</option>
        <option value="en">{t('language.english')}</option>
      </select>
    </label>
  )
}
