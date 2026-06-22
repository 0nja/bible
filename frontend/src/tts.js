// Text-to-Speech wrapper around the browser Web Speech API (SpeechSynthesis).
// Offline, free, no external API. On Linux it uses the system voices exposed via
// speech-dispatcher — install espeak-ng to get a Malagasy (`mg`) voice:
//   sudo apt install espeak-ng speech-dispatcher
//
// Long text is split into short sentence chunks and queued, because Chrome stops
// a single utterance after ~15 seconds. This is what makes a full ~15-minute
// toriteny read to the end instead of cutting off.
const synth = typeof window !== 'undefined' ? window.speechSynthesis : null

export function isSupported() {
  return !!synth
}

export function loadVoices() {
  return new Promise((resolve) => {
    if (!synth) return resolve([])
    const ready = synth.getVoices()
    if (ready.length) return resolve(ready)
    const handler = () => {
      synth.removeEventListener('voiceschanged', handler)
      resolve(synth.getVoices())
    }
    synth.addEventListener('voiceschanged', handler)
    setTimeout(() => resolve(synth.getVoices()), 1200)
  })
}

export function pickMalagasyVoice(voices) {
  return voices.find((v) => /^mg(\b|[-_])/i.test(v.lang)) || null
}

const DEFAULTS = { voiceURI: '', rate: 1, pitch: 1, volume: 1 }
const MAX_CHUNK = 200

function chunk(text) {
  const sentences = text
    .split(/(?<=[.!?…:;])\s+|\n+/)
    .map((s) => s.trim())
    .filter(Boolean)
  const out = []
  for (const s of sentences) {
    if (s.length <= MAX_CHUNK) {
      out.push(s)
      continue
    }
    let cur = ''
    for (const w of s.split(/\s+/)) {
      if ((cur + ' ' + w).length > MAX_CHUNK) {
        if (cur) out.push(cur)
        cur = w
      } else {
        cur = cur ? cur + ' ' + w : w
      }
    }
    if (cur) out.push(cur)
  }
  return out
}

let _speaking = false

export function isSpeaking() {
  return _speaking
}

// handlers: { onend, onerror }
export function speak(text, settings = {}, handlers = {}) {
  if (!synth || !text) return false
  const cfg = { ...DEFAULTS, ...settings }
  const parts = chunk(text)
  if (!parts.length) return false

  synth.cancel()
  _speaking = true

  const start = () => {
    const voice = synth.getVoices().find((v) => v.voiceURI === cfg.voiceURI)
    let i = 0
    const next = () => {
      if (!_speaking) return
      if (i >= parts.length) {
        _speaking = false
        handlers.onend?.()
        return
      }
      const u = new SpeechSynthesisUtterance(parts[i++])
      if (voice) {
        u.voice = voice
        u.lang = voice.lang
      } else {
        u.lang = 'mg'
      }
      u.rate = cfg.rate
      u.pitch = cfg.pitch
      u.volume = cfg.volume
      u.onend = next
      u.onerror = () => {
        _speaking = false
        handlers.onerror?.()
      }
      synth.speak(u)
    }
    next()
  }

  // Small delay avoids a Chrome race where cancel()+speak() drops the first chunk.
  setTimeout(start, 60)
  return true
}

export function stop() {
  _speaking = false
  synth?.cancel()
}

// Flatten a generated sermon into a clean string for reading aloud.
export function sermonToSpeech(data) {
  const parts = []
  if (data.title) parts.push(data.title + '.')
  const passage = data.passage && data.passage.length ? data.passage : null
  if (passage) {
    for (const v of passage) parts.push(`${v.text} ${v.ref}.`)
  } else if (data.key_verse) {
    parts.push(`${data.key_verse.text} ${data.key_verse.ref}.`)
  }
  for (const s of data.sections || []) {
    const heading = (s.title || '').replace(/^[IVX]+\.\s*/, '')
    if (heading) parts.push(heading + '.')
    for (const p of s.paragraphs || []) parts.push(p)
    for (const pt of s.points || []) {
      if (pt.text && pt.ref) parts.push(`${pt.text} ${pt.ref}.`)
      else if (pt.text) parts.push(pt.text)
    }
  }
  return parts.join('\n').replace(/[«»"“”]/g, '')
}
