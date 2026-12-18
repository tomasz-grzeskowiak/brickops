import { Link } from 'react-router'
import { ArrowRight, BookOpen, Bot, ChartColumn, FileSpreadsheet, Network, Presentation, ShieldCheck } from 'lucide-react'
import { BrickMark, Card, Eyebrow, SectionHeading } from '../components/ui'
import { caseStudy, data, flagship, isActive } from '../data'
import { asset } from '../lib/asset'
import { HANDBOOK_URL } from '../lib/config'
import { eur, num, pct } from '../lib/format'

const r = caseStudy.results

const DELIVERABLES = [
  { icon: FileSpreadsheet, title: 'Advanced Excel workbook', text: 'Dynamic arrays, structured tables, What-If data tables, scenarios, Power Query, pivots with slicers. Every number is a formula.', to: '/toolkit#excel' },
  { icon: ChartColumn, title: 'Power BI report', text: 'Star schema, 35 DAX measures, five report pages. Generated as a Power BI Project and tested in Power BI Desktop.', to: '/toolkit#powerbi' },
  { icon: Presentation, title: 'Steering committee deck', text: 'Ten slides that lead to one decision, built from data with python-pptx. No number typed by hand.', to: '/toolkit#deck' },
  { icon: ShieldCheck, title: 'Governance pack', text: 'Weekly status report and template, stage gates, RACI, stakeholder map, As-Is/To-Be process maps, KPI dictionary.', to: '/governance' },
  { icon: Network, title: 'SharePoint & Power Platform', text: 'Site and list design, four Power Automate flows and a Power Apps register app, specified and ready to build.', to: '/toolkit#power-platform' },
  { icon: Bot, title: 'AI-assisted admin', text: 'Meeting notes become register updates through an LLM draft, a validation script and a human review checklist.', to: '/toolkit#ai' },
]

