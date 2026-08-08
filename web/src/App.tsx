import { useState } from 'react'
import { useTranslation } from 'react-i18next'

import { ThemeToggle } from './components/ThemeToggle'

type Screen = 'adapters' | 'configure' | 'build' | 'inspect' | 'compare' | 'export'

const SCREENS: Screen[] = ['adapters', 'configure', 'build', 'inspect', 'compare', 'export']

export default function App() {
  const { t } = useTranslation()
  const [screen, setScreen] = useState<Screen>('adapters')

  return (
    <div className="min-h-screen flex flex-col">
      <header className="flex items-center gap-4 border-b border-border px-4 py-2">
        <span className="text-lg font-semibold">{t('app.name')}</span>
        <span className="text-sm text-text-muted">{t('app.tagline')}</span>
        <nav className="ml-auto flex gap-1" aria-label={t('app.name')}>
          {SCREENS.map((s) => (
            <button
              key={s}
              onClick={() => setScreen(s)}
              aria-current={screen === s ? 'page' : undefined}
              className={`transition-ui px-2 py-1 text-sm ${
                screen === s ? 'text-accent' : 'text-text-muted hover:text-text'
              }`}
            >
              {t(`nav.${s}`)}
            </button>
          ))}
        </nav>
        <ThemeToggle />
      </header>

      <main className="flex-1 p-4">
        <h1 className="text-xl">{t(`${screen}.title`)}</h1>
      </main>
    </div>
  )
}
