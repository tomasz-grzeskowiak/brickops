// TypeScript port of data/generator/calc.py. calc.test.ts checks it against reference results from the Python model.

export type RiskRating = 'Low' | 'Medium' | 'High' | 'Critical'

export function riskScore(likelihood: number, impact: number): number {
  if (likelihood < 1 || likelihood > 5 || impact < 1 || impact > 5) throw new RangeError('likelihood and impact must be 1–5')
  return likelihood * impact
}

export function riskRating(score: number): RiskRating {
  if (score >= 20) return 'Critical'
  if (score >= 12) return 'High'
  if (score >= 5) return 'Medium'
  if (score >= 1) return 'Low'
  throw new RangeError('score must be >= 1')
}

/** Good elements per hour from a group of identical moulding machines. */
export function mouldingElementsPerHour(machines: number, cavities: number, cycleTimeS: number, availability: number, scrapRate: number): number {
  if (cycleTimeS <= 0) throw new RangeError('cycle time must be positive')
  return machines * cavities * (3600 / cycleTimeS) * availability * (1 - scrapRate)
}

export interface Stage {
  key: string
  name: string
  designCapacity: number // boxes per hour
  availability: number // 0..1
}

export const effectiveCapacity = (s: Stage): number => s.designCapacity * s.availability

export interface FlowResult {
  inputRate: number
  throughput: number
  bottleneck: string // stage key, or "moulding" when transport keeps up
  shortfall: number
  bufferFillHours: number | null
  utilisation: Record<string, number>
}

/** Serial flow line: throughput is limited by the smallest effective capacity. */
export function materialFlow(inputRate: number, stages: Stage[], bufferCapacity: number): FlowResult {
  let throughput = inputRate
  let bottleneck = 'moulding'
  for (const s of stages) {
    const cap = effectiveCapacity(s)
    if (cap < throughput) {
      throughput = cap
      bottleneck = s.key
    }
  }
  const shortfall = Math.max(0, inputRate - throughput)
  const utilisation: Record<string, number> = {}
  for (const s of stages) {
    const cap = effectiveCapacity(s)
    utilisation[s.key] = cap > 0 ? throughput / cap : 0
  }
  return { inputRate, throughput, bottleneck, shortfall, bufferFillHours: shortfall > 0 ? bufferCapacity / shortfall : null, utilisation }
}

export interface BusinessCaseInput {
  investment: number
  extraBoxesPerHour: number
  operatingHours: number
  contributionPerBox: number
  otherSavings: number
  extraOpex: number
  lifetimeYears: number
  discountRate: number
}

export interface BusinessCaseResult {
  extraBoxesPerYear: number
  extraContribution: number
  netAnnualBenefit: number
  paybackYears: number | null
  roi: number | null
  npv: number
  cashFlows: number[] // year 0..lifetime, undiscounted
}

export function businessCase(i: BusinessCaseInput): BusinessCaseResult {
  const extraBoxesPerYear = i.extraBoxesPerHour * i.operatingHours
  const extraContribution = extraBoxesPerYear * i.contributionPerBox
  const net = extraContribution + i.otherSavings - i.extraOpex
  let npv = -i.investment
  for (let t = 1; t <= i.lifetimeYears; t++) npv += net / (1 + i.discountRate) ** t
  return {
    extraBoxesPerYear,
    extraContribution,
    netAnnualBenefit: net,
    paybackYears: net > 0 ? i.investment / net : null,
    roi: i.investment > 0 ? (net * i.lifetimeYears - i.investment) / i.investment : null,
    npv,
    cashFlows: [-i.investment, ...Array.from({ length: i.lifetimeYears }, () => net)],
  }
}
