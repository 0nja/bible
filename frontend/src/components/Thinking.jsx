import { useEffect, useState } from 'react'
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faBrain, faCheck, faSpinner } from '@fortawesome/free-solid-svg-icons'

// A short "reflection" sequence shown while the answer is being prepared, so the
// user sees the assistant reasoning (read -> detect intent -> search -> compose).
const STEPS = [
  'Mamaky sy mandinika ny fanontaniana…',
  'Mamantatra ny tanjona (toriteny / fanazavana / fampaherezana)…',
  'Mikaroka andinin-teny mifanaraka ao amin’ny Baiboly…',
  'Mandrafitra ny valiny amim-pitandremana…',
]

export default function Thinking() {
  const [step, setStep] = useState(0)

  useEffect(() => {
    const id = setInterval(() => setStep((s) => Math.min(s + 1, STEPS.length - 1)), 1100)
    return () => clearInterval(id)
  }, [])

  return (
    <div className="flex justify-start">
      <div className="w-full max-w-[92%] rounded-2xl rounded-bl-sm border border-petrol-100 bg-white px-5 py-4 shadow-sm">
        <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-petrol-700">
          <FontAwesomeIcon icon={faBrain} className="text-petrol-400" />
          Mieritreritra…
        </div>
        <ul className="space-y-2">
          {STEPS.map((label, i) => {
            const done = i < step
            const active = i === step
            return (
              <li
                key={i}
                className={`flex items-center gap-2 text-sm transition ${
                  done ? 'text-petrol-500' : active ? 'text-petrol-800' : 'text-petrol-300'
                }`}
              >
                <span className="flex h-4 w-4 items-center justify-center">
                  {done ? (
                    <FontAwesomeIcon icon={faCheck} className="text-petrol-500" />
                  ) : active ? (
                    <FontAwesomeIcon icon={faSpinner} spin />
                  ) : (
                    <span className="h-1.5 w-1.5 rounded-full bg-petrol-200" />
                  )}
                </span>
                {label}
              </li>
            )
          })}
        </ul>
      </div>
    </div>
  )
}
