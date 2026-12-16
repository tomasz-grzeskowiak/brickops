# Process maps

Three processes, each mapped As-Is and To-Be. The material flow map explains the PRJ-001 business problem.
The two administrative maps show where Excel, SharePoint, Power Automate and Power BI remove manual work.
Diagrams use Mermaid, which renders on GitHub.

## 1. Weekly status reporting

### As-Is

```mermaid
flowchart LR
    A[PM copies last week's<br/>PowerPoint] --> B[PM collects costs<br/>from finance by e-mail]
    B --> C[PM updates milestones<br/>from own Excel plan]
    C --> D[PM types risks<br/>from memory / notes]
    D --> E[PM e-mails deck<br/>to PMO]
    E --> F[PMO merges 18 decks<br/>into one portfolio deck]
    F --> G[Portfolio review]
    style F fill:#FEE2E2,stroke:#DC2626
```

Pain points:

* about 2–3 hours per project manager per week and a full day for the PMO;
* every project uses its own status colours;
* numbers in the portfolio deck cannot be traced back to a source;
* risks and actions live in e-mails and personal notes.

### To-Be

```mermaid
flowchart LR
    A[(SharePoint lists:<br/>risks, issues, actions, CRs)] --> D
    B[(Cost export<br/>from finance)] --> D
    C[(Milestone plan)] --> D
    D[Power Query model<br/>Excel / Power BI] --> E[Status calculated<br/>by rule]
    E --> F[PM writes the 3–5 sentence<br/>summary only]
    F --> G[Report saved to<br/>PMO library with metadata]
    G --> H[Power Automate:<br/>reminder + PMO notification]
    E --> I[Portfolio dashboard<br/>exceptions only]
    I --> J[Portfolio review]
    style E fill:#FEF3C7,stroke:#D97706
```

Result: one data source and one status rule.
The project manager spends their time on the commentary and the decision needed, not on copying numbers.

## 2. Change request approval

### As-Is

```mermaid
flowchart TB
    A[Need for change found] --> B[PM writes e-mail<br/>to sponsor]
    B --> C{Sponsor<br/>replies?}
    C -- no answer --> D[Reminder e-mails]
    D --> C
    C -- yes --> E[PM updates own<br/>budget file]
    E --> F[Change not visible<br/>in portfolio report]
    style F fill:#FEE2E2,stroke:#DC2626
```

### To-Be

```mermaid
flowchart TB
    A[Need for change found] --> B[CR form in Power Apps<br/>impact on cost, time, scope]
    B --> C[SharePoint list:<br/>status = Submitted]
    C --> D{Approval route<br/>by impact}
    D -- "< €25k, < 10 d" --> E[Project manager]
    D -- "< €100k or < 30 d" --> F[Sponsor approval<br/>in Teams / Outlook]
    D -- larger --> G[Steering committee<br/>agenda item]
    E & F & G --> H[Decision recorded<br/>date, approver, rationale]
    H --> I[Forecast and plan updated;<br/>CR visible in dashboard]
```

## 3. Material flow, Moulding Hall 2 (PRJ-001)

### As-Is after moulding expansion (44 machines)

```mermaid
flowchart LR
    M[Moulding<br/>44 machines<br/>119.6 boxes/h] --> C[Conveyor<br/>110 × 95% =<br/>104.5 boxes/h]
    C --> S[Sorting<br/>141.0 boxes/h]
    S --> B[Buffer & packaging<br/>153.6 boxes/h]
    M -. "15.1 boxes/h cannot leave;<br/>120-box buffer full after 7.9 h" .-> X[Machines blocked]
    style C fill:#FEE2E2,stroke:#DC2626,stroke-width:2px
    style X fill:#FEE2E2,stroke:#DC2626
```

### To-Be with the 160 boxes/h conveyor loop

```mermaid
flowchart LR
    M[Moulding<br/>44 machines<br/>119.6 boxes/h] --> C[New conveyor loop<br/>160 × 97% =<br/>155.2 boxes/h]
    C --> Z[Accumulation zone<br/>20 boxes, CR-002]
    Z --> S[Sorting<br/>141.0 boxes/h]
    S --> B[Buffer & packaging<br/>153.6 boxes/h]
    style C fill:#DCFCE7,stroke:#16A34A,stroke-width:2px
```

Throughput rises from 104.5 to 119.6 boxes/h (+14.5%). Moulding becomes the limiting stage again, which is intended.
This is a simplified steady-state capacity model with no variability. Assumptions are in the Excel workbook (Material Flow sheet) and the deck appendix.

*Fictional organisation and figures. BrickOps is not affiliated with or endorsed by the LEGO Group.*
