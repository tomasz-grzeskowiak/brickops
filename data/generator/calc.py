"""Shared calculation rules for BrickOps.

These functions are the reference implementation for every number that appears
in the web app, the Excel workbook, the PowerPoint deck and the Power BI model.
The TypeScript version lives in web/src/lib/flow.ts and web/src/lib/businessCase.ts
and is tested against the same reference values.

All models are simplified, educational decision-support models. They are not
validated engineering or investment tools.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# --------------------------------------------------------------------------
# Risk scoring (5 x 5 matrix)
# --------------------------------------------------------------------------

RISK_BANDS = [  # (min score, rating)
    (20, "Critical"),
    (12, "High"),
    (5, "Medium"),
    (1, "Low"),
]


def risk_score(likelihood: int, impact: int) -> int:
    if not (1 <= likelihood <= 5 and 1 <= impact <= 5):
        raise ValueError("likelihood and impact must be between 1 and 5")
    return likelihood * impact


def risk_rating(score: int) -> str:
    for minimum, rating in RISK_BANDS:
        if score >= minimum:
            return rating
    raise ValueError("score must be >= 1")


# --------------------------------------------------------------------------
# Moulding and material flow (Level 1 analytical capacity model)
# --------------------------------------------------------------------------


def moulding_elements_per_hour(machines: int, cavities: int, cycle_time_s: float,
                               availability: float, scrap_rate: float) -> float:
    """Good elements per hour produced by a group of identical moulding machines."""
    if cycle_time_s <= 0:
        raise ValueError("cycle time must be positive")
    shots_per_hour = 3600.0 / cycle_time_s
    return machines * cavities * shots_per_hour * availability * (1.0 - scrap_rate)


@dataclass
class Stage:
    key: str
    name: str
    design_capacity: float  # boxes per hour
    availability: float  # 0..1

    @property
    def effective_capacity(self) -> float:
        return self.design_capacity * self.availability


@dataclass
class FlowResult:
    input_rate: float  # boxes/h offered by moulding
    throughput: float  # boxes/h leaving the system
    bottleneck: str  # stage key that limits throughput ("moulding" if none)
    shortfall: float  # boxes/h that cannot be transported (>= 0)
    buffer_fill_hours: float | None  # hours until the buffer is full, None if no shortfall
    utilisation: dict[str, float] = field(default_factory=dict)


def material_flow(input_rate: float, stages: list[Stage], buffer_capacity: float) -> FlowResult:
    """Serial flow line: throughput is limited by the smallest effective capacity.

    The buffer between moulding and transport absorbs a shortfall for a limited
    time. When it is full, moulding machines are blocked (they cannot unload).
    """
    throughput = input_rate
    bottleneck = "moulding"
    for stage in stages:
        if stage.effective_capacity < throughput:
            throughput = stage.effective_capacity
            bottleneck = stage.key
    shortfall = max(0.0, input_rate - throughput)
    fill = buffer_capacity / shortfall if shortfall > 0 else None
    utilisation = {
        s.key: (throughput / s.effective_capacity if s.effective_capacity > 0 else 0.0)
        for s in stages
    }
    return FlowResult(input_rate, throughput, bottleneck, shortfall, fill, utilisation)


# --------------------------------------------------------------------------
# Investment business case
# --------------------------------------------------------------------------


@dataclass
class BusinessCaseInput:
    investment: float  # EUR, paid in year 0
    extra_boxes_per_hour: float  # throughput recovered by the investment
    operating_hours: float  # per year
    contribution_per_box: float  # EUR
    other_savings: float  # EUR per year (e.g. avoided manual transport)
    extra_opex: float  # EUR per year (maintenance, energy)
    lifetime_years: int
    discount_rate: float  # e.g. 0.08


@dataclass
class BusinessCaseResult:
    extra_boxes_per_year: float
    extra_contribution: float
    net_annual_benefit: float
    payback_years: float | None  # None when the net benefit is not positive
    roi: float | None  # over lifetime, undiscounted
    npv: float


def business_case(i: BusinessCaseInput) -> BusinessCaseResult:
    extra_boxes = i.extra_boxes_per_hour * i.operating_hours
    contribution = extra_boxes * i.contribution_per_box
    net = contribution + i.other_savings - i.extra_opex
    payback = i.investment / net if net > 0 else None
    roi = (net * i.lifetime_years - i.investment) / i.investment if i.investment > 0 else None
    npv = -i.investment + sum(net / (1 + i.discount_rate) ** t for t in range(1, i.lifetime_years + 1))
    return BusinessCaseResult(extra_boxes, contribution, net, payback, roi, npv)
