// Slim, web-ready copy of the BrickOps dataset (data/output/brickops.json -> src/data/brickops.web.json).
// Raw monthly equipment metrics are aggregated here, so the browser downloads ~10% of the full dataset.
// If the source file is missing (for example in a hosting build), the committed JSON is used as it is.
import { existsSync, readFileSync, writeFileSync } from 'node:fs'

const SRC = new URL('../../data/output/brickops.json', import.meta.url)
const OUT = new URL('../src/data/brickops.web.json', import.meta.url)

if (!existsSync(SRC)) {
  console.log('build-data: source dataset not found, keeping committed src/data/brickops.web.json')
  process.exit(0)
}

const db = JSON.parse(readFileSync(SRC, 'utf8'))
const person = Object.fromEntries(db.people.map((p) => [p.id, p.name]))
const round = (x, d = 1) => Math.round(x * 10 ** d) / 10 ** d

const projects = db.projects.map((p) => ({
  id: p.id, name: p.name, siteId: p.siteId, category: p.category, priority: p.priority, strategic: p.strategic,
  description: p.description, projectManager: person[p.projectManagerId], sponsor: person[p.sponsorId],
  startDate: p.startDate, plannedEndDate: p.plannedEndDate, actualEndDate: p.actualEndDate, phase: p.phase,
  progress: p.progress, budget: p.budget, actualCost: p.actualCost, forecastAtCompletion: p.forecastAtCompletion,
  health: p.health, healthReasons: p.healthReasons,
}))

const milestones = db.milestones.map((m) => ({
  id: m.id, projectId: m.projectId, name: m.name, isGate: m.isGate, plannedDate: m.plannedDate,
  actualDate: m.actualDate, status: m.status, daysLate: m.daysLate,
}))

const risks = db.risks.map((r) => ({
  id: r.id, projectId: r.projectId, title: r.title, category: r.category, likelihood: r.likelihood, impact: r.impact,
  score: r.score, rating: r.rating, residualScore: r.residualScore, owner: person[r.ownerId], status: r.status, mitigation: r.mitigation,
}))

const issues = db.issues.map((i) => ({
  id: i.id, projectId: i.projectId, title: i.title, rootCause: i.rootCause, severity: i.severity, status: i.status,
  raisedDate: i.raisedDate, owner: person[i.ownerId],
}))

const changeRequests = db.changeRequests.map((c) => ({
  id: c.id, projectId: c.projectId, type: c.type, title: c.title, status: c.status, costImpact: c.costImpact,
  scheduleImpactDays: c.scheduleImpactDays, submittedDate: c.submittedDate, decisionDate: c.decisionDate,
  requestedBy: person[c.requestedById],
}))

const actions = db.actions
  .filter((a) => a.status === 'Open')
  .map((a) => ({ id: a.id, projectId: a.projectId, title: a.title, owner: person[a.ownerId], dueDate: a.dueDate, source: a.source }))

const decisions = db.decisions.map((d) => ({ ...d, decisionMaker: person[d.decisionMakerId], decisionMakerId: undefined }))

// Hall 2 monthly evidence: boxes offered by moulding vs transported by the conveyor, blocked hours
const cs = db.caseStudy
const hall2 = new Map(db.equipment.filter((e) => e.siteId === 'CEM' && e.area === 'Moulding Hall 2').map((e) => [e.id, e]))
const byMonth = new Map()
for (const m of db.equipmentMetrics) {
  const row = byMonth.get(m.month) ?? { month: m.month, offered: 0, transported: 0, blockedHours: 0, conveyorUtilisation: 0 }
  if (hall2.has(m.equipmentId)) {
    const e = hall2.get(m.equipmentId)
    row.offered += (e.designCapacityPerHour * m.runHours * (1 - cs.params.moulding.scrapRate)) / cs.params.boxSize
    row.blockedHours += m.blockedHours
  }
  if (m.equipmentId === 'CEM-CNV-02') {
    row.transported = m.output
    row.conveyorUtilisation = m.output / m.designOutput
  }
  byMonth.set(m.month, row)
}
const hall2Monthly = [...byMonth.values()]
  .sort((a, b) => a.month.localeCompare(b.month))
  .map((r) => ({ month: r.month, offered: Math.round(r.offered), transported: Math.round(r.transported),
    blockedHours: Math.round(r.blockedHours), conveyorUtilisation: round(r.conveyorUtilisation, 3) }))

// Portfolio trend from weekly snapshots
const weeks = new Map()
for (const s of db.snapshots) {
  const w = weeks.get(s.week) ?? { week: s.week, date: s.date, actualCost: 0, milestonesOverdue: 0, openRisks: 0, openCriticalRisks: 0 }
  w.actualCost += s.actualCost
  w.milestonesOverdue += s.milestonesOverdue
  w.openRisks += s.openRisks
  w.openCriticalRisks += s.openCriticalRisks
  weeks.set(s.week, w)
}

// PRJ-001 cumulative cost by month
const prjCost = new Map()
for (const t of db.costs.filter((c) => c.projectId === 'PRJ-001')) {
  const month = t.date.slice(0, 7)
  prjCost.set(month, (prjCost.get(month) ?? 0) + t.amount)
}
let cum = 0
const prj001Cost = [...prjCost.entries()].sort().map(([month, amount]) => ({ month, amount, cumulative: (cum += amount) }))

const out = {
  meta: db.meta,
  sites: db.sites.map((s) => ({ id: s.id, name: s.name, region: s.region, country: s.country })),
  projects, milestones, risks, issues, changeRequests, actions, decisions,
  caseStudy: {
    projectId: cs.projectId, params: cs.params, results: cs.results, raci: cs.raci, stageGates: cs.stageGates,
    stakeholders: cs.stakeholders.map((s) => ({ name: person[s.personId], role: s.projectRole, influence: s.influence, interest: s.interest })),
    hall2Monthly, prj001Cost,
  },
  portfolioTrend: [...weeks.values()].sort((a, b) => a.week.localeCompare(b.week)),
}
writeFileSync(OUT, JSON.stringify(out))
console.log(`build-data: wrote src/data/brickops.web.json (${(JSON.stringify(out).length / 1024).toFixed(0)} KB)`)
