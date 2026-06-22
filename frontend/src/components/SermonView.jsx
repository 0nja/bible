import { useState } from 'react'
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import {
  faVolumeHigh,
  faStop,
  faQuoteLeft,
  faBookBible,
  faCopy,
  faCheck,
  faArrowsRotate,
} from '@fortawesome/free-solid-svg-icons'
import { sermonToSpeech } from '../tts.js'
import { read, stop } from '../ampaudio.js'

function sermonToText(data) {
  const lines = []
  if (data.title) lines.push(data.title, '')
  const passage = data.passage?.length ? data.passage : data.key_verse ? [data.key_verse] : []
  for (const v of passage) lines.push(`«${v.text}» — ${v.ref}`)
  if (passage.length) lines.push('')
  for (const s of data.sections || []) {
    lines.push(s.title)
    for (const p of s.paragraphs || []) lines.push(p)
    for (const pt of s.points || []) {
      if (pt.ref) lines.push(`• ${pt.label ? pt.label + '. ' : ''}«${pt.text}» — ${pt.ref}`)
      else lines.push(`• ${pt.text}`)
    }
    lines.push('')
  }
  return lines.join('\n').trim()
}

const INTENT_STYLES = {
  toriteny: 'bg-petrol-100 text-petrol-800',
  fanazavana: 'bg-amber-100 text-amber-800',
  fampaherezana: 'bg-rose-100 text-rose-800',
}

function ReadAloud({ data, voiceSettings }) {
  const [speaking, setSpeaking] = useState(false)

  function toggle() {
    if (speaking) {
      stop()
      setSpeaking(false)
      return
    }
    setSpeaking(true)
    read(sermonToSpeech(data), voiceSettings, {
      onend: () => setSpeaking(false),
      onerror: () => setSpeaking(false),
    })
  }

  return (
    <button
      onClick={toggle}
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold transition ${
        speaking
          ? 'bg-rose-100 text-rose-700 hover:bg-rose-200'
          : 'bg-petrol-600 text-white hover:bg-petrol-700'
      }`}
      title="Vakio mafy ny valiny"
    >
      <FontAwesomeIcon icon={speaking ? faStop : faVolumeHigh} />
      {speaking ? 'Ajanony' : 'Vakio'}
    </button>
  )
}

function VerseBlock({ verses }) {
  return (
    <blockquote className="rounded-md border-l-4 border-petrol-500 bg-petrol-50 px-4 py-3">
      <FontAwesomeIcon icon={faQuoteLeft} className="mb-1 text-petrol-300" />
      <div className="space-y-1.5">
        {verses.map((v) => (
          <p key={v.ref} className="font-serif italic leading-relaxed text-petrol-950">
            <span className="mr-1.5 align-top text-xs font-bold not-italic text-petrol-500">
              {v.verse}
            </span>
            {v.text}
          </p>
        ))}
      </div>
      <p className="mt-2 text-right text-sm font-semibold text-petrol-700">
        {verses[0].ref}
        {verses.length > 1 ? `-${verses[verses.length - 1].verse}` : ''}
      </p>
    </blockquote>
  )
}

function Point({ p }) {
  if (p.ref) {
    return (
      <li className="leading-relaxed">
        {p.label && <span className="font-semibold text-petrol-900">{p.label}. </span>}
        <span className="italic text-slate-700">“{p.text}”</span>
        <span className="font-medium text-petrol-700"> — {p.ref}</span>
        {p.comment && <p className="mt-1 text-slate-600">{p.comment}</p>}
      </li>
    )
  }
  return <li className="leading-relaxed text-slate-700">{p.text}</li>
}

function ActionButton({ icon, label, onClick, busy, spin }) {
  return (
    <button
      onClick={onClick}
      disabled={busy}
      className="inline-flex items-center gap-1.5 rounded-full bg-petrol-50 px-3 py-1 text-xs font-semibold text-petrol-700 transition hover:bg-petrol-100 disabled:opacity-60"
      title={label}
    >
      <FontAwesomeIcon icon={icon} spin={spin} />
      {label}
    </button>
  )
}

export default function SermonView({ data, voiceSettings, onRegenerate }) {
  const { title, intent, intent_label, detection, key_verse, passage, sections = [] } = data
  const headVerses = passage && passage.length ? passage : key_verse ? [key_verse] : []
  const [copied, setCopied] = useState(false)
  const [regenerating, setRegenerating] = useState(false)

  async function copy() {
    try {
      await navigator.clipboard.writeText(sermonToText(data))
      setCopied(true)
      setTimeout(() => setCopied(false), 1600)
    } catch {
      /* clipboard blocked */
    }
  }

  async function regenerate() {
    if (!onRegenerate) return
    setRegenerating(true)
    try {
      await onRegenerate()
    } finally {
      setRegenerating(false)
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2">
        <FontAwesomeIcon icon={faBookBible} className="text-petrol-500" />
        <h3 className="font-serif text-lg font-bold text-petrol-900">{title}</h3>
        <span
          className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
            INTENT_STYLES[intent] || 'bg-slate-100 text-slate-600'
          }`}
        >
          {intent_label}
        </span>
        {detection && (
          <span className="text-xs text-slate-400">
            {detection.method} · {(detection.confidence * 100).toFixed(0)}%
          </span>
        )}
        <span className="ml-auto flex flex-wrap items-center gap-1.5">
          <ReadAloud data={data} voiceSettings={voiceSettings} />
          <ActionButton
            icon={copied ? faCheck : faCopy}
            label={copied ? 'Voadika' : 'Adikao'}
            onClick={copy}
          />
          {onRegenerate && (
            <ActionButton
              icon={faArrowsRotate}
              label={regenerating ? 'Manao indray…' : 'Avereno'}
              onClick={regenerate}
              busy={regenerating}
              spin={regenerating}
            />
          )}
        </span>
      </div>

      {headVerses.length > 0 && <VerseBlock verses={headVerses} />}

      {sections.map((s) => (
        <section key={s.key}>
          <h4 className="mb-1 border-b border-petrol-100 pb-1 font-semibold uppercase tracking-wide text-petrol-800">
            {s.title}
          </h4>
          {s.paragraphs?.map((p, i) => (
            <p key={i} className="mb-2 leading-relaxed text-slate-700">
              {p}
            </p>
          ))}
          {s.points?.length > 0 && (
            <ul className="ml-1 list-inside list-disc space-y-2 marker:text-petrol-400">
              {s.points.map((p, i) => (
                <Point key={i} p={p} />
              ))}
            </ul>
          )}
        </section>
      ))}
    </div>
  )
}