export default function Home() {
  const active = data.projects.filter(isActive)
  const attention = active.filter((p) => ['Critical', 'Delayed', 'At Risk'].includes(p.health))
  return (
    <>
      <section className="relative overflow-hidden bg-midnight text-white">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 py-16 sm:px-6 lg:grid-cols-[1.2fr_1fr] lg:py-24">
          <div>
            <Eyebrow><span className="text-brick">Project support kit · manufacturing projects</span></Eyebrow>
            <h1 className="text-4xl font-bold leading-tight text-white sm:text-5xl">
              Reports, governance and analysis that help project managers <span className="text-brick">decide faster</span>.
            </h1>
            <p className="mt-5 max-w-xl text-lg text-slate-300">
              BrickOps follows one fictional strategic project from data to decision. In a moulding hall, the conveyor has become the bottleneck.
              Around that project sits the toolkit a project assistant uses every week: Excel, Power BI, status reports, stage gates, SharePoint designs and AI-assisted admin.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link to="/case-study" className="inline-flex items-center gap-2 rounded-lg bg-brick px-5 py-3 font-semibold text-midnight hover:brightness-95">
                Read the case study <ArrowRight size={18} />
              </Link>
              <Link to="/flow-lab" className="inline-flex items-center gap-2 rounded-lg border border-white/25 px-5 py-3 font-semibold text-white hover:bg-white/10">
                Try the Material Flow Lab
              </Link>
            </div>
            <p className="mt-6 text-xs text-slate-400">Fictional company and synthetic data. Not affiliated with or endorsed by the LEGO Group.</p>
          </div>
          <div className="relative">
            <div className="rounded-2xl bg-white/5 p-5 ring-1 ring-white/10">
              <div className="flex items-center justify-between text-sm text-slate-300">
                <span className="font-mono">{flagship.id} · Moulding Hall 2</span>
                <span className="rounded-full bg-amber-500/20 px-2 py-0.5 text-xs text-amber-200">{flagship.health}</span>
              </div>
              <div className="mt-2 font-display text-2xl font-bold">{flagship.name}</div>
              <div className="mt-6 grid grid-cols-2 gap-4">
                <HeroStat label="Throughput today" value={`${num(r.asIs.throughput)}`} unit="boxes/h" tone="text-red-300" />
                <HeroStat label="After upgrade" value={`${num(r.toBe.throughput)}`} unit={`boxes/h · +${pct(r.improvementPct)}`} tone="text-brick" />
                <HeroStat label="Buffer full after" value={`${num(r.asIs.bufferFillHours!)} h`} unit="then machines block" />
                <HeroStat label="Expected payback" value={`${num(r.businessCase.Expected.paybackYears!)} y`} unit={`NPV ${eur(r.businessCase.Expected.npv, 1)}`} />
              </div>
              <div className="mt-6 rounded-lg bg-brick/10 p-3 text-sm text-slate-200 ring-1 ring-brick/30">
                <strong className="text-brick">Decision this week:</strong> extend the installation window by 21 days (+€65k) because the supplier delivers the drive modules late.
              </div>
            </div>
            <div className="pointer-events-none absolute -bottom-6 -right-4 hidden gap-1 opacity-80 lg:flex" aria-hidden="true">
              <BrickMark className="h-8 w-11" />
              <BrickMark className="h-8 w-11" color="#334155" />
              <BrickMark className="h-8 w-11" />
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
        <SectionHeading eyebrow="What is inside" title="Six deliverables, one dataset">
          Everything is generated from the same synthetic portfolio: {data.projects.length} projects, {data.sites.length} sites, {data.risks.length} risks and 12 months of equipment data.
          A status or a KPI therefore means the same thing in Excel, Power BI, the deck and this site.
        </SectionHeading>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {DELIVERABLES.map((d) => (
            <Link key={d.title} to={d.to} className="group">
              <Card className="h-full transition group-hover:border-steel group-hover:shadow-md">
                <d.icon className="text-midnight" size={22} />
                <h3 className="mt-3 text-lg font-bold">{d.title}</h3>
                <p className="mt-1 text-sm text-steel">{d.text}</p>
                <span className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-eng">Open <ArrowRight size={14} /></span>
              </Card>
            </Link>
          ))}
        </div>
        <a href={HANDBOOK_URL} className="group mt-4 block">
          <Card className="flex flex-col gap-4 transition group-hover:border-steel group-hover:shadow-md sm:flex-row sm:items-center">
            <BookOpen className="shrink-0 text-midnight" size={22} />
            <div className="flex-1">
              <h3 className="text-lg font-bold">BrickOps Handbook</h3>
              <p className="mt-1 text-sm text-steel">
                The documentation of this project: guides for users, administrators and developers, and a reference generated from the Power BI model.
              </p>
            </div>
            <span className="inline-flex shrink-0 items-center gap-1 text-sm font-medium text-eng">Read the handbook <ArrowRight size={14} /></span>
          </Card>
        </a>
      </section>

      <section className="border-y border-line bg-white">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 py-14 sm:px-6 lg:grid-cols-2">
          <div>
            <SectionHeading eyebrow="Portfolio at a glance" title={`${attention.length} of ${active.length} active projects need attention`}>
              Health is calculated by one rule, not chosen. Forecast ≥3% over budget or an open critical risk makes a project At Risk. An overdue milestone makes it Delayed.
              Forecast ≥10% over budget or a milestone more than 30 days late makes it Critical.
            </SectionHeading>
            <ul className="space-y-2">
              {attention.slice(0, 5).map((p) => (
                <li key={p.id} className="flex items-start justify-between gap-3 rounded-lg border border-line px-3 py-2 text-sm">
                  <span><span className="font-mono text-xs text-muted">{p.id}</span> {p.name}<br /><span className="text-xs text-steel">{p.healthReasons.join(' · ')}</span></span>
                  <span className="shrink-0 text-xs font-semibold">{p.health}</span>
                </li>
              ))}
            </ul>
            <Link to="/portfolio" className="mt-4 inline-flex items-center gap-1 text-sm font-medium text-eng">Open the portfolio view <ArrowRight size={14} /></Link>
          </div>
          <figure>
            <img src={asset('images/powerbi/powerbi-executive-overview.webp')} alt="Power BI Executive Overview page of the BrickOps report"
              className="w-full rounded-xl border border-line shadow-sm" loading="lazy" />
            <figcaption className="mt-2 text-xs text-muted">Power BI report, Executive Overview page (screenshot from Power BI Desktop).</figcaption>
          </figure>
        </div>
      </section>
    </>
  )
}

function HeroStat({ label, value, unit, tone = 'text-white' }: { label: string; value: string; unit: string; tone?: string }) {
  return (
    <div>
      <div className="text-xs uppercase tracking-wide text-slate-400">{label}</div>
      <div className={`font-display text-3xl font-bold tabular-nums ${tone}`}>{value}</div>
      <div className="text-xs text-slate-400">{unit}</div>
    </div>
  )
}
