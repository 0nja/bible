import { useRef } from 'react'

// A draggable rotary knob (amplifier style). Drag up/down or use the wheel to
// change the value; double-click resets to the middle of the range.
export default function Knob({ label, value, min, max, step = 0.01, unit = '', onChange, size = 56 }) {
  const drag = useRef(null)
  const range = max - min || 1
  const pct = Math.min(1, Math.max(0, (value - min) / range))
  const angle = -135 + pct * 270

  const clamp = (v) => {
    v = Math.min(max, Math.max(min, v))
    const snapped = Math.round(v / step) * step
    return parseFloat(snapped.toFixed(4))
  }

  const pointerY = (e) => (e.touches ? e.touches[0].clientY : e.clientY)

  function onMove(e) {
    if (!drag.current) return
    if (e.cancelable) e.preventDefault()
    const dy = drag.current.y - pointerY(e)
    onChange(clamp(drag.current.v + (dy / 160) * range))
  }
  function onUp() {
    drag.current = null
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
    window.removeEventListener('touchmove', onMove)
    window.removeEventListener('touchend', onUp)
  }
  function onDown(e) {
    if (e.cancelable) e.preventDefault()
    drag.current = { y: pointerY(e), v: value }
    window.addEventListener('mousemove', onMove)
    window.addEventListener('mouseup', onUp)
    window.addEventListener('touchmove', onMove, { passive: false })
    window.addEventListener('touchend', onUp)
  }
  function onWheel(e) {
    e.preventDefault()
    const inc = step * Math.max(1, Math.round(range / 50))
    onChange(clamp(value + (e.deltaY < 0 ? inc : -inc)))
  }

  const display =
    unit === '%'
      ? `${Math.round(pct * 100)}%`
      : `${Math.abs(value) >= 10 || step >= 1 ? Math.round(value) : value.toFixed(2)}${unit}`

  return (
    <div className="flex select-none flex-col items-center gap-1">
      <svg
        width={size}
        height={size}
        viewBox="0 0 100 100"
        onMouseDown={onDown}
        onTouchStart={onDown}
        onWheel={onWheel}
        onDoubleClick={() => onChange(clamp((min + max) / 2))}
        className="cursor-ns-resize touch-none"
      >
        {/* range arc ticks */}
        {Array.from({ length: 11 }).map((_, k) => {
          const a = (-135 + (k / 10) * 270) * (Math.PI / 180)
          const x1 = 50 + Math.sin(a) * 44
          const y1 = 50 - Math.cos(a) * 44
          const x2 = 50 + Math.sin(a) * 48
          const y2 = 50 - Math.cos(a) * 48
          return <line key={k} x1={x1} y1={y1} x2={x2} y2={y2} stroke="#b3d7d1" strokeWidth="2" />
        })}
        <circle cx="50" cy="50" r="38" fill="#0c2329" stroke="#28574f" strokeWidth="3" />
        <circle cx="50" cy="50" r="27" fill="#143339" stroke="#3f8576" strokeWidth="1" />
        <g transform={`rotate(${angle} 50 50)`}>
          <line x1="50" y1="50" x2="50" y2="22" stroke="#86bcb3" strokeWidth="5" strokeLinecap="round" />
        </g>
      </svg>
      <span className="text-[10px] font-semibold uppercase leading-none tracking-wide text-petrol-700">
        {label}
      </span>
      <span className="font-mono text-[10px] leading-none text-petrol-400">{display}</span>
    </div>
  )
}
