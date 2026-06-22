// Web Audio "amplifier" for the espeak-ng speech coming from the backend.
//
//   espeak WAV  ->  preamp -> drive(WaveShaper) -> Bass/Mid/Treble (EQ)
//               ->  compressor -> [dry + reverb(Convolver)] -> pan -> master -> out
//
// Every knob in the UI maps to a real audio parameter here, and they can be
// turned live while a sermon is being read. Long text is synthesized chunk by
// chunk (with one-chunk prefetch) so a full ~15-minute toriteny plays smoothly.
import { speak as speechSpeak, stop as speechStop } from './tts.js'

let ctx = null
let nodes = null
let currentSource = null
let playToken = 0
let _playing = false

const MAX_CHUNK = 220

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
      } else cur = cur ? cur + ' ' + w : w
    }
    if (cur) out.push(cur)
  }
  return out
}

function makeImpulse(context, seconds = 2.4, decay = 2.6) {
  const rate = context.sampleRate
  const len = Math.floor(rate * seconds)
  const buf = context.createBuffer(2, len, rate)
  for (let c = 0; c < 2; c++) {
    const data = buf.getChannelData(c)
    for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, decay)
  }
  return buf
}

function driveCurve(amount) {
  const k = (amount || 0) * 4
  const n = 2048
  const curve = new Float32Array(n)
  for (let i = 0; i < n; i++) {
    const x = (i * 2) / n - 1
    curve[i] = ((1 + k) * x) / (1 + k * Math.abs(x))
  }
  return curve
}

function buildGraph(context) {
  const input = context.createGain()
  const drive = context.createWaveShaper()
  drive.oversample = '2x'
  const bass = context.createBiquadFilter()
  bass.type = 'lowshelf'
  bass.frequency.value = 220
  const mid = context.createBiquadFilter()
  mid.type = 'peaking'
  mid.frequency.value = 1100
  mid.Q.value = 0.9
  const treble = context.createBiquadFilter()
  treble.type = 'highshelf'
  treble.frequency.value = 3400
  const comp = context.createDynamicsCompressor()
  const dry = context.createGain()
  const wet = context.createGain()
  wet.gain.value = 0
  const reverb = context.createConvolver()
  reverb.buffer = makeImpulse(context)
  const pan = context.createStereoPanner()
  const master = context.createGain()

  input.connect(drive)
  drive.connect(bass)
  bass.connect(mid)
  mid.connect(treble)
  treble.connect(comp)
  comp.connect(dry)
  comp.connect(reverb)
  reverb.connect(wet)
  dry.connect(pan)
  wet.connect(pan)
  pan.connect(master)
  master.connect(context.destination)

  return { input, drive, bass, mid, treble, comp, dry, wet, reverb, pan, master }
}

function ensure() {
  if (!ctx) {
    ctx = new (window.AudioContext || window.webkitAudioContext)()
    nodes = buildGraph(ctx)
  }
  return ctx
}

export function isAudioSupported() {
  return typeof window !== 'undefined' && !!(window.AudioContext || window.webkitAudioContext)
}

// Live-updatable knobs (EQ / reverb / drive / comp / pan / gains / speed).
export function applySettings(s) {
  if (!nodes || !ctx) return
  const t = ctx.currentTime
  const ramp = (param, val) => param.setTargetAtTime(val, t, 0.03)
  ramp(nodes.input.gain, s.preamp ?? 1)
  ramp(nodes.bass.gain, s.bass ?? 0)
  ramp(nodes.mid.gain, s.mid ?? 0)
  ramp(nodes.treble.gain, s.treble ?? 0)
  ramp(nodes.pan.pan, s.pan ?? 0)
  ramp(nodes.wet.gain, s.reverb ?? 0)
  ramp(nodes.dry.gain, 1 - (s.reverb ?? 0) * 0.4)
  ramp(nodes.master.gain, s.volume ?? 1)
  ramp(nodes.comp.threshold, -((s.compression ?? 0) * 0.5)) // 0 .. -50 dB
  nodes.comp.ratio.value = 1 + (s.compression ?? 0) * 0.11 // 1 .. 12
  nodes.drive.curve = driveCurve(s.drive ?? 0)
  if (currentSource) ramp(currentSource.playbackRate, s.speed ?? 1)
}

