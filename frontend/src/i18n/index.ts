import i18n from 'i18next'
import LanguageDetector from 'i18next-browser-languagedetector'
import { initReactI18next } from 'react-i18next'
import frCommon from './locales/fr/common.json'
import frPublic from './locales/fr/public.json'
import frAdmin from './locales/fr/admin.json'
import enCommon from './locales/en/common.json'
import enPublic from './locales/en/public.json'
import enAdmin from './locales/en/admin.json'

const resources = {
  fr: { common: frCommon, public: frPublic, admin: frAdmin },
  en: { common: enCommon, public: enPublic, admin: enAdmin },
} as const

if (!i18n.isInitialized) {
  i18n
    .use(LanguageDetector)
    .use(initReactI18next)
    .init({
      resources,
      fallbackLng: 'fr',
      supportedLngs: ['fr', 'en'],
      defaultNS: 'common',
      ns: ['common', 'public', 'admin'],
      interpolation: { escapeValue: false },
      detection: {
        order: ['localStorage', 'navigator', 'htmlTag'],
        lookupLocalStorage: 'hotelconnect_language',
        caches: ['localStorage'],
      },
    })
}

const updateDocumentLanguage = (language: string) => {
  document.documentElement.lang = language.split('-')[0] === 'en' ? 'en' : 'fr'
  const isAdmin = window.location.pathname.startsWith('/administration')
  document.title = i18n.t(isAdmin ? 'admin:documentTitle' : 'public:documentTitle')
}

if (typeof document !== 'undefined') {
  updateDocumentLanguage(i18n.resolvedLanguage || i18n.language || 'fr')
  i18n.on('languageChanged', updateDocumentLanguage)
}

export default i18n
