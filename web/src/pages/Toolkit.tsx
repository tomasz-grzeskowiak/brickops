import { useState } from 'react'
import { Download, FileText } from 'lucide-react'
import { Callout, Card, Eyebrow, SectionHeading } from '../components/ui'
import { asset } from '../lib/asset'
import { HANDBOOK_URL, REPO_URL as REPO } from '../lib/config'

function Gallery({ items, base }: { items: { file: string; label: string; note: string }[]; base: string }) {
  const [i, setI] = useState(0)
  const cur = items[i]
  return (
    <div>
      <div className="flex flex-wrap gap-1" role="tablist">
        {items.map((it, k) => (
          <button key={it.file} role="tab" aria-selected={k === i} onClick={() => setI(k)}
            className={`rounded-md px-3 py-1.5 text-sm ${k === i ? 'bg-midnight text-white' : 'bg-white text-steel ring-1 ring-line hover:text-midnight'}`}>
            {it.label}
          </button>
        ))}
      </div>
      <figure className="mt-3">
        <img src={asset(`${base}/${cur.file}`)} alt={`${cur.label}: ${cur.note}`} className="w-full rounded-xl border border-line bg-white shadow-sm" loading="lazy" />
        <figcaption className="mt-2 text-sm text-steel">{cur.note}</figcaption>
      </figure>
    </div>
  )
}

function DownloadLink({ file, label, size }: { file: string; label: string; size: string }) {
  return (
    <a href={asset(`downloads/${file}`)} download className="flex items-center justify-between gap-3 rounded-lg border border-line bg-white px-3 py-2 text-sm hover:border-steel">
      <span className="flex items-center gap-2"><Download size={16} className="text-eng" /> {label}</span>
      <span className="font-mono text-xs text-muted">{size}</span>
    </a>
  )
}

function Section({ id, eyebrow, title, intro, children }: { id: string; eyebrow: string; title: string; intro: React.ReactNode; children: React.ReactNode }) {
  return (
    <section id={id} className="scroll-mt-20 border-t border-line py-12">
      <SectionHeading eyebrow={eyebrow} title={title}>{intro}</SectionHeading>
      {children}
    </section>
  )
}

