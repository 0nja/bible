import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faPlay, faStop, faCircleExclamation, faRotateLeft } from '@fortawesome/free-solid-svg-icons'
import Knob from './Knob.jsx'
import Recorder from './Recorder.jsx'
import { read, stop } from '../ampaudio.js'

const SAMPLE = 'Ry havana malala, ity ny feon’ny mpitandrina. Andriamanitra tia anao, mahereza.'

function Rack({ title, children }) {
  return (
    <div className="rounded-lg border border-petrol-200 bg-white p-2">
      <div className="mb-1.5 text-center text-[10px] font-bold uppercase tracking-widest text-petrol-500">
        {title}
      </div>
      <div className="flex flex-wrap items-start justify-center gap-3">{children}</div>
    </div>
  )
}

export default function VoicePanel({ voices, settings, onChange, ttsAvailable, defaults }) {
  const set = (patch) => onChange({ ...settings, ...patch })
  const k = (key, props) => (
    <Knob {...props} value={settings[key]} onChange={(v) => set({ [key]: v })} />
  )

  return (
    <div className="border-b border-petrol-100 bg-petrol-50 px-4 py-3">
      <div className="grid grid-cols-1 gap-2 lg:grid-cols-5">
        <Rack title="Loharano">
          <label className="flex w-full flex-col items-center gap-1">
            <select
              value={settings.voice}
              onChange={(e) => set({ voice: e.target.value })}
              disabled={!ttsAvailable}
              className="w-full rounded border border-petrol-200 bg-white px-1 py-1 text-xs text-petrol-800"
            >
              {(voices && voices.length ? voices : [{ id: 'id', label: 'Indoneziana' }]).map((v) => (
                <option key={v.id} value={v.id}>
                  {v.label}
                </option>
              ))}
            </select>
            <span className="text-[10px] font-semibold uppercase tracking-wide text-petrol-700">
              Feo
            </span>
          </label>
          {k('espeakRate', { label: 'Rate', min: 80, max: 300, step: 5 })}
          {k('espeakPitch', { label: 'Pitch', min: 0, max: 99, step: 1 })}
        </Rack>

        <Rack title="Preamp">
          {k('preamp', { label: 'Preamp', min: 0.3, max: 2, step: 0.05, unit: '×' })}
          {k('drive', { label: 'Drive', min: 0, max: 100, step: 1 })}
        </Rack>

        <Rack title="Egalizera">
          {k('bass', { label: 'Bass', min: -18, max: 18, step: 1, unit: 'dB' })}
          {k('mid', { label: 'Mid', min: -18, max: 18, step: 1, unit: 'dB' })}
          {k('treble', { label: 'Treble', min: -18, max: 18, step: 1, unit: 'dB' })}
        </Rack>

        <Rack title="Effets">
          {k('compression', { label: 'Comp', min: 0, max: 100, step: 1 })}
          {k('reverb', { label: 'Reverb', min: 0, max: 1, step: 0.02, unit: '%' })}
          {k('pan', { label: 'Pan', min: -1, max: 1, step: 0.05 })}
        </Rack>

        <Rack title="Master">
          {k('speed', { label: 'Speed', min: 0.5, max: 1.5, step: 0.05, unit: '×' })}
          {k('volume', { label: 'Volume', min: 0, max: 1.5, step: 0.05, unit: '×' })}
        </Rack>
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-2">
        <button
          onClick={() => read(SAMPLE, settings)}
          disabled={!ttsAvailable}
          className="inline-flex items-center gap-1.5 rounded bg-petrol-600 px-3 py-1 text-xs font-semibold text-white hover:bg-petrol-700 disabled:opacity-50"
        >
          <FontAwesomeIcon icon={faPlay} /> Andramo ny feo
        </button>
        <button
          onClick={stop}
          className="inline-flex items-center gap-1.5 rounded border border-petrol-200 px-3 py-1 text-xs text-petrol-700 hover:bg-petrol-100"
        >
          <FontAwesomeIcon icon={faStop} /> Ajanony
        </button>
        {defaults && (
          <button
            onClick={() => onChange({ ...defaults })}
            className="inline-flex items-center gap-1.5 rounded border border-petrol-200 px-3 py-1 text-xs text-petrol-500 hover:bg-petrol-100"
          >
            <FontAwesomeIcon icon={faRotateLeft} /> Averina
          </button>
        )}
        {!ttsAvailable && (
          <span className="inline-flex items-center gap-1.5 text-xs text-amber-600">
            <FontAwesomeIcon icon={faCircleExclamation} />
            espeak-ng tsy hita — feon’ny navigateur no ampiasaina (parametre 3 ihany).
          </span>
        )}
      </div>

      <Recorder settings={settings} />
    </div>
  )
}
