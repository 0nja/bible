import { useState } from 'react'
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faPaperPlane } from '@fortawesome/free-solid-svg-icons'

const INTENT_OPTIONS = [
  { value: 'auto', label: 'Mandeha ho azy' },
  { value: 'toriteny', label: 'Toriteny' },
  { value: 'fanazavana', label: 'Fanazavana' },
  { value: 'fampaherezana', label: 'Fampaherezana' },
]

const EXAMPLES = [
  'Toriteny Lioka 15:11-24',
  'Manaova toriteny momba ny fitiavana',
  'Hazavao ny Jaona 3:16',
  'Malahelo aho, mila fampaherezana',
]

export default function Composer({ onSend, disabled }) {
  const [text, setText] = useState('')
  const [intent, setIntent] = useState('auto')

  function submit(value) {
    const msg = (value ?? text).trim()
    if (!msg || disabled) return
    onSend(msg, intent === 'auto' ? null : intent)
    setText('')
  }

  return (
    <div className="border-t border-petrol-100 bg-white p-3">
      <div className="mb-2 flex flex-wrap gap-2">
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            onClick={() => submit(ex)}
            disabled={disabled}
            className="rounded-full border border-petrol-200 bg-petrol-50 px-3 py-1 text-xs text-petrol-700 transition hover:bg-petrol-100 disabled:opacity-50"
          >
            {ex}
          </button>
        ))}
      </div>

      <div className="flex items-end gap-2">
        <select
          value={intent}
          onChange={(e) => setIntent(e.target.value)}
          className="h-10 rounded-lg border border-petrol-200 bg-white px-2 text-sm text-petrol-800 focus:border-petrol-400 focus:outline-none"
          title="Karazana valiny tadiavina"
        >
          {INTENT_OPTIONS.map((o) => (
            <option key={o.value} value={o.value}>
              {o.label}
            </option>
          ))}
        </select>

        <textarea
          rows={1}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault()
              submit()
            }
          }}
          placeholder="Soraty eto ny fanontanianao (andinin-teny, lohahevitra, na fihetseham-po)…"
          className="max-h-32 min-h-[2.5rem] flex-1 resize-y rounded-lg border border-petrol-200 px-3 py-2 text-sm focus:border-petrol-400 focus:outline-none"
        />

        <button
          onClick={() => submit()}
          disabled={disabled || !text.trim()}
          className="inline-flex h-10 items-center gap-2 rounded-lg bg-petrol-700 px-4 text-sm font-semibold text-white transition hover:bg-petrol-800 disabled:opacity-50"
        >
          <FontAwesomeIcon icon={faPaperPlane} />
          Alefa
        </button>
      </div>
    </div>
  )
}
