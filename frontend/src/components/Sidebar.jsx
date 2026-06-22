import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import {
  faClockRotateLeft,
  faTrashCan,
  faComment,
  faAnglesLeft,
} from '@fortawesome/free-solid-svg-icons'

const INTENT_SHORT = {
  toriteny: 'Toriteny',
  fanazavana: 'Fanazavana',
  fampaherezana: 'Fampaherezana',
}

export default function Sidebar({ history, onPick, onClear, open, onClose }) {
  if (!open) return null
  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-petrol-100 bg-white">
      <div className="flex items-center justify-between border-b border-petrol-100 px-4 py-3">
        <span className="flex items-center gap-2 text-sm font-semibold text-petrol-800">
          <FontAwesomeIcon icon={faClockRotateLeft} className="text-petrol-500" />
          Tantara
        </span>
        <div className="flex items-center gap-3">
          {history.length > 0 && (
            <button
              onClick={onClear}
              className="text-xs text-petrol-400 transition hover:text-rose-500"
              title="Fafao ny tantara"
            >
              <FontAwesomeIcon icon={faTrashCan} />
            </button>
          )}
          <button
            onClick={onClose}
            className="text-xs text-petrol-400 transition hover:text-petrol-700"
            title="Afeno ny tantara"
          >
            <FontAwesomeIcon icon={faAnglesLeft} />
          </button>
        </div>
      </div>

      <div className="scroll-thin flex-1 overflow-y-auto p-2">
        {history.length === 0 ? (
          <p className="px-2 py-4 text-xs text-petrol-400">
            Mbola tsy misy fanontaniana. Ny fanontanianao dia ho hita eto.
          </p>
        ) : (
          <ul className="space-y-1">
            {history.map((h, i) => (
              <li key={i}>
                <button
                  onClick={() => onPick(h)}
                  className="group w-full rounded-lg px-2.5 py-2 text-left transition hover:bg-petrol-50"
                >
                  <span className="flex items-start gap-2">
                    <FontAwesomeIcon
                      icon={faComment}
                      className="mt-0.5 text-petrol-300 group-hover:text-petrol-500"
                    />
                    <span className="min-w-0">
                      <span className="line-clamp-2 text-sm text-petrol-900">{h.text}</span>
                      {h.intent && (
                        <span className="text-[10px] uppercase tracking-wide text-petrol-400">
                          {INTENT_SHORT[h.intent] || h.intent}
                        </span>
                      )}
                    </span>
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </aside>
  )
}