export default function Toolkit() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <Eyebrow>Toolkit · downloads and screenshots</Eyebrow>
      <h1 className="text-3xl font-bold sm:text-4xl">The files behind the case study</h1>
      <p className="mt-2 max-w-3xl text-steel">
        Every file is generated from the same synthetic dataset by scripts in the repository. Download them, open them, and change the inputs.
      </p>
      <nav className="mt-6 flex flex-wrap gap-2 text-sm" aria-label="Toolkit sections">
        {[['excel', 'Excel'], ['powerbi', 'Power BI'], ['deck', 'Presentation'], ['reports', 'Status report'], ['power-platform', 'SharePoint & Power Platform'], ['ai', 'AI workflow']].map(([id, l]) => (
          <a key={id} href={`#${id}`} className="rounded-full border border-line bg-white px-3 py-1 hover:border-steel">{l}</a>
        ))}
      </nav>

      <Section id="excel" eyebrow="Advanced Excel" title="Manufacturing Portfolio Analysis workbook"
        intro="20 sheets. The data sits in structured tables. Analysis sheets use dynamic arrays (FILTER, SORTBY, UNIQUE, LET, XLOOKUP), a What-If data table, Scenario Manager, a Power Query connection and pivot tables with slicers. Inputs are yellow; everything else is calculated.">
        <div className="grid gap-6 lg:grid-cols-[1fr_300px]">
          <Gallery base="images/excel" items={[
            { file: 'dashboard.webp', label: 'Dashboard', note: 'Executive dashboard. The site and category drop-downs drive every KPI, the attention list and the charts through FILTER formulas.' },
            { file: 'material-flow.webp', label: 'Material Flow', note: 'Level 1 capacity model, As-Is and To-Be, with a What-If data table on the conveyor capacity.' },
            { file: 'business-case.webp', label: 'Business Case', note: 'Payback, ROI and NPV for three scenarios. Built with Scenario Manager and summarised on its own sheet.' },
            { file: 'risk-matrix.webp', label: 'Risk Matrix', note: 'A 5×5 heatmap counted with COUNTIFS, plus the open high and critical risks sorted by score.' },
            { file: 'cost-analysis.webp', label: 'Cost Analysis', note: 'Monthly spend by category from a pivot table with slicers, and budget against forecast per project.' },
          ]} />
          <div className="space-y-2">
            <DownloadLink file="BrickOps-Manufacturing-Portfolio-Analysis.xlsx" label="Workbook (.xlsx)" size="478 KB" />
            <Callout tone="note">Built with Python (xlsxwriter) and finished through Excel automation, so the data table, scenarios and slicers are real Excel features.</Callout>
          </div>
        </div>
      </Section>

      <Section id="powerbi" eyebrow="Power BI" title="Portfolio report: star schema, 35 DAX measures, five pages"
        intro="A Power BI Project (PBIP) with a semantic model of 10 tables, a calculated date table and 15 relationships. The report is generated as PBIR files, opened and refreshed in Power BI Desktop, and checked page by page.">
        <div className="grid gap-6 lg:grid-cols-[1fr_300px]">
          <Gallery base="images/powerbi" items={[
            { file: 'powerbi-executive-overview.webp', label: 'Executive Overview', note: 'Portfolio KPIs, budget against forecast by site, health split and the attention list. Slicers for site and category.' },
            { file: 'powerbi-schedule-milestones.webp', label: 'Schedule', note: 'Milestones by status and month, overdue milestones and the gate calendar.' },
            { file: 'powerbi-financial-performance.webp', label: 'Financials', note: 'Cumulative actual cost, cost by category and a budget table with variance.' },
            { file: 'powerbi-risk-governance.webp', label: 'Risk & Governance', note: 'Risk heatmap from a matrix visual, risks by category, change requests by status and the high-risk list.' },
            { file: 'powerbi-equipment-material-handling.webp', label: 'Material Handling', note: 'Blocked machine hours in Moulding Hall 2 and utilisation of conveyor CEM-CNV-02: the evidence behind PRJ-001.' },
          ]} />
          <div className="space-y-2">
            <DownloadLink file="BrickOps-PowerBI.zip" label="Power BI project, data and DAX (.zip)" size="143 KB" />
            <Callout tone="note">Unzip to <code className="font-mono">{'C:\\'}</code> and open <code className="font-mono">BrickOps.pbip</code> in Power BI Desktop, then select Refresh. If you unzip elsewhere, change the DataFolder parameter first. The README in the zip has the steps.</Callout>
          </div>
        </div>
      </Section>

      <Section id="deck" eyebrow="Visual communication" title="Steering committee deck, week 50"
        intro="Ten slides that lead to one decision. Each title states the conclusion, each chart answers one question, and the appendix holds the detail. The deck is built from the data, so the numbers match the workbook.">
        <div className="grid gap-6 lg:grid-cols-[1fr_300px]">
          <Gallery base="images/deck" items={Array.from({ length: 10 }, (_, k) => ({
            file: `slide-${String(k + 1).padStart(2, '0')}.webp`, label: String(k + 1),
            note: ['Title', 'Executive summary: status, decision and key numbers', 'Where the material flow stops', 'Evidence from twelve months of equipment data', 'Options assessed', 'Business case in three scenarios', 'Schedule and budget', 'Risks and the open issue', 'Decision required: CR-001', 'Appendix: assumptions and method'][k],
          }))} />
          <div className="space-y-2">
            <DownloadLink file="BrickOps-PRJ-001-Steering-Committee-W50.pptx" label="Deck (.pptx)" size="73 KB" />
            <DownloadLink file="BrickOps-PRJ-001-Steering-Committee-W50.pdf" label="Deck (.pdf)" size="206 KB" />
          </div>
        </div>
      </Section>

      <Section id="reports" eyebrow="Documentation structure" title="Weekly status report and template"
        intro="Three pages a manager can scan in a few minutes: RAG per dimension, what changed, decisions needed, milestones, budget, top risks and next actions. The template has guidance text in each section, so any project manager fills it in the same way.">
        <div className="grid gap-3 sm:grid-cols-3">
          <DownloadLink file="BrickOps-PRJ-001-Weekly-Status-Report-2026-W50.pdf" label="Filled report, week 50 (.pdf)" size="210 KB" />
          <DownloadLink file="BrickOps-PRJ-001-Weekly-Status-Report-2026-W50.docx" label="Filled report (.docx)" size="40 KB" />
          <DownloadLink file="BrickOps-Weekly-Status-Report-Template.docx" label="Template (.docx)" size="38 KB" />
        </div>
        <p className="mt-4 text-sm text-steel">
          Stage gates, RACI, stakeholder map, As-Is/To-Be process maps and the KPI dictionary are in the{' '}
          <a className="text-eng underline" href={HANDBOOK_URL}>BrickOps Handbook</a>, with guides for users, administrators and developers.
        </p>
      </Section>

      <Section id="power-platform" eyebrow="SharePoint · Power Apps · Power Automate" title="Designed for Microsoft 365, ready to build"
        intro="The SharePoint site, lists, flows and app are specified in detail: columns, permissions, triggers, conditions and Power Fx formulas. They are not deployed, because that needs a Microsoft 365 tenant. Each design is marked that way in the repository.">
        <div className="grid gap-4 md:grid-cols-3">
          {[
            { t: 'SharePoint site', d: 'Communication site with a document library (metadata, versioning, content approval) and six lists: projects, milestones, risks, issues, actions and change requests. Power BI connects to the same lists.', f: 'SHAREPOINT_DESIGN.md' },
            { t: 'Power Automate', d: 'Four flows: a weekly report reminder, change request approval routed by cost and schedule impact, critical risk escalation, and a digest of overdue actions.', f: 'POWER_AUTOMATE_FLOWS.md' },
            { t: 'Power Apps', d: 'A register app for project assistants, with a risk form that scores as you type, a change request form that shows its approval route, and quick entry for actions. The risk form on the Governance page of this site is a working web version.', f: 'POWER_APPS_DESIGN.md' },
          ].map((x) => (
            <Card key={x.t}>
              <FileText size={20} />
              <h3 className="mt-2 font-bold">{x.t}</h3>
              <p className="mt-1 text-sm text-steel">{x.d}</p>
              <a className="mt-3 inline-block text-sm text-eng underline" href={`${REPO}/blob/main/power-platform/${x.f}`}>{x.f}</a>
            </Card>
          ))}
        </div>
      </Section>

      <Section id="ai" eyebrow="AI tools, used responsibly" title="Meeting notes to register updates, with a person in the loop"
        intro="A local language model (qwen3:8b) drafts actions, risk updates and change requests from raw meeting notes. A validation script then checks the draft against the project data. The project assistant approves every line before it is saved.">
        <div className="grid gap-4 lg:grid-cols-3">
          <Card>
            <div className="font-mono text-xs text-muted">1 · raw notes (excerpt)</div>
            <pre className="mt-2 whitespace-pre-wrap font-mono text-xs leading-relaxed text-ink">{`- supplier mail fri: drive modules not before wk 2/2027
- liam will push for a firm date in writing -> by next tue
- cost of moving: extra crew weekends ~65k, 3 weeks
- -> needs CR. diego L writes CR-001 today
- business case update still not done (due tomorrow 9 dec, Liam K)`}</pre>
          </Card>
          <Card>
            <div className="font-mono text-xs text-muted">2 · LLM draft (JSON)</div>
            <p className="mt-2 text-sm text-steel">4 actions, 3 risk updates, 1 decision and 1 change request, shown as the model returned them. Every action carries its source phrase and a confidence level. The model put “next tue” on a Sunday and left out the task of writing CR-001.</p>
          </Card>
          <Card>
            <div className="font-mono text-xs text-muted">3 · validator → review checklist</div>
            <ul className="mt-2 space-y-1.5 text-sm">
              <li><span className="font-semibold text-bad">Must fix:</span> “next tue” is 15 December, not the 13th; “Liam K” is not a known person</li>
              <li><span className="font-semibold text-warn">Check:</span> action 4 looks like existing ACT-056</li>
              <li><span className="font-semibold text-warn">Check:</span> RSK-003 score change needs the risk owner</li>
              <li><span className="font-semibold text-eng">Note:</span> the change request matches CR-001. Link it, do not create a duplicate</li>
            </ul>
          </Card>
        </div>
        <p className="mt-4 text-sm text-steel">
          Over four meetings the model found 15 of 16 actions but got only 11 of 16 due dates right. The script flagged every wrong date. It cannot see a missing action, so a person still compares the draft with the notes.{' '}
          <a className="text-eng underline" href={`${REPO}/tree/main/ai-workflow`}>Prompts, model runs and scores</a>.
        </p>
      </Section>
    </div>
  )
}
