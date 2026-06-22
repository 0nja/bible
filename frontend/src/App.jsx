import { useEffect, useRef, useState } from 'react'
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import {
  faSliders,
  faBookBible,
  faBars,
  faTriangleExclamation,
  faHouse,
  faComments,
  faChartLine,
} from '@fortawesome/free-solid-svg-icons'
import Composer from './components/Composer.jsx'
import Message from './components/Message.jsx'
import Sidebar from './components/Sidebar.jsx'
import VoicePanel from './components/VoicePanel.jsx'
import WelcomeScreen from './components/WelcomeScreen.jsx'
import Thinking from './components/Thinking.jsx'
import SystemDashboard from './components/SystemDashboard.jsx'
import { generate, getHealth } from './api.js'
import { applySettings } from './ampaudio.js'

const VOICE_DEFAULTS = {
  voice: 'mlg',
  espeakRate: 150,
  espeakPitch: 50,
  speed: 1.0,
  preamp: 1.0,
  bass: 0,
  mid: 0,
  treble: 0,
  drive: 0,
  reverb: 0,
  compression: 0,
  pan: 0,
  volume: 1.0,
}

const NAV = [
  { id: 'home', label: 'Fandraisana', icon: faHouse },
  { id: 'chat', label: 'Resaka', icon: faComments },
  { id: 'monitor', label: 'Fanaraha-maso', icon: faChartLine },
]

function loadJSON(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback
  } catch {
    return fallback
  }
}

