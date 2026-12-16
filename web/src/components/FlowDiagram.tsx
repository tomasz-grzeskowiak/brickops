import { num } from '../lib/format'
import type { FlowResult, Stage } from '../lib/calc'
import { effectiveCapacity } from '../lib/calc'

interface Props {
  machines: number
  stages: Stage[]
  result: FlowResult
  bufferCapacity: number
  bufferLevel: number // boxes waiting in front of transport at the current simulated hour
  blocked: boolean
  running: boolean
}

const W = 960
const H = 300
const BOX_W = 150
const LANE_Y = 170

/**
 * Animated line view of the serial flow: moulding -> conveyor -> sorting -> buffer & packaging.
 * Box speed follows the flow rate; the bottleneck stage is outlined in red.
 */
export function FlowDiagram({ machines, stages, result, bufferCapacity, bufferLevel, blocked, running }: Props) {
  const columns = [{ key: 'moulding', name: 'Moulding', capacity: result.inputRate, sub: `${machines} machines` },
    ...stages.map((s) => ({ key: s.key, name: s.name, capacity: effectiveCapacity(s), sub: `${s.designCapacity} × ${Math.round(s.availability * 100)}%` }))]
  const xs = columns.map((_, i) => 20 + i * ((W - 40 - BOX_W) / (columns.length - 1)))
  const upstreamSeconds = Math.max(0.8, 160 / Math.max(result.inputRate, 1))
  const downstreamSeconds = Math.max(0.8, 160 / Math.max(result.throughput, 1))
  const fill = Math.min(1, bufferLevel / bufferCapacity)

  return (
    <div className="overflow-x-auto">
    <svg viewBox={`0 58 ${W} ${H - 58}`} className="h-auto w-full min-w-[620px]" role="img"
      aria-label={`Flow line. Moulding offers ${num(result.inputRate)} boxes per hour, throughput ${num(result.throughput)} boxes per hour, bottleneck ${result.bottleneck}.`}>
      <defs>
        <pattern id="belt" width="16" height="10" patternUnits="userSpaceOnUse">
          <rect width="16" height="10" fill="#CBD5E1" />
          <rect width="2" height="10" fill="#94A3B8" />
        </pattern>
      </defs>
      <style>{`
        @keyframes bo-move { from { transform: translateX(0) } to { transform: translateX(var(--dist)) } }
        .bo-item { animation: bo-move linear infinite; animation-play-state: ${running ? 'running' : 'paused'} }
      `}</style>

      {/* belts between stages */}
      {columns.slice(0, -1).map((c, i) => {
        const x1 = xs[i] + BOX_W
        const x2 = xs[i + 1]
        const dist = x2 - x1 - 14
        const upstream = i === 0
        const seconds = upstream ? upstreamSeconds : downstreamSeconds
        const n = 4
        return (
          <g key={c.key}>
            <rect x={x1} y={LANE_Y - 5} width={x2 - x1} height={10} fill="url(#belt)" rx={2} />
            {!(upstream && blocked) &&
              Array.from({ length: n }, (_, k) => (
                <rect key={k} className="bo-item" x={x1 + 2} y={LANE_Y - 15} width={12} height={10} rx={1.5} fill="#FFCE32" stroke="#B45309" strokeWidth={0.6}
                  style={{ ['--dist' as string]: `${dist}px`, animationDuration: `${seconds}s`, animationDelay: `${(-seconds * k) / n}s` }} />
              ))}
          </g>
        )
      })}

      {/* stages */}
      {columns.map((c, i) => {
        const isBottleneck = c.key === result.bottleneck && c.key !== 'moulding'
        const isLimit = c.key === result.bottleneck
        const util = c.key === 'moulding' ? null : result.utilisation[c.key]
        return (
          <g key={c.key}>
            <rect x={xs[i]} y={80} width={BOX_W} height={150} rx={10} fill={isBottleneck ? '#FEF2F2' : '#FFFFFF'}
              stroke={isBottleneck ? '#DC2626' : isLimit ? '#16A34A' : '#CBD5E1'} strokeWidth={isLimit ? 2.5 : 1.2} />
            <text x={xs[i] + 12} y={104} className="fill-midnight" fontSize={14} fontWeight={600} fontFamily="Space Grotesk, sans-serif">{c.name}</text>
            <text x={xs[i] + 12} y={122} fill="#64748B" fontSize={11}>{c.sub}</text>
            <text x={xs[i] + 12} y={214} fill={isBottleneck ? '#DC2626' : '#141C26'} fontSize={22} fontWeight={700} fontFamily="Space Grotesk, sans-serif">
              {num(c.capacity)}
            </text>
            <text x={xs[i] + 12 + String(num(c.capacity)).length * 13 + 4} y={214} fill="#64748B" fontSize={11}>boxes/h</text>
            {util !== null && (
              <g>
                <rect x={xs[i] + 12} y={136} width={BOX_W - 24} height={6} rx={3} fill="#E2E8F0" />
                <rect x={xs[i] + 12} y={136} width={(BOX_W - 24) * Math.min(1, util)} height={6} rx={3} fill={util >= 0.999 ? '#DC2626' : util > 0.85 ? '#D97706' : '#16A34A'} />
                <text x={xs[i] + 12} y={156} fill="#64748B" fontSize={10}>utilisation {Math.round(util * 100)}%</text>
              </g>
            )}
            {c.key === 'moulding' && (
              <g>
                {Array.from({ length: Math.min(machines, 60) }, (_, k) => (
                  <rect key={k} x={xs[i] + 12 + (k % 15) * 8.4} y={134 + Math.floor(k / 15) * 9} width={6} height={6} rx={1}
                    fill={blocked ? '#FCA5A5' : '#475569'} />
                ))}
              </g>
            )}
            {isBottleneck && (
              <g>
                <rect x={xs[i] + BOX_W / 2 - 46} y={66} width={92} height={22} rx={11} fill="#DC2626" />
                <text x={xs[i] + BOX_W / 2} y={81} textAnchor="middle" fill="#fff" fontSize={11} fontWeight={700}>BOTTLENECK</text>
              </g>
            )}
          </g>
        )
      })}

      {/* buffer in front of transport */}
      <g>
        <text x={xs[0]} y={262} fill="#475569" fontSize={11}>Buffer before transport</text>
        <rect x={xs[0]} y={270} width={BOX_W + 40} height={12} rx={6} fill="#E2E8F0" />
        <rect x={xs[0]} y={270} width={(BOX_W + 40) * fill} height={12} rx={6} fill={fill >= 1 ? '#DC2626' : fill > 0 ? '#D97706' : '#16A34A'} />
        <text x={xs[0] + BOX_W + 50} y={280} fill="#141C26" fontSize={11} fontFamily="JetBrains Mono, monospace">
          {Math.round(bufferLevel)} / {bufferCapacity} boxes
        </text>
        {blocked && (
          <text x={xs[0] + BOX_W + 160} y={280} fill="#DC2626" fontSize={11} fontWeight={700}>Buffer full · moulding machines blocked</text>
        )}
      </g>
    </svg>
    </div>
  )
}
