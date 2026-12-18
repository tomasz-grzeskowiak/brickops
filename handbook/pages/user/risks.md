# Record and score a risk

A risk is something that may happen. If it has already happened, record an issue and link the risk to it.

## Record the risk

1. Write a short title that names the event, such as *Conveyor module delivery delayed by supplier*.
2. Describe the cause and the consequence separately. The cause tells you what to prevent, the consequence tells you what it costs.
3. Set likelihood and impact from 1 to 5.
4. Name one owner. A risk with two owners has none.
5. Write the mitigation as something that will be done, and set a review date.

You can try the form on the [Governance page](https://tomasz-grzeskowiak.github.io/brickops/governance) of the case study website. Nothing you enter there is saved.

## Read the score

Score = likelihood × impact.

{{ risk_matrix }}

## What happens next

| Rating | What to do |
| --- | --- |
| Low, Medium | Keep it in the register and review it on the review date |
| High | It appears in the list of open high and critical risks in the Power BI report |
| Critical | Tell the sponsor within two working days. The project becomes *At Risk* unless its health is already worse |

## Keep it up to date

- Only the risk owner lowers a score.
- A risk counts as open while its status is Open or Mitigating.
- Close a risk when it can no longer happen. Do not delete it, because the register is also the history of the project.
- When a risk becomes real, raise an issue. PRJ-001 did this with RSK-001 and ISS-001, as the [case study](../prj-001/case-study.md) describes.
