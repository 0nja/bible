// SVG radar / spider chart. axes: [{ label, value (0..1) }].
export default function Radar({ axes = [], size = 210 }) {
  const cx = size / 2
  const cy = size / 2
  const R = size / 2 - 30
  const n = axes.length || 1

  const point = (i, radius) => {
    const a = -Math.PI / 2 + (i * 2 * Math.PI) / n
    return [cx + Math.cos(a) * radius, cy + Math.sin(a) * radius]
  }

  const rings = [0.25, 0.5, 0.75, 1]
  const data = axes
    .map((ax, i) => point(i, R * Math.max(0.03, Math.min(1, ax.value || 0))).join(','))
    .join(' ')

  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="mx-auto">
      {rings.map((rr, ri) => (
        <polygon
          key={ri}
          points={axes.map((_, i) => point(i, R * rr).join(',')).join(' ')}
          fill="none"
          stroke="#3f8576"
          strokeOpacity="0.35"
          strokeWidth="1"
        />
      ))}
      {axes.map((_, i) => {
        const [x, y] = point(i, R)
        return <line key={i} x1={cx} y1={cy} x2={x} y2={y} stroke="#3f8576" strokeOpacity="0.3" />
      })}
      <polygon points={data} fill="#86bcb3" fillOpacity="0.4" stroke="#b3d7d1" strokeWidth="2" />
      {axes.map((ax, i) => {
        const [x, y] = point(i, R * Math.max(0.03, Math.min(1, ax.value || 0)))
        return <circle key={i} cx={x} cy={y} r="2.5" fill="#d9ebe8" />
      })}
      {axes.map((ax, i) => {
        const [x, y] = point(i, R + 16)
        return (
          <text
            key={i}
            x={x}
            y={y}
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#b3d7d1"
            style={{ fontSize: '9px', fontWeight: 600 }}
          >
            {ax.label}
          </text>
        )
      })}
    </svg>
  )
}
