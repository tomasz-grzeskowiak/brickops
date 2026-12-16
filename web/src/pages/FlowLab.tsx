import { useEffect, useMemo, useRef, useState } from 'react'
import { Bar, BarChart, CartesianGrid, Cell, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Pause, Play, RotateCcw } from 'lucide-react'
import { FlowDiagram } from '../components/FlowDiagram'
import { Callout, Card, Eyebrow, Stat } from '../components/ui'
import { caseStudy } from '../data'
import { businessCase, effectiveCapacity, materialFlow, mouldingElementsPerHour, type FlowResult, type Stage } from '../lib/calc'
import { eur, int, num, pct } from '../lib/format'

const P = caseStudy.params
const BC = P.businessCase

interface Inputs {
  machines: number
  cycleTimeS: number
  mouldAvailability: number
  scrapRate: number
  conveyorCapacity: number
  conveyorAvailability: number
  sortingCapacity: number
  packagingCapacity: number
  buffer: number
}

const AS_IS: Inputs = {
  machines: P.moulding.machinesAfterExpansion, cycleTimeS: P.moulding.cycleTimeS, mouldAvailability: P.moulding.availability,
  scrapRate: P.moulding.scrapRate, conveyorCapacity: P.stages[0].designCapacity, conveyorAvailability: P.stages[0].availability,
  sortingCapacity: P.stages[1].designCapacity, packagingCapacity: P.stages[2].designCapacity, buffer: P.bufferCapacityBoxes,
}
const PRESETS: { label: string; note: string; inputs: Inputs }[] = [
  { label: 'Before expansion', note: `${P.moulding.machinesAsIs} machines, old conveyor`, inputs: { ...AS_IS, machines: P.moulding.machinesAsIs } },
  { label: 'As-Is after expansion', note: `${P.moulding.machinesAfterExpansion} machines, old conveyor`, inputs: AS_IS },
  { label: 'To-Be (PRJ-001)', note: 'new 160 boxes/h conveyor loop',
    inputs: { ...AS_IS, conveyorCapacity: P.stages[0].toBeDesignCapacity!, conveyorAvailability: P.stages[0].toBeAvailability! } },
  { label: 'Next expansion', note: '56 machines, To-Be conveyor',
    inputs: { ...AS_IS, machines: 56, conveyorCapacity: P.stages[0].toBeDesignCapacity!, conveyorAvailability: P.stages[0].toBeAvailability! } },
]

function stagesOf(i: Inputs): Stage[] {
  return [
    { key: 'conveyor', name: 'Conveyor transport', designCapacity: i.conveyorCapacity, availability: i.conveyorAvailability },
    { key: 'sorting', name: 'Sorting', designCapacity: i.sortingCapacity, availability: P.stages[1].availability },
    { key: 'packaging', name: 'Buffer & packaging', designCapacity: i.packagingCapacity, availability: P.stages[2].availability },
  ]
}

function run(i: Inputs) {
  const input = mouldingElementsPerHour(i.machines, P.moulding.cavities, i.cycleTimeS, i.mouldAvailability, i.scrapRate) / P.boxSize
  return materialFlow(input, stagesOf(i), i.buffer)
}

function Slider({ label, value, min, max, step, unit, onChange, format = (v: number) => String(v) }: {
  label: string; value: number; min: number; max: number; step: number; unit?: string; onChange: (v: number) => void; format?: (v: number) => string
}) {
  const id = `s-${label.replace(/\W+/g, '-').toLowerCase()}`
  return (
    <div>
      <div className="flex items-baseline justify-between text-sm">
        <label htmlFor={id} className="text-steel">{label}</label>
        <span className="font-mono text-midnight">{format(value)}{unit ? ` ${unit}` : ''}</span>
      </div>
      <input id={id} type="range" min={min} max={max} step={step} value={value} onChange={(e) => onChange(Number(e.target.value))}
        className="mt-1 w-full accent-[#141C26]" />
    </div>
  )
}

