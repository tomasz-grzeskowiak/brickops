import { useMemo, useState } from 'react'
import { CircleCheck, Circle } from 'lucide-react'
import { RATING_FILL } from '../components/styles'
import { Badge, Callout, Card, Eyebrow, RatingBadge, SectionHeading, Table } from '../components/ui'
import { AS_OF, caseStudy, data, flagship } from '../data'
import { riskRating, riskScore } from '../lib/calc'
import { date, eurFull } from '../lib/format'

const CR_TONE: Record<string, string> = {
  Approved: 'bg-green-50 text-green-800 ring-green-600/20',
  Implemented: 'bg-green-50 text-green-800 ring-green-600/20',
  Rejected: 'bg-red-50 text-red-800 ring-red-600/30',
  'Under Review': 'bg-amber-50 text-amber-800 ring-amber-600/30',
  Submitted: 'bg-blue-50 text-blue-800 ring-blue-600/30',
}

function approvalLevel(cost: number, days: number): string {
  if (cost < 25_000 && days < 10) return 'Project manager'
  if (cost < 100_000 && days < 30) return 'Sponsor'
  return 'Steering committee'
}

export default function Governance() {
  const openRisks = data.risks.filter((r) => r.status !== 'Closed')
  const [cell, setCell] = useState<{ l: number; i: number } | null>(null)
  const cellRisks = cell ? openRisks.filter((r) => r.likelihood === cell.l && r.impact === cell.i) : []
  const raci = caseStudy.raci
  const crs = [...data.changeRequests].sort((a, b) => (b.submittedDate ?? '9999').localeCompare(a.submittedDate ?? '9999'))
  const prjActions = data.actions.filter((a) => a.projectId === flagship.id).sort((a, b) => a.dueDate.localeCompare(b.dueDate))

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <Eyebrow>Governance & reporting</Eyebrow>
      <h1 className="text-3xl font-bold sm:text-4xl">One set of rules, applied the same way every week</h1>
      <p className="mt-2 max-w-3xl text-steel">
        Status, risk ratings and approval levels follow written rules, so two project managers would report the same project the same way.
        The full framework, process maps and templates are in the repository's governance folder.
      </p>

      <section className="mt-10">
        <SectionHeading eyebrow="Weekly cycle" title="From register update to steering committee">
          Each step has an owner and a deadline. The portfolio review discusses only exceptions: projects that need attention, critical risks and change requests waiting for a decision.
        </SectionHeading>
        <ol className="grid gap-3 md:grid-cols-5">
          {[
            ['Monday', 'Registers updated', 'Risks, issues and actions in the SharePoint lists (project assistant, task owners)'],
            ['Wednesday', 'Forecasts updated', 'Cost and milestone forecasts (project manager, controller)'],
            ['Thursday 12:00', 'Status report submitted', 'Template filled from the lists. The AI-drafted summary is reviewed by the PM. A flow reminds anyone who is late'],
            ['Thursday 14:00', 'Dashboard refreshed', 'Power BI refresh and weekly snapshot; exceptions listed by the PMO'],
            ['Friday', 'Portfolio review', 'Only projects that need attention. Decisions go to the decision log'],
          ].map(([d, t, s]) => (
            <li key={t} className="rounded-xl border border-line bg-white p-4 shadow-sm">
              <div className="font-mono text-xs text-muted">{d}</div>
              <div className="mt-1 font-display font-semibold">{t}</div>
              <div className="mt-1 text-sm text-steel">{s}</div>
            </li>
          ))}
        </ol>
      </section>

      <section className="mt-14 grid gap-8 lg:grid-cols-2">
        <div>
          <SectionHeading eyebrow="Risk register" title={`${openRisks.length} open risks across the portfolio`}>
            Score = likelihood × impact (1–5 each). Click a cell to list the risks in it.
          </SectionHeading>
          <RiskHeatmap risks={openRisks} selected={cell} onSelect={setCell} />
          {cell && (
            <div className="mt-4 space-y-2">
              <div className="text-sm font-medium">Likelihood {cell.l} × impact {cell.i}: {cellRisks.length} risk{cellRisks.length === 1 ? '' : 's'}</div>
              {cellRisks.map((r) => (
                <div key={r.id} className="rounded-lg border border-line bg-white px-3 py-2 text-sm">
                  <span className="font-mono text-xs text-muted">{r.id} · {r.projectId}</span> {r.title}
                  <div className="text-xs text-steel">Owner {r.owner} · {r.status}</div>
                </div>
              ))}
            </div>
          )}
        </div>
        <div>
          <SectionHeading eyebrow="Power Apps design, web version" title="Log a new risk">
            This is the same form as the Power Apps register app. The score and rating update as you type, and critical risks trigger the escalation rule. Nothing is saved.
          </SectionHeading>
          <RiskForm />
        </div>
      </section>

      <section className="mt-14">
        <SectionHeading eyebrow="Stage gates" title={`${flagship.id} passed ${caseStudy.stageGates.filter((g) => g.status === 'Passed').length} of ${caseStudy.stageGates.length} gates`}>
          A gate passes only when every criterion is met. Criteria are fixed per gate and kept in the SharePoint gate list.
        </SectionHeading>
        <div className="grid gap-3 md:grid-cols-3 lg:grid-cols-6">
          {caseStudy.stageGates.map((g) => (
            <Card key={g.gate} className={`p-4 ${g.status === 'Passed' ? '' : 'border-dashed'}`}>
              <div className="flex items-center justify-between gap-2">
                <div className="font-display text-sm font-semibold">{g.gate}</div>
              </div>
              <Badge tone={g.status === 'Passed' ? 'bg-green-50 text-green-800 ring-green-600/20' : g.status === 'In progress' ? 'bg-amber-50 text-amber-800 ring-amber-600/30' : undefined}>{g.status}</Badge>
              <div className="mt-1 text-xs text-muted">{g.date ? date(g.date, 'long') : 'not scheduled'}</div>
              <ul className="mt-3 space-y-1.5 text-xs">
                {g.criteria.map((c) => (
                  <li key={c.name} className="flex gap-1.5">
                    {c.done ? <CircleCheck size={14} className="mt-px shrink-0 text-ok" /> : <Circle size={14} className="mt-px shrink-0 text-slate-300" />}
                    <span className={c.done ? 'text-ink' : 'text-steel'}>{c.name}</span>
                  </li>
                ))}
              </ul>
            </Card>
          ))}
        </div>
      </section>

      <section className="mt-14">
        <SectionHeading eyebrow="Responsibilities" title={`RACI for ${flagship.id}`}>
          R = responsible, A = accountable (exactly one per activity), C = consulted, I = informed.
        </SectionHeading>
        <Table head={['Activity', ...raci.roles]}>
          {raci.rows.map((r) => (
            <tr key={r.activity}>
              <th scope="row" className="px-3 py-2 text-left font-medium whitespace-nowrap">{r.activity}</th>
              {r.assignments.map((a, i) => (
                <td key={i} className="px-3 py-2 text-center">
                  {a !== '-' && <span className={`inline-flex h-6 w-7 items-center justify-center rounded text-xs font-bold ${a === 'A' ? 'bg-midnight text-white' : a.includes('R') ? 'bg-brick text-midnight' : a === 'C' ? 'bg-blue-100 text-blue-800' : 'bg-slate-100 text-slate-600'}`}>{a}</span>}
                </td>
              ))}
            </tr>
          ))}
        </Table>
      </section>

      <section className="mt-14">
        <SectionHeading eyebrow="Change control" title="Change request log">
          The approver is set by cost and schedule impact. Under €25k and under 10 days, the project manager approves. Under €100k and under 30 days, the sponsor approves (for strategic projects, at the steering committee). Anything larger goes to the full steering committee.
        </SectionHeading>
        <Table head={['ID', 'Project', 'Change', 'Cost', 'Days', 'Approval level', 'Status', 'Submitted']}>
          {crs.map((c) => (
            <tr key={c.id} className={c.id === 'CR-001' ? 'bg-brick-soft/60' : ''}>
              <td className="px-3 py-2 font-mono text-xs">{c.id}</td>
              <td className="px-3 py-2 font-mono text-xs">{c.projectId}</td>
              <td className="px-3 py-2">{c.title}<div className="text-xs text-muted">{c.type}</div></td>
              <td className="px-3 py-2 text-right tabular-nums whitespace-nowrap">{eurFull(c.costImpact)}</td>
              <td className="px-3 py-2 text-right tabular-nums">{c.scheduleImpactDays}</td>
              <td className="px-3 py-2 whitespace-nowrap text-xs">{approvalLevel(c.costImpact, c.scheduleImpactDays)}</td>
              <td className="px-3 py-2"><Badge tone={CR_TONE[c.status]}>{c.status}</Badge></td>
              <td className="px-3 py-2 whitespace-nowrap text-xs">{date(c.submittedDate, 'long')}</td>
            </tr>
          ))}
        </Table>
      </section>

      <section className="mt-14 grid gap-8 lg:grid-cols-2">
        <div>
          <SectionHeading eyebrow="Action log" title={`Open actions on ${flagship.id}`} />
          <Table head={['ID', 'Action', 'Owner', 'Due']}>
            {prjActions.map((a) => (
              <tr key={a.id}>
                <td className="px-3 py-2 font-mono text-xs">{a.id}</td>
                <td className="px-3 py-2">{a.title}<div className="text-xs text-muted">{a.source}</div></td>
                <td className="px-3 py-2 whitespace-nowrap">{a.owner}</td>
                <td className={`px-3 py-2 whitespace-nowrap text-xs ${a.dueDate < AS_OF ? 'font-semibold text-bad' : ''}`}>{date(a.dueDate, 'long')}</td>
              </tr>
            ))}
          </Table>
        </div>
        <div>
          <SectionHeading eyebrow="Stakeholders" title="Influence and interest" />
          <StakeholderGrid />
        </div>
      </section>
    </div>
  )
}

