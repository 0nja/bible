// Circular 270° gauge (SVG). value is 0..100.
export default function Gauge({ label, value = 0, display, color = '#3f8576', size = 96 }) {
  const v = Math.max(0, Math.min(100, value || 0))
  const r = 38
  const circ = 2 * Math.PI * r
  const arc = 0.75 // 270° of the circle
  const track = circ * arc
  const filled = track * (v / 100)

  return (
    <div className="flex flex-col items-center">
      <svg width={size} height={size} viewBox="0 0 100 100">
        <g transform="rotate(135 50 50)">
          <circle
            cx="50"
            cy="50"
            r={r}
            fill="none"
            stroke="#d9ebe8"
            strokeWidth="9"
            strokeDasharray={`${track} ${circ}`}
            strokeLinecap="round"
          />
          <circle
            cx="50"
            cy="50"
            r={r}
            fill="none"
            stroke={color}
            strokeWidth="9"
            strokeDasharray={`${filled} ${circ}`}
            strokeLinecap="round"
          />
        </g>
        <text x="50" y="52" textAnchor="middle" fill="#143339" style={{ fontSize: '17px', fontWeight: 700 }}>
          {display ?? `${Math.round(v)}%`}
        </text>
      </svg>
      <span className="-mt-1 text-[11px] font-semibold uppercase tracking-wide text-petrol-600">
        {label}
      </span>
    </div>
  )
}