/** Animated flow line with a simulated shift clock. Kept separate so the clock only re-renders this card. */
function ShiftSimulation({ machines, stages, result, buffer }: { machines: number; stages: Stage[]; result: FlowResult; buffer: number }) {
  const [hour, setHour] = useState(0)
  const [running, setRunning] = useState(true)
  const raf = useRef<number | null>(null)
  useEffect(() => {
    if (!running) return
    let last = performance.now()
    const tick = (now: number) => {
      const dt = (now - last) / 1000
      last = now
      setHour((h) => (h >= 12 ? 0 : Math.min(12, h + dt * 0.8)))
      raf.current = requestAnimationFrame(tick)
    }
    raf.current = requestAnimationFrame(tick)
    return () => {
      if (raf.current) cancelAnimationFrame(raf.current)
    }
  }, [running])
  const bufferLevel = Math.min(buffer, result.shortfall * hour)
  const blocked = result.shortfall > 0 && bufferLevel >= buffer
  return (
    <Card className="p-3 sm:p-5">
      <FlowDiagram machines={machines} stages={stages} result={result} bufferCapacity={buffer} bufferLevel={bufferLevel} blocked={blocked} running={running} />
      <div className="mt-3 flex flex-wrap items-center gap-3 text-sm">
        <button onClick={() => setRunning((r) => !r)} className="inline-flex items-center gap-1 rounded-md border border-line px-2.5 py-1 hover:bg-canvas">
          {running ? <Pause size={14} /> : <Play size={14} />} {running ? 'Pause' : 'Play'}
        </button>
        <button onClick={() => setHour(0)} className="inline-flex items-center gap-1 rounded-md border border-line px-2.5 py-1 hover:bg-canvas">
          <RotateCcw size={14} /> Restart shift
        </button>
        <label htmlFor="hour" className="text-steel">Hour of shift</label>
        <input id="hour" type="range" min={0} max={12} step={0.1} value={hour}
          onChange={(e) => { setRunning(false); setHour(Number(e.target.value)) }} className="w-40 accent-[#141C26]" />
        <span className="font-mono">{hour.toFixed(1)} h</span>
      </div>
    </Card>
  )
}