function RiskHeatmap({ risks, selected, onSelect }: { risks: { likelihood: number; impact: number }[]; selected: { l: number; i: number } | null; onSelect: (c: { l: number; i: number } | null) => void }) {
  const count = (l: number, i: number) => risks.filter((r) => r.likelihood === l && r.impact === i).length
  return (
    <div className="inline-grid grid-cols-[auto_repeat(5,minmax(44px,64px))] gap-1 text-sm">
      {[5, 4, 3, 2, 1].map((l) => (
        <div key={l} className="contents">
          <div className="flex items-center pr-2 text-xs text-muted">{l === 3 ? 'Likelihood 3' : l}</div>
          {[1, 2, 3, 4, 5].map((i) => {
            const n = count(l, i)
            const rating = riskRating(l * i)
            const isSel = selected?.l === l && selected?.i === i
            return (
              <button key={i} onClick={() => onSelect(isSel ? null : { l, i })} aria-pressed={isSel}
                aria-label={`Likelihood ${l}, impact ${i}, score ${l * i}, ${rating}: ${n} risks`}
                className={`flex aspect-square flex-col items-center justify-center rounded-md border text-midnight transition ${isSel ? 'border-midnight ring-2 ring-midnight' : 'border-transparent hover:border-steel'}`}
                style={{ background: RATING_FILL[rating] }}>
                <span className="font-display text-lg font-bold">{n || ''}</span>
                <span className="text-[10px] text-muted">{l * i}</span>
              </button>
            )
          })}
        </div>
      ))}
      <div />
      {[1, 2, 3, 4, 5].map((i) => <div key={i} className="text-center text-xs text-muted">{i === 3 ? 'Impact 3' : i}</div>)}
    </div>
  )
}