async function fetchBuffer(text, p) {
  const res = await fetch('/api/tts', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, voice: p.voice, rate: p.rate, pitch: p.pitch }),
  })
  if (!res.ok) throw new Error('tts ' + res.status)
  const buf = await res.arrayBuffer()
  return await ctx.decodeAudioData(buf)
}

// Read `text` through the amplifier. Falls back to the browser SpeechSynthesis
// if the backend espeak-ng endpoint is unavailable.
export async function read(text, settings, handlers = {}) {
  stop()
  if (!isAudioSupported()) return fallback(text, settings, handlers)
  ensure()
  try {
    await ctx.resume()
  } catch {
    /* ignore */
  }
  applySettings(settings)

  const parts = chunk(text)
  if (!parts.length) return false
  const synth = {
    voice: settings.voice || 'id',
    rate: Math.round(settings.espeakRate ?? 150),
    pitch: Math.round(settings.espeakPitch ?? 50),
  }

  const token = ++playToken
  _playing = true
  let i = 0
  let nextPromise = fetchBuffer(parts[0], synth).catch((e) => e)

  const playNext = async () => {
    if (token !== playToken) return
    if (i >= parts.length) {
      _playing = false
      handlers.onend?.()
      return
    }
    const buffer = await nextPromise
    if (token !== playToken) return
    if (!buffer || buffer instanceof Error) {
      // First chunk failed -> fall back; otherwise just stop gracefully.
      if (i === 0) {
        _playing = false
        return fallback(text, settings, handlers)
      }
      _playing = false
      handlers.onerror?.(buffer)
      return
    }
    i++
    nextPromise = i < parts.length ? fetchBuffer(parts[i], synth).catch((e) => e) : null

    const src = ctx.createBufferSource()
    src.buffer = buffer
    src.playbackRate.value = settings.speed ?? 1
    currentSource = src
    src.connect(nodes.input)
    src.onended = () => {
      if (token === playToken) playNext()
    }
    src.start()
  }
  playNext()
  return true
}

function fallback(text, settings, handlers) {
  // Map amp settings to the 3 SpeechSynthesis params as best we can.
  const ok = speechSpeak(
    text,
    {
      rate: Math.min(1.6, Math.max(0.5, (settings.espeakRate ?? 150) / 150)),
      pitch: Math.min(2, Math.max(0, (settings.espeakPitch ?? 50) / 50)),
      volume: Math.min(1, settings.volume ?? 1),
    },
    handlers,
  )
  _playing = ok
  return ok
}

export function isSpeaking() {
  return _playing
}

export function stop() {
  playToken++
  _playing = false
  if (currentSource) {
    try {
      currentSource.stop()
    } catch {
      /* already stopped */
    }
    currentSource = null
  }
  speechStop()
}

// Play a recorded audio Blob through the amplifier effects chain.
export async function playBlob(blob, settings = {}) {
  if (!isAudioSupported() || !blob) return false
  stop()
  ensure()
  try {
    await ctx.resume()
  } catch {
    /* ignore */
  }
  applySettings(settings)
  const token = ++playToken
  const audioBuffer = await ctx.decodeAudioData(await blob.arrayBuffer())
  if (token !== playToken) return false
  const src = ctx.createBufferSource()
  src.buffer = audioBuffer
  src.playbackRate.value = settings.speed ?? 1
  currentSource = src
  _playing = true
  src.connect(nodes.input)
  src.onended = () => {
    if (token === playToken) _playing = false
  }
  src.start()
  return true
}
