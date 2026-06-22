import { useEffect, useState } from 'react'
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import {
  faMicrochip,
  faMemory,
  faDatabase,
  faBrain,
  faServer,
  faChartLine,
  faCircle,
} from '@fortawesome/free-solid-svg-icons'
import Gauge from './Gauge.jsx'
import Radar from './Radar.jsx'
import { getSystem } from '../api.js'

function Stat({ icon, label, value, sub }) {
  return (
    <div className="rounded-lg border border-petrol-100 bg-white px-3 py-2">
      <div className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wide text-petrol-400">
        <FontAwesomeIcon icon={icon} />
        {label}
      </div>
      <div className="mt-0.5 font-mono text-sm font-bold text-petrol-900">{value}</div>
      {sub && <div className="text-[10px] text-petrol-400">{sub}</div>}
    </div>
  )
}

export default function SystemDashboard() {
  const [d, setD] = useState(null)

  useEffect(() => {
    let stop = false
    let t
    const poll = async () => {
      try {
        const data = await getSystem()
        if (!stop) setD(data)
      } catch {
        /* backend not ready */
      }
      t = setTimeout(poll, 3000)
    }
    poll()
    return () => {
      stop = true
      clearTimeout(t)
    }
  }, [])

  if (!d) return null
  const s = d.system || {}
  const ram = s.ram || {}
  const m = d.model || {}
  const ds = d.dataset || {}
  const gpu = s.gpu
  const acc = m.intent_accuracy != null ? Math.round(m.intent_accuracy * 100) : null
  const vramPct = gpu && gpu.vram_total_mb ? (gpu.vram_used_mb / gpu.vram_total_mb) * 100 : 0

  const axes = [
    { label: 'CPU', value: (s.cpu_percent || 0) / 100 },
    { label: 'RAM', value: (ram.percent || 0) / 100 },
    { label: 'Learning', value: (d.learning_percent || 0) / 100 },
    { label: 'Accuracy', value: (acc || 0) / 100 },
    { label: 'Dataset', value: Math.min(1, (ds.verses || 0) / 31030) },
  ]

  return (
    <div className="overflow-hidden rounded-2xl border border-petrol-100 bg-white shadow-sm">
      <div className="flex items-center justify-between border-b border-petrol-100 px-4 py-2.5">
        <span className="flex items-center gap-2 text-sm font-semibold text-petrol-800">
          <FontAwesomeIcon icon={faChartLine} className="text-petrol-500" />
          Fanaraha-maso — rafitra &amp; fianarana
        </span>
        <span className="flex items-center gap-1.5 text-[11px] font-semibold text-petrol-500">
          <FontAwesomeIcon icon={faCircle} className="animate-pulse text-[7px] text-emerald-500" />
          {d.device} · {d.models_ready ? 'mandeha' : 'tsy vonona'}
        </span>
      </div>

      <div className="grid gap-4 p-4 lg:grid-cols-2">
        {/* Radar on dark petrol */}
        <div className="flex items-center justify-center rounded-xl bg-petrol-950 py-2">
          <Radar axes={axes} />
        </div>

        {/* Gauges */}
        <div className="grid grid-cols-2 gap-2 self-center">
          <Gauge label="CPU" value={s.cpu_percent} color="#3f8576" />
          <Gauge label="RAM" value={ram.percent} color="#549b8c" />
          <Gauge
            label="VRAM"
            value={vramPct}
            display={gpu ? `${Math.round(vramPct)}%` : 'CPU'}
            color="#86bcb3"
          />
          <Gauge
            label="Learning"
            value={d.learning_percent}
            color="#28574f"
            display={`${d.learning_percent || 0}%`}
          />
        </div>
      </div>

      {/* Stat chips */}
      <div className="grid grid-cols-2 gap-2 px-4 pb-4 sm:grid-cols-3 lg:grid-cols-6">
        <Stat icon={faDatabase} label="Dataset" value={(ds.verses || 0).toLocaleString()} sub={`${ds.books || 0} boky`} />
        <Stat icon={faBrain} label="Vocab BPE" value={(m.subword_vocab || 0).toLocaleString()} sub={`${m.vector_dims || 0} dim`} />
        <Stat icon={faChartLine} label="Accuracy" value={acc != null ? `${acc}%` : '—'} sub={`${(m.intents || []).length} intent`} />
        <Stat icon={faServer} label="Proc" value="CPU" sub={`${s.cpu_cores || '?'} cores · ${s.cpu_percent || 0}%`} />
        <Stat icon={faMemory} label="RAM (app)" value={`${s.process_ram_mb || 0} MB`} sub={`${ram.used_mb || 0}/${ram.total_mb || 0} MB`} />
        <Stat
          icon={faMicrochip}
          label="GPU"
          value={gpu ? gpu.name.replace('NVIDIA GeForce ', '') : 'Tsy misy'}
          sub={gpu ? `VRAM ${gpu.vram_used_mb}/${gpu.vram_total_mb} MB` : 'CPU ihany'}
        />
      </div>
    </div>
  )
}