export default function App() {
  const [view, setView] = useState('home') // 'home' | 'chat' | 'monitor'
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [health, setHealth] = useState(null)
  const [voiceSettings, setVoiceSettings] = useState(() => ({
    ...VOICE_DEFAULTS,
    ...loadJSON('voiceSettings', {}),
  }))
  const [showVoice, setShowVoice] = useState(false)
  const [showSidebar, setShowSidebar] = useState(() => loadJSON('showSidebar', true))
  const [history, setHistory] = useState(() => loadJSON('history', []))
  const scrollRef = useRef(null)

  useEffect(() => {
    let stopped = false
    let timer
    const poll = async () => {
      try {
        const h = await getHealth()
        if (stopped) return
        setHealth(h)
        timer = setTimeout(poll, h.models_ready ? 15000 : 2000)
      } catch {
        if (stopped) return
        setHealth({ status: 'down' })
        timer = setTimeout(poll, 2000)
      }
    }
    poll()
    return () => {
      stopped = true
      clearTimeout(timer)
    }
  }, [])

  useEffect(() => {
    localStorage.setItem('voiceSettings', JSON.stringify(voiceSettings))
    applySettings(voiceSettings)
  }, [voiceSettings])

  useEffect(() => localStorage.setItem('showSidebar', JSON.stringify(showSidebar)), [showSidebar])
  useEffect(() => localStorage.setItem('history', JSON.stringify(history)), [history])

  useEffect(() => {
    if (view === 'chat')
      scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, loading, view])

  async function handleSend(text, intent) {
    setView('chat')
    setMessages((m) => [...m, { role: 'user', text }])
    setHistory((h) => [{ text, intent: intent || null }, ...h.filter((x) => x.text !== text)].slice(0, 50))
    setLoading(true)
    try {
      const data = await generate(text, intent)
      setMessages((m) => [...m, { role: 'assistant', data }])
    } catch (err) {
      const detail =
        err?.response?.data?.detail ||
        'Nisy olana tamin’ny fifandraisana amin’ny serivisy. Hamarino raha mandeha ny backend.'
      setMessages((m) => [...m, { role: 'assistant', error: detail }])
    } finally {
      setLoading(false)
    }
  }

  async function handleRegenerate(index, data) {
    const intent = data.intent_forced ? data.intent : null
    const fresh = await generate(data.message, intent)
    setMessages((m) => m.map((x, i) => (i === index ? { role: 'assistant', data: fresh } : x)))
  }

  const notReady = health && health.status === 'ok' && !health.models_ready
  const down = health && health.status === 'down'
  const isChat = view === 'chat'

  return (
    <div className="flex h-full bg-petrol-50">
      {isChat && showSidebar && (
        <Sidebar
          history={history}
          onPick={(h) => handleSend(h.text, h.intent)}
          onClear={() => setHistory([])}
          open
          onClose={() => setShowSidebar(false)}
        />
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex flex-wrap items-center justify-between gap-2 border-b border-petrol-100 bg-white px-5 py-3">
          <div className="flex items-center gap-3">
            {isChat && !showSidebar && (
              <button
                onClick={() => setShowSidebar(true)}
                className="flex h-9 w-9 items-center justify-center rounded-lg border border-petrol-200 text-petrol-600 transition hover:bg-petrol-50"
                title="Asehoy ny tantara"
              >
                <FontAwesomeIcon icon={faBars} />
              </button>
            )}
            <button onClick={() => setView('home')} className="flex items-center gap-3" title="Fandraisana">
              <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-petrol-700 text-white">
                <FontAwesomeIcon icon={faBookBible} />
              </span>
              <span className="text-left">
                <span className="block font-serif text-lg font-bold leading-tight text-petrol-900">
                  Mpanampy Mpitandrina <span className="text-petrol-500">AI</span>
                </span>
                <span className="block text-xs text-petrol-500">Baiboly Malagasy</span>
              </span>
            </button>
          </div>

          {/* Page navigation */}
          <nav className="flex items-center gap-1 rounded-xl bg-petrol-50 p-1">
            {NAV.map((n) => (
              <button
                key={n.id}
                onClick={() => setView(n.id)}
                className={`inline-flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium transition ${
                  view === n.id ? 'bg-white text-petrol-800 shadow-sm' : 'text-petrol-500 hover:text-petrol-700'
                }`}
              >
                <FontAwesomeIcon icon={n.icon} />
                <span className="hidden sm:inline">{n.label}</span>
              </button>
            ))}
          </nav>

          {isChat && (
            <button
              onClick={() => setShowVoice((v) => !v)}
              className={`inline-flex items-center gap-2 rounded-lg border px-3 py-1.5 text-sm font-medium transition ${
                showVoice
                  ? 'border-petrol-300 bg-petrol-50 text-petrol-700'
                  : 'border-petrol-200 text-petrol-600 hover:bg-petrol-50'
              }`}
              title="Amplifier ny feo"
            >
              <FontAwesomeIcon icon={faSliders} />
              Feo
            </button>
          )}
        </header>

        {isChat && showVoice && (
          <VoicePanel
            voices={health?.tts_voices || []}
            ttsAvailable={!!health?.tts_available}
            settings={voiceSettings}
            onChange={setVoiceSettings}
            defaults={VOICE_DEFAULTS}
          />
        )}

        {(notReady || down) && (
          <div className="flex items-center gap-2 border-b border-amber-200 bg-amber-50 px-5 py-2 text-sm text-amber-800">
            <FontAwesomeIcon icon={faTriangleExclamation} />
            {down
              ? 'Tsy tafaraka amin’ny backend (port 8000). Alefaso: npm run backend.'
              : 'Tsy mbola voaofana ny modely. Alefaso: npm run setup (na npm run train).'}
          </div>
        )}

        <main ref={scrollRef} className="scroll-thin flex-1 overflow-y-auto px-4 py-5">
          {view === 'home' && (
            <WelcomeScreen
              onSend={handleSend}
              onStart={() => setView('chat')}
              onMonitor={() => setView('monitor')}
            />
          )}

          {view === 'monitor' && (
            <div className="mx-auto max-w-3xl space-y-4 py-2">
              <h2 className="font-serif text-xl font-bold text-petrol-900">Fanaraha-maso</h2>
              <p className="text-sm text-petrol-500">
                Ny rafitra sy ny fianaran’ny IA — mandeha eo amin’ny processeur (CPU) eto an-toerana.
              </p>
              <SystemDashboard />
            </div>
          )}

          {isChat && (
            <div className="space-y-4">
              {messages.length === 0 && !loading && (
                <div className="mx-auto mt-16 max-w-sm text-center text-petrol-500">
                  <FontAwesomeIcon icon={faComments} className="text-3xl text-petrol-300" />
                  <p className="mt-3 text-sm">
                    Soraty eo ambany ny fanontanianao dia hanomboka ny resaka.
                  </p>
                </div>
              )}
              {messages.map((m, i) => (
                <Message
                  key={i}
                  message={m}
                  voiceSettings={voiceSettings}
                  onRegenerate={
                    m.role === 'assistant' && !m.error && m.data
                      ? () => handleRegenerate(i, m.data)
                      : undefined
                  }
                />
              ))}
              {loading && <Thinking />}
            </div>
          )}
        </main>

        {isChat && <Composer onSend={handleSend} disabled={loading || down} />}
      </div>
    </div>
  )
}
