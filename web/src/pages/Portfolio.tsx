import { useMemo, useState } from 'react'
import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Card, Eyebrow, HealthBadge, Stat, Table } from '../components/ui'
import { AS_OF, data, isActive, siteName, type Project } from '../data'
import { date, eur, pct } from '../lib/format'

const HEALTH_ORDER = ['Critical', 'Delayed', 'At Risk', 'On Track', 'Not applicable']
const HEALTH_COLOR: Record<string, string> = { 'On Track': '#16A34A', 'At Risk': '#D97706', Delayed: '#EA580C', Critical: '#DC2626', 'Not applicable': '#94A3B8' }
const categories = [...new Set(data.projects.map((p) => p.category))].sort()

type SortKey = 'id' | 'health' | 'variance' | 'progress'

function Select({ label, value, onChange, options }: { label: string; value: string; onChange: (v: string) => void; options: { value: string; label: string }[] }) {
  return (
    <label className="flex flex-col text-xs text-muted">
      {label}
      <select value={value} onChange={(e) => onChange(e.target.value)} className="mt-1 rounded-md border border-line bg-white px-2 py-1.5 text-sm text-ink">
        <option value="">All</option>
        {options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
      </select>
    </label>
  )
}

export default function Portfolio() {
  const [site, setSite] = useState('')
  const [category, setCategory] = useState('')
  const [health, setHealth] = useState('')
  const [sort, setSort] = useState<SortKey>('health')

  const projects = useMemo(() => data.projects.filter((p) => (!site || p.siteId === site) && (!category || p.category === category) && (!health || p.health === health)), [site, category, health])
  const ids = new Set(projects.map((p) => p.id))
  const active = projects.filter(isActive)
  const attention = active.filter((p) => p.health !== 'On Track')
  const budget = projects.reduce((s, p) => s + p.budget, 0)
  const actual = projects.reduce((s, p) => s + p.actualCost, 0)
  const fac = projects.reduce((s, p) => s + p.forecastAtCompletion, 0)
  const openRisks = data.risks.filter((r) => ids.has(r.projectId) && r.status !== 'Closed')
  const overdue = data.milestones.filter((m) => ids.has(m.projectId) && m.status !== 'Completed' && m.plannedDate < AS_OF)

  const sorted = [...projects].sort((a, b) => {
    if (sort === 'health') return HEALTH_ORDER.indexOf(a.health) - HEALTH_ORDER.indexOf(b.health) || a.id.localeCompare(b.id)
    if (sort === 'variance') return (b.forecastAtCompletion - b.budget) / b.budget - (a.forecastAtCompletion - a.budget) / a.budget
    if (sort === 'progress') return b.progress - a.progress
    return a.id.localeCompare(b.id)
  })

  const bySite = data.sites.map((s) => {
    const ps = projects.filter((p) => p.siteId === s.id)
    return { site: s.id, Budget: ps.reduce((x, p) => x + p.budget, 0), Forecast: ps.reduce((x, p) => x + p.forecastAtCompletion, 0), Actual: ps.reduce((x, p) => x + p.actualCost, 0) }
  }).filter((r) => r.Budget > 0)
  const healthData = HEALTH_ORDER.slice(0, 4).map((h) => ({ name: h, value: active.filter((p) => p.health === h).length })).filter((d) => d.value > 0)
  const filtered = site || category || health

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <Eyebrow>Portfolio view · data as of {date(AS_OF, 'long')} · reporting week {data.meta.reportingWeek}</Eyebrow>
      <h1 className="text-3xl font-bold sm:text-4xl">Manufacturing project portfolio</h1>
      <p className="mt-2 max-w-3xl text-steel">
        {data.projects.length} fictional capital and improvement projects across {data.sites.length} sites. These are the same figures as in the Excel dashboard and the Power BI report.
        Health comes from the rules in the governance framework.
      </p>

      <div className="mt-6 flex flex-wrap items-end gap-3">
        <Select label="Site" value={site} onChange={setSite} options={data.sites.map((s) => ({ value: s.id, label: `${s.id} · ${s.name}` }))} />
        <Select label="Category" value={category} onChange={setCategory} options={categories.map((c) => ({ value: c, label: c }))} />
        <Select label="Health" value={health} onChange={setHealth} options={HEALTH_ORDER.map((h) => ({ value: h, label: h }))} />
        {filtered && <button className="rounded-md px-2 py-1.5 text-sm text-eng hover:underline" onClick={() => { setSite(''); setCategory(''); setHealth('') }}>Clear filters</button>}
      </div>

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-6">
        <Stat label="Active projects" value={active.length} note={`${projects.length} in selection`} />
        <Stat label="Need attention" value={<span className={attention.length ? 'text-warn' : ''}>{attention.length}</span>} note="At Risk, Delayed or Critical" accent />
        <Stat label="Approved budget" value={eur(budget, 1)} />
        <Stat label="Actual cost" value={eur(actual, 1)} note={budget ? `${pct(actual / budget, 0)} of budget` : undefined} />
        <Stat label="Forecast at completion" value={eur(fac, 1)} note={budget ? `${fac > budget ? '+' : ''}${pct((fac - budget) / budget)} vs budget` : undefined} />
        <Stat label="Open risks" value={openRisks.length} note={`${openRisks.filter((r) => r.rating === 'Critical').length} critical · ${overdue.length} overdue milestones`} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <div className="mb-2 font-display font-semibold">Budget, forecast and actual cost by site</div>
          <div className="h-64">
            <ResponsiveContainer>
              <BarChart data={bySite} margin={{ left: 10, right: 10 }}>
                <CartesianGrid vertical={false} stroke="#E2E8F0" />
                <XAxis dataKey="site" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} tickFormatter={(v) => eur(Number(v), 0)} width={56} />
                <Tooltip formatter={(v, n) => [eur(Number(v)), n]} labelFormatter={(s) => siteName[s as string] ?? s} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="Budget" fill="#CBD5E1" radius={[3, 3, 0, 0]} />
                <Bar dataKey="Forecast" fill="#141C26" radius={[3, 3, 0, 0]} />
                <Bar dataKey="Actual" fill="#FFCE32" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
        <Card>
          <div className="mb-2 font-display font-semibold">Health of active projects</div>
          <div className="h-64">
            <ResponsiveContainer>
              <PieChart>
                <Pie data={healthData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={2} label={({ value }) => value}>
                  {healthData.map((d) => <Cell key={d.name} fill={HEALTH_COLOR[d.name]} />)}
                </Pie>
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      {!filtered && (
        <Card className="mt-6">
          <div className="mb-2 font-display font-semibold">Weekly trend: open risks and overdue milestones (last 12 weeks)</div>
          <div className="h-52">
            <ResponsiveContainer>
              <LineChart data={data.portfolioTrend} margin={{ left: 0, right: 16 }}>
                <CartesianGrid stroke="#E2E8F0" />
                <XAxis dataKey="week" tick={{ fontSize: 11 }} tickFormatter={(w) => String(w).slice(5)} />
                <YAxis tick={{ fontSize: 11 }} allowDecimals={false} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line dataKey="openRisks" name="Open risks" stroke="#141C26" strokeWidth={2} dot={false} />
                <Line dataKey="openCriticalRisks" name="Open critical risks" stroke="#DC2626" strokeWidth={2} dot={false} />
                <Line dataKey="milestonesOverdue" name="Overdue milestones" stroke="#D97706" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </Card>
      )}

      <div className="mt-8 flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-xl font-bold">Projects ({projects.length})</h2>
        <label className="text-sm text-steel">
          Sort by{' '}
          <select value={sort} onChange={(e) => setSort(e.target.value as SortKey)} className="rounded-md border border-line bg-white px-2 py-1 text-sm">
            <option value="health">Health</option>
            <option value="variance">Forecast variance</option>
            <option value="progress">Progress</option>
            <option value="id">Project ID</option>
          </select>
        </label>
      </div>
      <Table className="mt-3" head={['Project', 'Site', 'Category', 'Phase', 'Progress', 'Budget', 'Forecast', 'Variance', 'Health', 'Why']}>
        {sorted.map((p) => <ProjectRow key={p.id} p={p} />)}
      </Table>
    </div>
  )
}

