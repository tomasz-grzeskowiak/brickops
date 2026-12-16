import { describe, expect, it } from 'vitest'
import reference from './__fixtures__/reference.json'
import { businessCase, materialFlow, mouldingElementsPerHour, riskRating, riskScore } from './calc'
import data from '../data/brickops.web.json'

describe('material flow matches the Python model', () => {
  for (const c of reference.flow) {
    const i = c.input
    it(`${i.machines} machines, conveyor ${i.stages[0].designCapacity} boxes/h`, () => {
      const elements = mouldingElementsPerHour(i.machines, i.cavities, i.cycleTimeS, i.availability, i.scrapRate)
      expect(elements).toBeCloseTo(c.expected.elementsPerHour, 6)
      const r = materialFlow(elements / i.boxSize, i.stages, i.bufferCapacity)
      expect(r.inputRate).toBeCloseTo(c.expected.inputRate, 9)
      expect(r.throughput).toBeCloseTo(c.expected.throughput, 9)
      expect(r.bottleneck).toBe(c.expected.bottleneck)
      expect(r.shortfall).toBeCloseTo(c.expected.shortfall, 9)
      if (c.expected.bufferFillHours === null) expect(r.bufferFillHours).toBeNull()
      else expect(r.bufferFillHours).toBeCloseTo(c.expected.bufferFillHours, 9)
      for (const [k, v] of Object.entries(c.expected.utilisation)) expect(r.utilisation[k]).toBeCloseTo(v as number, 9)
    })
  }
})

describe('business case matches the Python model', () => {
  for (const c of reference.businessCase) {
    const i = c.input
    it(`${i.extra_boxes_per_hour} boxes/h, ${i.operating_hours} h`, () => {
      const r = businessCase({
        investment: i.investment, extraBoxesPerHour: i.extra_boxes_per_hour, operatingHours: i.operating_hours,
        contributionPerBox: i.contribution_per_box, otherSavings: i.other_savings, extraOpex: i.extra_opex,
        lifetimeYears: i.lifetime_years, discountRate: i.discount_rate,
      })
      expect(r.netAnnualBenefit).toBeCloseTo(c.expected.net_annual_benefit, 6)
      expect(r.npv).toBeCloseTo(c.expected.npv, 4)
      if (c.expected.payback_years === null) expect(r.paybackYears).toBeNull()
      else expect(r.paybackYears).toBeCloseTo(c.expected.payback_years, 9)
      expect(r.cashFlows).toHaveLength(i.lifetime_years + 1)
    })
  }
})

describe('risk scoring', () => {
  it('rates every score like the Python bands', () => {
    for (const [score, rating] of Object.entries(reference.riskRating)) expect(riskRating(Number(score))).toBe(rating)
  })
  it('rejects values outside 1–5', () => {
    expect(() => riskScore(0, 3)).toThrow()
    expect(() => riskScore(3, 6)).toThrow()
    expect(riskScore(4, 5)).toBe(20)
  })
  it('agrees with every risk in the dataset', () => {
    for (const r of data.risks) {
      expect(riskScore(r.likelihood, r.impact)).toBe(r.score)
      expect(riskRating(r.score)).toBe(r.rating)
    }
  })
})

describe('case study numbers in the dataset', () => {
  it('reproduce the stored As-Is and To-Be results', () => {
    const p = data.caseStudy.params
    const elements = mouldingElementsPerHour(p.moulding.machinesAfterExpansion, p.moulding.cavities, p.moulding.cycleTimeS, p.moulding.availability, p.moulding.scrapRate)
    const stages = p.stages.map((s) => ({ key: s.key, name: s.name, designCapacity: s.designCapacity, availability: s.availability }))
    const asIs = materialFlow(elements / p.boxSize, stages, p.bufferCapacityBoxes)
    expect(asIs.throughput).toBeCloseTo(data.caseStudy.results.asIs.throughput, 9)
    expect(asIs.bottleneck).toBe('conveyor')
    const toBeStages = stages.map((s, i) => (i === 0 ? { ...s, designCapacity: p.stages[0].toBeDesignCapacity!, availability: p.stages[0].toBeAvailability! } : s))
    const toBe = materialFlow(elements / p.boxSize, toBeStages, p.bufferCapacityBoxes)
    expect(toBe.throughput).toBeCloseTo(data.caseStudy.results.toBe.throughput, 9)
    expect(toBe.bottleneck).toBe('moulding')
  })
})
