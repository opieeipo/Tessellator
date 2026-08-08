import { useState } from 'react'
import { useTranslation } from 'react-i18next'

type Theme = 'light' | 'dark'

function current(): Theme {
  return (document.documentElement.getAttribute('data-theme') as Theme) ?? 'light'
}

/** User override of `prefers-color-scheme`, persisted to localStorage. */
export function ThemeToggle() {
  const { t } = useTranslation()
  const [theme, setTheme] = useState<Theme>(current)

  function toggle() {
    const next: Theme = theme === 'dark' ? 'light' : 'dark'
    document.documentElement.setAttribute('data-theme', next)
    localStorage.setItem('tessellator-theme', next)
    setTheme(next)
  }

  return (
    <button
      onClick={toggle}
      aria-label={t('theme.toggle')}
      className="transition-ui px-2 py-1 text-sm text-text-muted hover:text-text"
    >
      {t(theme === 'dark' ? 'theme.dark' : 'theme.light')}
    </button>
  )
}