const ACTIVE_PROJECTS = data.projects.filter((p) => !['Closed', 'Cancelled'].includes(p.phase))
const CATEGORIES = [...new Set(data.risks.map((r) => r.category))].sort()

function RiskForm() {
  const [form, setForm] = useState({ projectId: flagship.id, title: '', category: 'Supplier', likelihood: 3, impact: 3, owner: '', mitigation: '' })
  const [submitted, setSubmitted] = useState(false)
  const score = riskScore(form.likelihood, form.impact)
  const rating = riskRating(score)
  const errors = useMemo(() => {
    const e: string[] = []
    if (form.title.trim().length < 8) e.push('Describe the risk in at least 8 characters.')
    if (!form.owner.trim()) e.push('Every risk needs an owner.')
    if (score >= 12 && form.mitigation.trim().length < 10) e.push('High and critical risks need a mitigation.')
    return e
  }, [form, score])
  const upd = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    setSubmitted(false)
    setForm((f) => ({ ...f, [k]: k === 'likelihood' || k === 'impact' ? Number(e.target.value) : e.target.value }))
  }
  const field = 'mt-1 w-full rounded-md border border-line bg-white px-2 py-1.5 text-sm'

  return (
    <Card>
      <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); setSubmitted(true) }} noValidate>
        <label className="block text-sm text-steel">Project
          <select className={field} value={form.projectId} onChange={upd('projectId')}>
            {ACTIVE_PROJECTS.map((p) => <option key={p.id} value={p.id}>{p.id} · {p.name}</option>)}
          </select>
        </label>
        <label className="block text-sm text-steel">Risk description
          <input className={field} value={form.title} onChange={upd('title')} placeholder="e.g. Commissioning engineer not available in January" />
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="block text-sm text-steel">Category
            <select className={field} value={form.category} onChange={upd('category')}>{CATEGORIES.map((c) => <option key={c}>{c}</option>)}</select>
          </label>
          <label className="block text-sm text-steel">Owner
            <input className={field} value={form.owner} onChange={upd('owner')} placeholder="Name" />
          </label>
        </div>
        <div className="grid grid-cols-2 gap-3">
          {(['likelihood', 'impact'] as const).map((k) => (
            <label key={k} className="block text-sm capitalize text-steel">{k} <span className="font-mono text-ink">{form[k]}</span>
              <input type="range" min={1} max={5} value={form[k]} onChange={upd(k)} className="mt-2 w-full accent-[#141C26]" />
            </label>
          ))}
        </div>
        <div className="flex items-center gap-3 rounded-lg p-3" style={{ background: RATING_FILL[rating] }} aria-live="polite">
          <div className="font-display text-3xl font-bold text-midnight">{score}</div>
          <div className="text-sm">
            <RatingBadge rating={rating} />
            <div className="mt-1 text-xs text-steel">
              {rating === 'Critical' ? 'Escalate to sponsor within 2 working days, review weekly.' : rating === 'High' ? 'Mitigation plan required, review weekly.' : rating === 'Medium' ? 'Review every two weeks.' : 'Monitor monthly.'}
            </div>
          </div>
        </div>
        <label className="block text-sm text-steel">Mitigation {score >= 12 && <span className="text-bad">*</span>}
          <textarea className={field} rows={2} value={form.mitigation} onChange={upd('mitigation')} />
        </label>
        <button type="submit" className="rounded-lg bg-midnight px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800">Validate risk</button>
        {submitted && (errors.length ? (
          <Callout tone="warn"><ul className="list-disc pl-4">{errors.map((e) => <li key={e}>{e}</li>)}</ul></Callout>
        ) : (
          <Callout tone="info">
            Valid. In Power Apps this would create RSK-{String(data.risks.length + 1).padStart(3, '0')} on {form.projectId}
            {rating === 'Critical' ? ' and the escalation flow would notify the sponsor' : ''}. This demo saves nothing.
          </Callout>
        ))}
      </form>
    </Card>
  )
}

function StakeholderGrid() {
  const people = caseStudy.stakeholders
  const quadrant = (inf: number, int: number) => (inf >= 4 ? (int >= 4 ? 'Manage closely' : 'Keep satisfied') : int >= 4 ? 'Keep informed' : 'Monitor')
  const groups = ['Keep satisfied', 'Manage closely', 'Monitor', 'Keep informed']
  return (
    <div className="grid grid-cols-2 gap-2">
      {groups.map((g) => (
        <div key={g} className={`min-h-28 rounded-xl border p-3 ${g === 'Manage closely' ? 'border-brick bg-brick-soft/60' : 'border-line bg-white'}`}>
          <div className="text-xs font-semibold uppercase tracking-wide text-muted">{g}</div>
          <ul className="mt-2 space-y-1 text-sm">
            {people.filter((p) => quadrant(p.influence, p.interest) === g).map((p) => (
              <li key={p.role}><span className="font-medium">{p.name ?? 'Conveyor supplier'}</span> <span className="text-xs text-steel">· {p.role}</span></li>
            ))}
          </ul>
        </div>
      ))}
      <div className="col-span-2 text-center text-xs text-muted">↑ influence · interest →</div>
    </div>
  )
}
