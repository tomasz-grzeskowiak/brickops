import { useState } from 'react'
import { Link } from 'react-router'
import { Bar, BarChart, CartesianGrid, Cell, ComposedChart, LabelList, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { ArrowRight, ChevronLeft, ChevronRight } from 'lucide-react'
import { FlowDiagram } from '../components/FlowDiagram'
import { Callout, Card, Eyebrow, HealthBadge, RatingBadge, Stat, Table } from '../components/ui'
import { AS_OF, caseStudy, data, flagship } from '../data'
import { asset } from '../lib/asset'
import { materialFlow, mouldingElementsPerHour } from '../lib/calc'
import { date, eur, eurFull, int, monthLabel, num, pct } from '../lib/format'

const P = caseStudy.params
const R = caseStudy.results
const STEPS = ['Context', 'Evidence', 'Root cause', 'Options', 'Business case', 'Delivery', 'Risks', 'Decision', 'Next']

function Step({ n, title, children }: { n: number; title: string; children: React.ReactNode }) {
  return (
    <section id={`step-${n}`} className="scroll-mt-20 border-t border-line py-12 first:border-t-0">
      <div className="grid gap-6 lg:grid-cols-[180px_1fr]">
        <div>
          <div className="font-mono text-xs text-muted">STEP {String(n).padStart(2, '0')}</div>
          <h2 className="mt-1 text-2xl font-bold">{title}</h2>
        </div>
        <div className="min-w-0 space-y-5">{children}</div>
      </div>
    </section>
  )
}

export default function CaseStudy() {
  const stages = P.stages.map((s) => ({ key: s.key, name: s.name === 'Buffer storage & packaging' ? 'Buffer & packaging' : s.name, designCapacity: s.designCapacity, availability: s.availability }))
  const input = mouldingElementsPerHour(P.moulding.machinesAfterExpansion, P.moulding.cavities, P.moulding.cycleTimeS, P.moulding.availability, P.moulding.scrapRate) / P.boxSize
  const asIs = materialFlow(input, stages, P.bufferCapacityBoxes)
  const evidence = caseStudy.hall2Monthly.map((m) => ({ ...m, label: monthLabel(m.month), offeredK: m.offered / 1000, transportedK: m.transported / 1000 }))
  const ms = data.milestones.filter((m) => m.projectId === flagship.id)
  const risks = data.risks.filter((r) => r.projectId === flagship.id && r.status !== 'Closed').sort((a, b) => b.score - a.score)
  const cr = data.changeRequests.find((c) => c.id === 'CR-001')!
  const iss = data.issues.find((i) => i.id === 'ISS-001')!
  const actions = data.actions.filter((a) => a.projectId === flagship.id && a.id >= 'ACT-053')
  const decisions = data.decisions.filter((d) => d.projectId === flagship.id)
  const scenarios = Object.entries(R.businessCase).map(([name, v]) => ({ name, ...v }))
  const alt = P.alternatives

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <Eyebrow>Case study · {flagship.id} · status as of {date(AS_OF, 'long')}</Eyebrow>
      <h1 className="max-w-4xl text-3xl font-bold sm:text-4xl">When the moulding hall grows faster than the conveyor can carry</h1>
      <p className="mt-3 max-w-3xl text-lg text-steel">
        {flagship.description} The case follows the project from the first signs in the equipment data to this week's steering committee decision.
      </p>
      <div className="mt-6 flex flex-wrap items-center gap-3 text-sm">
        <HealthBadge health={flagship.health} />
        <span className="text-steel">PM {flagship.projectManager} · Sponsor {flagship.sponsor} · Phase {flagship.phase} · {pct(flagship.progress, 0)} complete</span>
      </div>
      <nav aria-label="Case study steps" className="sticky top-14 z-30 -mx-4 mt-8 overflow-x-auto border-y border-line bg-canvas/95 px-4 py-2 backdrop-blur sm:mx-0 sm:rounded-lg sm:border">
        <ol className="flex gap-1 text-sm">
          {STEPS.map((s, i) => (
            <li key={s}><a href={`#step-${i + 1}`} className="block whitespace-nowrap rounded px-2 py-1 text-steel hover:bg-white hover:text-midnight">{i + 1}. {s}</a></li>
          ))}
        </ol>
      </nav>

      <Step n={1} title="Context: moulding 101">
        <p className="text-steel">
          An injection moulding machine melts plastic granulate and presses it into a steel mould. One cycle of {P.moulding.cycleTimeS} seconds produces {P.moulding.cavities} elements, one per cavity.
          Finished elements drop into boxes of about {P.boxSize}. A conveyor takes the boxes from the hall to sorting, and from there they go to buffer storage and packaging.
          If transport cannot take a full box away, the machine has nowhere to put the next one and stops. In this case study, that is the "blocked" state.
        </p>
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <Stat label="Machines in Hall 2" value={`${P.moulding.machinesAsIs} → ${P.moulding.machinesAfterExpansion}`} note="expansion project PRJ-002" />
          <Stat label="Good elements / hour" value={int(R.toBe.elementsPerHour)} note={`${pct(P.moulding.availability, 0)} availability, ${pct(P.moulding.scrapRate)} scrap`} />
          <Stat label="Boxes offered / hour" value={num(R.asIs.inputRate)} note={`was ${num(R.beforeExpansion.inputRate)} before expansion`} />
          <Stat label="Conveyor effective" value={num(asIs.throughput)} note="110 boxes/h design × 95%" accent />
        </div>
      </Step>

      <Step n={2} title="Evidence in the operating data">
        <p className="text-steel">
          The new machines came online in June and August. From August, moulding offers more boxes than the conveyor moves. The conveyor runs at its practical ceiling of
          {' '}{pct(caseStudy.hall2Monthly.at(-1)!.conveyorUtilisation, 0)} of design output, and blocked machine hours appear for the first time.
        </p>
        <Card>
          <div className="h-80">
            <ResponsiveContainer>
              <ComposedChart data={evidence} margin={{ left: 0, right: 10 }}>
                <CartesianGrid vertical={false} stroke="#E2E8F0" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis yAxisId="k" tick={{ fontSize: 11 }} tickFormatter={(v) => `${v}k`} />
                <YAxis yAxisId="h" orientation="right" tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v, n) => (n === 'Blocked machine hours' ? [int(Number(v)), n] : [`${num(Number(v))}k boxes`, n])} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar yAxisId="k" dataKey="offeredK" name="Boxes offered by moulding" fill="#94A3B8" radius={[3, 3, 0, 0]} />
                <Bar yAxisId="k" dataKey="transportedK" name="Boxes transported by CEM-CNV-02" fill="#FFCE32" radius={[3, 3, 0, 0]} />
                <Line yAxisId="h" dataKey="blockedHours" name="Blocked machine hours" stroke="#DC2626" strokeWidth={2.5} dot={{ r: 3 }} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-2 text-xs text-muted">Monthly equipment data, Dec 2025 – Nov 2026, Moulding Hall 2 at the fictional Central Europe site. Synthetic data generated with seed {data.meta.seed}.</p>
        </Card>
      </Step>

      <Step n={3} title="Root cause: the slowest stage sets the pace">
        <p className="text-steel">
          The hall is a serial line, so its throughput equals the smallest effective capacity: design capacity × availability. After the expansion that stage is the conveyor.
          It moves {num(asIs.throughput)} of the {num(asIs.inputRate)} boxes/h offered. The {P.bufferCapacityBoxes}-box buffer in front of it is full after {num(asIs.bufferFillHours!)} hours.
          After that, {pct(asIs.shortfall / asIs.inputRate)} of moulding time is lost.
        </p>
        <Card className="p-3 sm:p-5">
          <FlowDiagram machines={P.moulding.machinesAfterExpansion} stages={stages} result={asIs} bufferCapacity={P.bufferCapacityBoxes} bufferLevel={P.bufferCapacityBoxes} blocked running />
        </Card>
        <Link to="/flow-lab" className="inline-flex items-center gap-1 text-sm font-medium text-eng">Change the inputs yourself in the Material Flow Lab <ArrowRight size={14} /></Link>
      </Step>

      <Step n={4} title="Options assessed at the planning gate">
        <Table head={['Option', 'Investment', 'Annual cost', 'Throughput', 'Main drawback']}>
          <tr><td className="px-3 py-2 font-medium">Do nothing</td><td className="px-3 py-2">€0</td><td className="px-3 py-2">€0</td><td className="px-3 py-2">{num(R.asIs.throughput)} boxes/h</td><td className="px-3 py-2 text-steel">Moulding blocked about 1/8 of run time</td></tr>
          <tr><td className="px-3 py-2 font-medium">{alt[1].name}</td><td className="px-3 py-2">{eur(alt[1].capex)}</td><td className="px-3 py-2">{eur(alt[1].annualCost)}</td><td className="px-3 py-2">{num(R.toBe.throughput)} boxes/h*</td><td className="px-3 py-2 text-steel">Forklift traffic in the hall, depends on staffing</td></tr>
          <tr className="bg-brick-soft"><td className="px-3 py-2 font-semibold">{alt[2].name} (chosen)</td><td className="px-3 py-2">{eur(alt[2].capex)}</td><td className="px-3 py-2">{eur(alt[2].annualCost)}</td><td className="px-3 py-2">{num(R.toBe.throughput)} boxes/h</td><td className="px-3 py-2 text-steel">Capex; installation during production</td></tr>
        </Table>
        <p className="text-xs text-muted">* only while enough operators and forklifts are available.</p>
        {decisions[0] && <Callout tone="note"><strong>{decisions[0].id}, {date(decisions[0].date, 'long')}:</strong> {decisions[0].decision} {decisions[0].rationale}</Callout>}
      </Step>

      <Step n={5} title="Business case: three scenarios">
        <p className="text-steel">
          The recovered {num(R.toBe.throughput - R.asIs.throughput)} boxes/h are valued at the contribution margin per box, minus the conveyor's extra operating cost.
          All three scenarios pay back within the 10-year life. Even the conservative case has a positive NPV.
        </p>
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <div className="h-64">
              <ResponsiveContainer>
                <BarChart data={scenarios} margin={{ top: 20, left: 10, right: 10 }}>
                  <CartesianGrid vertical={false} stroke="#E2E8F0" />
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 11 }} tickFormatter={(v) => eur(Number(v), 1)} width={60} />
                  <Tooltip formatter={(v) => [eurFull(Number(v)), 'NPV']} />
                  <Bar dataKey="npv" radius={[4, 4, 0, 0]}>
                    {scenarios.map((s) => <Cell key={s.name} fill={s.name === 'Expected' ? '#FFCE32' : s.name === 'Optimistic' ? '#16A34A' : '#94A3B8'} />)}
                    <LabelList dataKey="npv" position="top" formatter={(v) => eur(Number(v), 1)} style={{ fontSize: 12, fontWeight: 600 }} />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            <p className="text-xs text-muted">Net present value over 10 years at {pct(P.businessCase.discountRate, 0)}.</p>
          </Card>
          <Table head={['', 'Conservative', 'Expected', 'Optimistic']}>
            {[
              ['Operating hours / year', (s: (typeof scenarios)[number]) => int(s.inputs.operatingHours)],
              ['Contribution per box', (s: (typeof scenarios)[number]) => `€${s.inputs.contributionPerBox.toFixed(2)}`],
              ['Additional opex', (s: (typeof scenarios)[number]) => eur(s.inputs.extraOpex)],
              ['Net annual benefit', (s: (typeof scenarios)[number]) => eur(s.netAnnualBenefit)],
              ['Simple payback', (s: (typeof scenarios)[number]) => `${num(s.paybackYears!)} years`],
              ['NPV', (s: (typeof scenarios)[number]) => eur(s.npv)],
            ].map(([label, f]) => (
              <tr key={label as string}>
                <th scope="row" className="px-3 py-2 text-left font-medium">{label as string}</th>
                {scenarios.map((s) => <td key={s.name} className={`px-3 py-2 text-right tabular-nums ${s.name === 'Expected' ? 'bg-brick-soft font-semibold' : ''}`}>{(f as (s: (typeof scenarios)[number]) => string)(s)}</td>)}
              </tr>
            ))}
          </Table>
        </div>
      </Step>

      <Step n={6} title="Delivery: five of eight milestones done">
        <ol className="relative grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {ms.map((m) => (
            <li key={m.id} className={`rounded-lg border p-3 text-sm ${m.status === 'Completed' ? 'border-green-200 bg-green-50' : 'border-line bg-white'}`}>
              <div className="font-medium">{m.name}</div>
              <div className="mt-1 text-xs text-steel">
                {m.status === 'Completed' ? `done ${date(m.actualDate, 'long')}${(m.daysLate ?? 0) > 0 ? ` (+${m.daysLate} d)` : ''}` : `planned ${date(m.plannedDate, 'long')}`}
              </div>
            </li>
          ))}
        </ol>
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <Stat label="Approved budget" value={eur(flagship.budget)} />
          <Stat label="Actual cost" value={eur(flagship.actualCost)} note={`${pct(flagship.actualCost / flagship.budget, 0)} spent`} />
          <Stat label="Forecast at completion" value={eur(flagship.forecastAtCompletion)} note="includes approved CR-002 (+€48k)" />
          <Stat label="Variance" value={<span className="text-warn">{eur(flagship.budget - flagship.forecastAtCompletion)}</span>} note={`${pct((flagship.forecastAtCompletion - flagship.budget) / flagship.budget)} over budget`} />
        </div>
      </Step>

      <Step n={7} title="A critical risk becomes an issue">
        <Table head={['ID', 'Risk', 'L × I', 'Rating', 'Owner', 'Mitigation']}>
          {risks.map((r) => (
            <tr key={r.id}>
              <td className="px-3 py-2 font-mono text-xs">{r.id}</td>
              <td className="px-3 py-2">{r.title}</td>
              <td className="px-3 py-2 tabular-nums whitespace-nowrap">{r.likelihood} × {r.impact} = {r.score}</td>
              <td className="px-3 py-2"><RatingBadge rating={r.rating} /></td>
              <td className="px-3 py-2 whitespace-nowrap">{r.owner}</td>
              <td className="px-3 py-2 text-steel">{r.mitigation}</td>
            </tr>
          ))}
        </Table>
        <Callout tone="warn">
          <strong>{iss.id}, raised {date(iss.raisedDate, 'long')}:</strong> {iss.title}. Root cause: {iss.rootCause.toLowerCase()}.
          Installation cannot finish on 20 Dec, so the project manager raised {cr.id}.
        </Callout>
      </Step>

      <Step n={8} title={`Decision required: ${cr.id}`}>
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <div className="font-display text-lg font-bold">{cr.title}</div>
            <dl className="mt-3 grid grid-cols-[140px_1fr] gap-y-2 text-sm">
              <dt className="text-muted">Type</dt><dd>{cr.type}</dd>
              <dt className="text-muted">Cost impact</dt><dd>+{eurFull(cr.costImpact)} (from contingency)</dd>
              <dt className="text-muted">Schedule impact</dt><dd>+{cr.scheduleImpactDays} days</dd>
              <dt className="text-muted">Submitted</dt><dd>{date(cr.submittedDate, 'long')} by {cr.requestedBy}</dd>
              <dt className="text-muted">Status</dt><dd>{cr.status}</dd>
            </dl>
          </Card>
          <div className="space-y-3">
            <Callout tone="info"><strong>If approved:</strong> installation in two January weekend windows, buffer kept full during cut-over, throughput target unchanged.</Callout>
            <Callout tone="warn"><strong>If rejected:</strong> installation overlaps the December peak. RSK-002 (score 12) and RSK-004 rise, and output may be lost during cut-over.</Callout>
          </div>
        </div>
        <Table head={['Next step', 'Owner', 'Due']}>
          {actions.map((a) => (
            <tr key={a.id}>
              <td className="px-3 py-2">{a.title}</td>
              <td className="px-3 py-2 whitespace-nowrap">{a.owner}</td>
              <td className={`px-3 py-2 whitespace-nowrap ${a.dueDate < AS_OF ? 'font-semibold text-bad' : ''}`}>{a.dueDate < AS_OF ? 'overdue · ' : ''}{date(a.dueDate, 'long')}</td>
            </tr>
          ))}
        </Table>
        <DeckGallery />
      </Step>

      <Step n={9} title="What would come next">
        <ul className="list-disc space-y-2 pl-5 text-steel">
          <li><strong className="text-ink">Level 2 model:</strong> a time-based simulation with breakdowns and shift patterns, to size the buffer and the accumulation zone instead of using averages.</li>
          <li><strong className="text-ink">Real data feed:</strong> replace the synthetic CSV files with SharePoint lists and a cost export. The Power Query steps and DAX measures stay the same.</li>
          <li><strong className="text-ink">Lessons log:</strong> the mitigation for RSK-001 (penalty clause, second source) was planned but not in place when the order was placed. Add "mitigations for critical supplier risks agreed before the purchase order" to the Design Gate criteria.</li>
        </ul>
        <Callout tone="note">
          All figures are hypothetical planning assumptions for a fictional company. The capacity model is deliberately simple and is labelled as such everywhere it is used.
        </Callout>
      </Step>
    </div>
  )
}

function DeckGallery() {
  const [i, setI] = useState(0)
  const n = 10
  return (
    <Card>
      <div className="mb-3 flex items-center justify-between">
        <div className="font-display font-semibold">Steering committee deck · slide {i + 1} / {n}</div>
        <div className="flex gap-1">
          <button aria-label="Previous slide" onClick={() => setI((i + n - 1) % n)} className="rounded border border-line p-1 hover:bg-canvas"><ChevronLeft size={18} /></button>
          <button aria-label="Next slide" onClick={() => setI((i + 1) % n)} className="rounded border border-line p-1 hover:bg-canvas"><ChevronRight size={18} /></button>
        </div>
      </div>
      <img src={asset(`images/deck/slide-${String(i + 1).padStart(2, '0')}.webp`)} alt={`Steering committee deck, slide ${i + 1}`} className="w-full rounded-lg border border-line" />
      <a className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-eng" href={asset('downloads/BrickOps-PRJ-001-Steering-Committee-W50.pdf')}>
        Download the deck (PDF) <ArrowRight size={14} />
      </a>
    </Card>
  )
}
