// Localization for the web interface.
//
// No user-facing literal anywhere in a component: every string goes through
// `t()`. Keys are namespaced by screen and live in src/locales/<lang>.json.
// The source locale is English; adding a locale is a JSON file plus one entry
// in `resources`.
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'

import en from './locales/en.json'

export const SOURCE_LOCALE = 'en'
export const SUPPORTED_LOCALES = ['en'] as const

void i18n.use(initReactI18next).init({
  resources: { en: { translation: en } },
  lng: localStorage.getItem('tessellator-locale') ?? SOURCE_LOCALE,
  fallbackLng: SOURCE_LOCALE,
  interpolation: { escapeValue: false },
  // A missing key is a bug, not a fallback opportunity — surface it in dev.
  saveMissing: import.meta.env.DEV,
})

export default i18n
