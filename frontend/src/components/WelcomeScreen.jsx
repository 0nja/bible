import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import {
  faBookOpen,
  faLightbulb,
  faHandHoldingHeart,
  faMagnifyingGlass,
  faArrowRight,
  faComments,
  faChartLine,
} from '@fortawesome/free-solid-svg-icons'

const FEATURES = [
  {
    icon: faBookOpen,
    title: 'Toriteny',
    desc: 'Toriteny voarindra (~15 min) avy amin’andinin-teny na lohahevitra.',
    color: 'bg-petrol-100 text-petrol-700',
  },
  {
    icon: faLightbulb,
    title: 'Fanazavana',
    desc: 'Hazavao ny hevitry ny andinin-teny na teny manokana.',
    color: 'bg-amber-100 text-amber-700',
  },
  {
    icon: faHandHoldingHeart,
    title: 'Fampaherezana',
    desc: 'Teny mampahery sy mampionona rehefa kivy na sahirana.',
    color: 'bg-rose-100 text-rose-700',
  },
]

const EXAMPLES = [
  'Toriteny Lioka 15:11-24',
  'Toriteny momba ny fitiavana',
  'Hazavao ny Jaona 3:16',
  'salama',
  'Malahelo aho, mila fampaherezana',
]

function HeroArt() {
  // Crafted SVG (offline, no external image): an open book radiating light.
  return (
    <svg viewBox="0 0 240 160" className="h-40 w-full" role="img" aria-label="Baiboly">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#28574f" />
          <stop offset="1" stopColor="#0c2329" />
        </linearGradient>
        <radialGradient id="glow" cx="50%" cy="38%" r="55%">
          <stop offset="0" stopColor="#86bcb3" stopOpacity="0.9" />
          <stop offset="1" stopColor="#86bcb3" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width="240" height="160" fill="url(#sky)" />
      <circle cx="120" cy="60" r="80" fill="url(#glow)" />
      {[...Array(9)].map((_, i) => {
        const a = (-80 + i * 20) * (Math.PI / 180)
        return (
          <line
            key={i}
            x1="120"
            y1="92"
            x2={120 + Math.sin(a) * 120}
            y2={92 - Math.cos(a) * 120}
            stroke="#549b8c"
            strokeWidth="1.5"
            strokeOpacity="0.35"
          />
        )
      })}
      {/* open book */}
      <path d="M120 96 C96 84 64 84 44 92 L44 128 C64 120 96 120 120 132 Z" fill="#f2f8f7" stroke="#b3d7d1" />
      <path d="M120 96 C144 84 176 84 196 92 L196 128 C176 120 144 120 120 132 Z" fill="#d9ebe8" stroke="#b3d7d1" />
      <line x1="120" y1="96" x2="120" y2="132" stroke="#3f8576" strokeWidth="2" />
      {[0, 1, 2].map((r) => (
        <g key={r} stroke="#86bcb3" strokeWidth="1.4">
          <line x1="56" y1={100 + r * 8} x2="108" y2={97 + r * 8} />
          <line x1="132" y1={97 + r * 8} x2="184" y2={100 + r * 8} />
        </g>
      ))}
    </svg>
  )
}

export default function WelcomeScreen({ onSend, onStart, onMonitor }) {
  return (
    <div className="mx-auto max-w-2xl space-y-6 py-6">
      {/* Hero */}
      <div className="overflow-hidden rounded-2xl border border-petrol-100 bg-white shadow-sm">
        <HeroArt />
        <div className="px-6 py-5 text-center">
          <h2 className="font-serif text-2xl font-bold text-petrol-900">
            Tongasoa amin’ny Mpanampy Mpitandrina
          </h2>
          <p className="mx-auto mt-2 max-w-md text-sm text-petrol-600">
            Soraty ny lohahevitra, andinin-teny (ohatra <em>Lioka 15:11-24</em>), na fihetseham-po
            iray — na teny tokana toy ny <strong>“salama”</strong> — dia hamaly anao amin’ny tenin’ny
            Baiboly Malagasy ny mpanampy.
          </p>
          <div className="mt-5 flex flex-wrap items-center justify-center gap-2">
            <button
              onClick={onStart}
              className="inline-flex items-center gap-2 rounded-xl bg-petrol-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-petrol-800"
            >
              <FontAwesomeIcon icon={faComments} />
              Hiresaka
            </button>
            <button
              onClick={onMonitor}
              className="inline-flex items-center gap-2 rounded-xl border border-petrol-200 px-5 py-2.5 text-sm font-semibold text-petrol-700 transition hover:bg-petrol-50"
            >
              <FontAwesomeIcon icon={faChartLine} />
              Hijery ny rafitra
            </button>
          </div>
        </div>
      </div>

      {/* Feature cards */}
      <div className="grid gap-3 sm:grid-cols-3">
        {FEATURES.map((f) => (
          <div
            key={f.title}
            className="rounded-xl border border-petrol-100 bg-white p-4 shadow-sm transition hover:shadow-md"
          >
            <span className={`inline-flex h-10 w-10 items-center justify-center rounded-lg ${f.color}`}>
              <FontAwesomeIcon icon={f.icon} />
            </span>
            <h3 className="mt-3 font-semibold text-petrol-900">{f.title}</h3>
            <p className="mt-1 text-xs leading-relaxed text-petrol-500">{f.desc}</p>
          </div>
        ))}
      </div>

      {/* Examples */}
      <div>
        <p className="mb-2 flex items-center gap-2 text-sm font-semibold text-petrol-700">
          <FontAwesomeIcon icon={faMagnifyingGlass} className="text-petrol-400" />
          Andramo ireto:
        </p>
        <div className="flex flex-wrap gap-2">
          {EXAMPLES.map((ex) => (
            <button
              key={ex}
              onClick={() => onSend(ex, null)}
              className="group inline-flex items-center gap-2 rounded-full border border-petrol-200 bg-white px-3.5 py-1.5 text-sm text-petrol-700 transition hover:border-petrol-400 hover:bg-petrol-50"
            >
              {ex}
              <FontAwesomeIcon
                icon={faArrowRight}
                className="text-petrol-300 transition group-hover:translate-x-0.5 group-hover:text-petrol-500"
              />
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