export default function FlowLab() {
  const [inputs, setInputs] = useState<Inputs>(AS_IS)
  const [bc, setBc] = useState({ newConveyor: P.stages[0].toBeDesignCapacity!, investment: BC.investment, hours: BC.operatingHours, contribution: BC.contributionPerBox, opex: BC.extraOpex })
  const set = <K extends keyof Inputs>(k: K) => (v: number) => setInputs((s) => ({ ...s, [k]: v }))

  const result = useMemo(() => run(inputs), [inputs])
  const stages = stagesOf(inputs)

  const capacityData = [
    { name: 'Moulding output', value: result.inputRate, key: 'moulding' },
    ...stages.map((s) => ({ name: s.name, value: effectiveCapacity(s), key: s.key })),
  ]
  const sensitivity = useMemo(() => Array.from({ length: 21 }, (_, k) => {
    const machines = 20 + k * 2
    return { machines, throughput: run({ ...inputs, machines }).throughput, offered: run({ ...inputs, machines }).inputRate }
  }), [inputs])

  // Investment view: the same hall on the old conveyor against a new conveyor, independent of the conveyor sliders above
  const oldLine = run({ ...inputs, conveyorCapacity: AS_IS.conveyorCapacity, conveyorAvailability: AS_IS.conveyorAvailability })
  const newLine = run({ ...inputs, conveyorCapacity: bc.newConveyor, conveyorAvailability: P.stages[0].toBeAvailability! })
  const extra = Math.max(0, newLine.throughput - oldLine.throughput)
  const business = businessCase({ investment: bc.investment, extraBoxesPerHour: extra, operatingHours: bc.hours, contributionPerBox: bc.contribution,
    otherSavings: 0, extraOpex: bc.opex, lifetimeYears: BC.lifetimeYears, discountRate: BC.discountRate })
  const cumulative = business.cashFlows.map((_, year) => ({ year, value: business.cashFlows.slice(0, year + 1).reduce((a, b) => a + b, 0) }))

  const bottleneckName = result.bottleneck === 'moulding' ? 'Moulding (transport keeps up)' : stages.find((s) => s.key === result.bottleneck)!.name

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <Eyebrow>Interactive model · Level 1 analytical capacity model</Eyebrow>
      <h1 className="text-3xl font-bold sm:text-4xl">Material Flow Lab</h1>
      <p className="mt-2 max-w-3xl text-steel">
        Change the moulding hall and the transport line and see where the bottleneck moves. The model is a simplified steady-state calculation, the same one used in the Excel
        workbook and the steering committee deck. It has no variability, breakdowns or shift patterns.
      </p>

      <div className="mt-6 flex flex-wrap gap-2">
        {PRESETS.map((p) => (
          <button key={p.label} onClick={() => setInputs(p.inputs)} title={p.note}
            className={`rounded-full border px-3 py-1.5 text-sm transition ${JSON.stringify(inputs) === JSON.stringify(p.inputs) ? 'border-midnight bg-midnight text-white' : 'border-line bg-white hover:border-steel'}`}>
            {p.label}
          </button>
        ))}
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-[320px_1fr]">
        <Card className="space-y-4">
          <div className="font-display font-semibold">Moulding (Hall 2)</div>
          <Slider label="Machines" value={inputs.machines} min={10} max={70} step={1} onChange={set('machines')} />
          <Slider label="Cycle time" value={inputs.cycleTimeS} min={8} max={18} step={0.5} unit="s" onChange={set('cycleTimeS')} format={(v) => v.toFixed(1)} />
          <Slider label="Availability" value={inputs.mouldAvailability} min={0.7} max={0.99} step={0.01} onChange={set('mouldAvailability')} format={(v) => pct(v, 0)} />
          <Slider label="Scrap rate" value={inputs.scrapRate} min={0} max={0.06} step={0.005} onChange={set('scrapRate')} format={(v) => pct(v, 1)} />
          <div className="border-t border-line pt-4 font-display font-semibold">Transport and downstream</div>
          <Slider label="Conveyor design capacity" value={inputs.conveyorCapacity} min={60} max={220} step={5} unit="boxes/h" onChange={set('conveyorCapacity')} />
          <Slider label="Conveyor availability" value={inputs.conveyorAvailability} min={0.8} max={0.99} step={0.01} onChange={set('conveyorAvailability')} format={(v) => pct(v, 0)} />
          <Slider label="Sorting design capacity" value={inputs.sortingCapacity} min={80} max={220} step={5} unit="boxes/h" onChange={set('sortingCapacity')} />
          <Slider label="Packaging design capacity" value={inputs.packagingCapacity} min={80} max={220} step={5} unit="boxes/h" onChange={set('packagingCapacity')} />
          <Slider label="Buffer before transport" value={inputs.buffer} min={20} max={400} step={10} unit="boxes" onChange={set('buffer')} />
          <p className="text-xs text-muted">{P.moulding.cavities} cavities per mould · {P.boxSize} elements per box · fictional parameters</p>
        </Card>

        <div className="space-y-6">
          <ShiftSimulation machines={inputs.machines} stages={stages} result={result} buffer={inputs.buffer} />

          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <Stat label="Moulding offers" value={`${num(result.inputRate)}`} note="boxes per hour" />
            <Stat label="Throughput" value={`${num(result.throughput)}`} note={`boxes per hour · ${pct(result.throughput / result.inputRate, 0)} of offered`} accent />
            <Stat label="Bottleneck" value={<span className={result.bottleneck === 'moulding' ? 'text-ok' : 'text-bad'}>{result.bottleneck === 'moulding' ? 'Moulding' : bottleneckName}</span>}
              note={result.bottleneck === 'moulding' ? 'transport has headroom' : `${num(result.shortfall)} boxes/h cannot be moved`} />
            <Stat label="Buffer full after" value={result.bufferFillHours === null ? '—' : `${num(result.bufferFillHours)} h`}
              note={result.bufferFillHours === null ? 'no shortfall' : `then ${pct(result.shortfall / result.inputRate)} of moulding time blocked`} />
          </div>

          <div className="grid gap-6 xl:grid-cols-2">
            <Card>
              <div className="mb-2 font-display font-semibold">Effective capacity per stage</div>
              <div className="h-60">
                <ResponsiveContainer>
                  <BarChart data={capacityData} layout="vertical" margin={{ left: 20, right: 20 }}>
                    <CartesianGrid horizontal={false} stroke="#E2E8F0" />
                    <XAxis type="number" tick={{ fontSize: 11 }} />
                    <YAxis type="category" dataKey="name" width={120} tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(v) => [`${num(Number(v))} boxes/h`, 'Capacity']} />
                    <ReferenceLine x={result.throughput} stroke="#141C26" strokeDasharray="4 3" label={{ value: 'throughput', position: 'top', fontSize: 10 }} />
                    <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                      {capacityData.map((d) => (
                        <Cell key={d.key} fill={d.key === result.bottleneck ? (d.key === 'moulding' ? '#16A34A' : '#DC2626') : d.key === 'moulding' ? '#475569' : '#94A3B8'} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>
            <Card>
              <div className="mb-2 font-display font-semibold">What if the hall grows? Throughput by number of machines</div>
              <div className="h-60">
                <ResponsiveContainer>
                  <LineChart data={sensitivity} margin={{ left: 0, right: 16 }}>
                    <CartesianGrid stroke="#E2E8F0" />
                    <XAxis dataKey="machines" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(v, n) => [`${num(Number(v))} boxes/h`, n === 'offered' ? 'Moulding offers' : 'Throughput']} labelFormatter={(l) => `${l} machines`} />
                    <ReferenceLine x={inputs.machines} stroke="#FFCE32" strokeWidth={3} />
                    <Line dataKey="offered" stroke="#94A3B8" strokeDasharray="5 4" dot={false} />
                    <Line dataKey="throughput" stroke="#141C26" strokeWidth={2.5} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
              <p className="text-xs text-muted">Dashed: what moulding offers. Solid: what leaves the line. Where they separate, transport or a downstream stage limits the hall.</p>
            </Card>
          </div>
        </div>
      </div>

      <section className="mt-12">
        <Eyebrow>Investment view</Eyebrow>
        <h2 className="text-2xl font-bold">Is the transport upgrade worth it?</h2>
        <p className="mt-2 max-w-3xl text-steel">
          The hall settings above, first with the old conveyor (110 boxes/h × 95%) and then with a new conveyor (× 97%). The defaults reproduce the expected scenario of the business case. All values are hypothetical planning assumptions.
        </p>
        <div className="mt-6 grid gap-6 lg:grid-cols-[320px_1fr]">
          <Card className="space-y-4">
            <Slider label="New conveyor design capacity" value={bc.newConveyor} min={110} max={220} step={5} unit="boxes/h" onChange={(v) => setBc((s) => ({ ...s, newConveyor: v }))} />
            <Slider label="Investment" value={bc.investment} min={500_000} max={4_000_000} step={50_000} onChange={(v) => setBc((s) => ({ ...s, investment: v }))} format={(v) => eur(v)} />
            <Slider label="Operating hours per year" value={bc.hours} min={3000} max={8000} step={100} onChange={(v) => setBc((s) => ({ ...s, hours: v }))} format={int} />
            <Slider label="Contribution per box" value={bc.contribution} min={2} max={15} step={0.5} onChange={(v) => setBc((s) => ({ ...s, contribution: v }))} format={(v) => `€${v.toFixed(2)}`} />
            <Slider label="Additional opex per year" value={bc.opex} min={0} max={200_000} step={5000} onChange={(v) => setBc((s) => ({ ...s, opex: v }))} format={(v) => eur(v)} />
            <p className="text-xs text-muted">{BC.lifetimeYears} years, {pct(BC.discountRate, 0)} discount rate.</p>
          </Card>
          <div className="space-y-6">
            {extra === 0 && (
              <Callout tone="note">
                {oldLine.bottleneck === 'conveyor'
                  ? 'The new conveyor is no faster than the old one, so nothing is recovered.'
                  : `With these hall settings the old conveyor is not the bottleneck (${oldLine.bottleneck === 'moulding' ? 'moulding' : oldLine.bottleneck} is), so a new conveyor recovers nothing.`}
              </Callout>
            )}
            <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
              <Stat label="Recovered throughput" value={`${num(extra)}`} note="boxes per hour" />
              <Stat label="Net annual benefit" value={eur(business.netAnnualBenefit)} note={`${int(business.extraBoxesPerYear)} extra boxes / year`} />
              <Stat label="Simple payback" value={business.paybackYears === null ? 'never' : `${num(business.paybackYears)} y`} note="investment ÷ net benefit" accent />
              <Stat label="NPV" value={<span className={business.npv < 0 ? 'text-bad' : ''}>{eur(business.npv)}</span>} note={`${BC.lifetimeYears} years at ${pct(BC.discountRate, 0)}`} />
            </div>
            <Card>
              <div className="mb-2 font-display font-semibold">Cumulative cash flow (undiscounted)</div>
              <div className="h-56">
                <ResponsiveContainer>
                  <BarChart data={cumulative} margin={{ left: 10, right: 10 }}>
                    <CartesianGrid vertical={false} stroke="#E2E8F0" />
                    <XAxis dataKey="year" tick={{ fontSize: 11 }} tickFormatter={(y) => `Y${y}`} />
                    <YAxis tick={{ fontSize: 11 }} tickFormatter={(v) => eur(Number(v), 1)} width={64} />
                    <Tooltip formatter={(v) => [eur(Number(v)), 'Cumulative']} labelFormatter={(y) => `Year ${y}`} />
                    <ReferenceLine y={0} stroke="#141C26" />
                    <Bar dataKey="value" radius={[3, 3, 0, 0]}>
                      {cumulative.map((d) => <Cell key={d.year} fill={d.value < 0 ? '#94A3B8' : '#FFCE32'} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>
          </div>
        </div>
      </section>
    </div>
  )
}