function ProjectRow({ p }: { p: Project }) {
  const variance = (p.forecastAtCompletion - p.budget) / p.budget
  return (
    <tr className={p.id === 'PRJ-001' ? 'bg-brick-soft/60' : ''}>
      <td className="px-3 py-2"><span className="font-mono text-xs text-muted">{p.id}</span><br /><span className="font-medium">{p.name}</span></td>
      <td className="px-3 py-2" title={siteName[p.siteId]}>{p.siteId}</td>
      <td className="px-3 py-2 whitespace-nowrap">{p.category}</td>
      <td className="px-3 py-2 whitespace-nowrap">{p.phase}</td>
      <td className="px-3 py-2">
        <div className="h-1.5 w-20 rounded bg-slate-200"><div className="h-1.5 rounded bg-midnight" style={{ width: `${p.progress * 100}%` }} /></div>
        <span className="text-xs text-muted">{pct(p.progress, 0)}</span>
      </td>
      <td className="px-3 py-2 text-right tabular-nums">{eur(p.budget)}</td>
      <td className="px-3 py-2 text-right tabular-nums">{eur(p.forecastAtCompletion)}</td>
      <td className={`px-3 py-2 text-right tabular-nums ${variance >= 0.03 ? 'text-bad' : variance <= 0 ? 'text-ok' : ''}`}>{variance > 0 ? '+' : ''}{pct(variance)}</td>
      <td className="px-3 py-2"><HealthBadge health={p.health} /></td>
      <td className="px-3 py-2 text-xs text-steel">{p.healthReasons.join('; ') || '—'}</td>
    </tr>
  )
}
