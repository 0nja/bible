import { useRef, useState } from 'react'
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import {
  faMicrophone,
  faStop,
  faPlay,
  faSliders,
  faDownload,
  faTrash,
  faCircle,
} from '@fortawesome/free-solid-svg-icons'
import { playBlob } from '../ampaudio.js'

function fmt(s) {
  const m = Math.floor(s / 60)
  return `${m}:${String(s % 60).padStart(2, '0')}`
}

// Record your own voice, listen, play it through the amplifier, or download it.
// (It captures audio; it does NOT synthesize new text in your voice.)
export default function Recorder({ settings }) {
  const [recording, setRecording] = useState(false)
  const [seconds, setSeconds] = useState(0)
  const [clips, setClips] = useState([])
  const [error, setError] = useState('')
  const mr = useRef(null)
  const chunks = useRef([])
  const timer = useRef(null)
  const started = useRef(0)

  async function start() {
    setError('')
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const rec = new MediaRecorder(stream)
      chunks.current = []
      rec.ondataavailable = (e) => e.data.size && chunks.current.push(e.data)
      rec.onstop = () => {
        const blob = new Blob(chunks.current, { type: rec.mimeType || 'audio/webm' })
        const secs = Math.round((Date.now() - started.current) / 1000)
        setClips((c) => [{ url: URL.createObjectURL(blob), blob, secs, n: c.length + 1 }, ...c])
        stream.getTracks().forEach((t) => t.stop())
      }
      mr.current = rec
      rec.start()
      started.current = Date.now()
      setSeconds(0)
      timer.current = setInterval(() => setSeconds((s) => s + 1), 1000)
      setRecording(true)
    } catch {
      setError('Tsy nahazo alalana hampiasa ny mikrô. Hamarino ny navigateur.')
    }
  }

  function stop() {
    mr.current?.stop()
    clearInterval(timer.current)
    setRecording(false)
  }

  function remove(i) {
    setClips((c) => c.filter((_, idx) => idx !== i))
  }

  return (
    <div className="mt-3 rounded-lg border border-petrol-200 bg-white p-3">
      <div className="mb-2 text-[10px] font-bold uppercase tracking-widest text-petrol-500">
        Fandraisana feo (enregistrement)
      </div>

      <div className="flex flex-wrap items-center gap-2">
        {!recording ? (
          <button
            onClick={start}
            className="inline-flex items-center gap-1.5 rounded bg-rose-600 px-3 py-1 text-xs font-semibold text-white hover:bg-rose-700"
          >
            <FontAwesomeIcon icon={faMicrophone} /> Mandraka
          </button>
        ) : (
          <button
            onClick={stop}
            className="inline-flex items-center gap-1.5 rounded bg-petrol-700 px-3 py-1 text-xs font-semibold text-white hover:bg-petrol-800"
          >
            <FontAwesomeIcon icon={faStop} /> Ajanony
          </button>
        )}
        {recording && (
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-rose-600">
            <FontAwesomeIcon icon={faCircle} className="animate-pulse text-[7px]" />
            {fmt(seconds)}
          </span>
        )}
        <span className="text-[11px] text-petrol-400">
          Raisina, henoina, na alaina — tsy mamoaka teny vaovao amin'ny feonao.
        </span>
      </div>

      {error && <p className="mt-2 text-xs text-rose-600">{error}</p>}

      {clips.length > 0 && (
        <ul className="mt-3 space-y-2">
          {clips.map((c, i) => (
            <li
              key={i}
              className="flex flex-wrap items-center gap-2 rounded border border-petrol-100 bg-petrol-50 px-2.5 py-1.5"
            >
              <span className="text-xs font-semibold text-petrol-700">Feo #{c.n}</span>
              <span className="font-mono text-[10px] text-petrol-400">{fmt(c.secs)}</span>
              <audio src={c.url} controls className="h-7 max-w-[160px]" />
              <button
                onClick={() => playBlob(c.blob, settings)}
                className="inline-flex items-center gap-1 rounded bg-petrol-600 px-2 py-1 text-[11px] font-semibold text-white hover:bg-petrol-700"
                title="Vakio mandalo amin'ny amplifier"
              >
                <FontAwesomeIcon icon={faSliders} /> Amplifier
              </button>
              <a
                href={c.url}
                download={`feo-${c.n}.webm`}
                className="inline-flex items-center gap-1 rounded border border-petrol-200 px-2 py-1 text-[11px] text-petrol-700 hover:bg-petrol-100"
              >
                <FontAwesomeIcon icon={faDownload} /> Alao
              </a>
              <button
                onClick={() => remove(i)}
                className="ml-auto text-petrol-400 transition hover:text-rose-500"
                title="Fafao"
              >
                <FontAwesomeIcon icon={faTrash} />
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
