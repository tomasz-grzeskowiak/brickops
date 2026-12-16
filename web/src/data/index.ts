import raw from './brickops.web.json'

export const data = raw
export type Project = (typeof raw.projects)[number]
export type Risk = (typeof raw.risks)[number]
export type Milestone = (typeof raw.milestones)[number]
export type ChangeRequest = (typeof raw.changeRequests)[number]

export const AS_OF = raw.meta.asOf
export const siteName = Object.fromEntries(raw.sites.map((s) => [s.id, s.name])) as Record<string, string>
export const flagship = raw.projects.find((p) => p.id === raw.caseStudy.projectId)!
export const caseStudy = raw.caseStudy

export const INACTIVE_PHASES = ['Closed', 'Cancelled', 'On Hold']
export const isActive = (p: Project) => !INACTIVE_PHASES.includes(p.phase)
