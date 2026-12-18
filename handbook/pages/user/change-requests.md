# Raise a change request

## When you need one

Raise a change request when the approved scope, budget or resources change, or when the schedule moves by more than 5 working days.

## Steps

1. Write a title that says what changes, such as *Extend installation window by 3 weeks due to late conveyor modules*.
2. Choose the type: schedule, budget, scope, technical, resource or requirement change.
3. State the cost impact in euros and the schedule impact in days. Enter 0 if there is none.
4. Explain what happens if the request is approved and what happens if it is rejected.
5. Set the status to *Submitted*. The approval lead time starts on this date.

## Who approves it

Both limits must hold. A change that is cheap but slow goes to the higher level.

| Cost impact | Schedule impact | Approver |
| --- | --- | --- |
| Under €25,000 | Under 10 days | Project manager |
| Under €100,000 | Under 30 days | Sponsor |
| €100,000 or more | or 30 days or more | Steering committee |

A change outside the scope of the business case always goes to the steering committee.

!!! example "CR-001"
    CR-001 costs €65,000 and adds 21 days, so it is at sponsor level. PRJ-001 is a strategic project, and its sponsor takes the decision at the steering committee.

## Follow the status

```mermaid
flowchart LR
    D[Draft] --> S[Submitted]
    S --> U[Under Review]
    U --> A[Approved]
    U --> R[Rejected]
    U --> B[Returned for Revision]
    B --> S
    A --> I[Implemented]
```

You can also withdraw a request that is no longer needed.

After approval, update the forecast and the plan in the same week. Until you do, the project's health is calculated from the old figures.
