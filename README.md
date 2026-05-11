# Workforce Analytics

> **Note:** This project was developed under the policies of a regulated manufacturing organization. No proprietary code, real data, or actual system output is included in this repository. All figures shown are synthetic and generated solely for portfolio illustration purposes.

---

## Executive Summary

A full-stack internal analytics platform built to surface the true performance and training standing of a manufacturing workforce — before problems become visible. The system ingests employee task-execution records from enterprise HR systems, applies a five-stage scoring pipeline, and delivers ranked workforce profiles to Area Director and VP-level stakeholders for targeted, data-driven decisions. Prior to this system, all analytics were reactive, entirely manual, and impossible to scale.

---

## Problem

In manufacturing, workforce performance is multidimensional — training currency, task engagement, attendance, quality behavior — and it degrades quietly. At this organization that means understanding over 200 employees across more than 100 distinct on-the-job training tasks, each person cross-trained across departments with a unique mix of responsibilities and a different reporting chain. No two employees look the same, which makes any manual approach to understanding or prioritizing the workforce impossible at scale.

Four gaps drove the build:

1. **No leading indicators.** Performance and training gaps were only discovered after a visible failure — never surfaced proactively.
2. **Siloed data.** Execution records, HR data, and training completions lived across Workday, an LMS, and a batch management system with no unified analytical layer.
3. **No stratification.** Every employee was treated identically regardless of how actively — or inactively — they were engaging with their responsibilities.
4. **No people context.** There was no way to connect performance signals back to the person — their department, shift, or reporting manager — making it impossible to compare employees to each other, surface how a given supervisor's direct reports were trending, or spot correlations across shifts and departments.

The ask: build a system that understands the workforce continuously, in a form AD/VP-level stakeholders could act on without needing to understand the methodology.

---

## Challenges

- **Data sensitivity and access governance.** The analytics operate directly against individual employee performance records, attendance, error rates, and training history. Restricting this output strictly to Director-level and above required deliberate access control design from the start: role-based routing, no exposure of individual rankings to peers or line supervisors, and careful separation between the scoring data layer and the presentation layer to ensure nothing surfaced unintentionally.
- **No single source of truth.** Relevant data was spread across three separate systems with different schemas, update cadences, and levels of reliability. Building a unified, trustworthy analytical layer on top of that required significant data modeling work before any scoring could happen.
- **Making the model explainable.** The scoring methodology needed to be defensible to stakeholders who would act on it but not interrogate it — clear enough to build trust, rigorous enough to hold up to scrutiny.
- **Keeping everything dynamic.** Nothing in the system is hard-coded. Every score, rank, and tier boundary is calculated against the current distribution of real data — so as the workforce changes, the model stays balanced automatically. This makes the system self-maintaining, but it also means every design decision had to account for outputs that shift day to day rather than sitting at fixed thresholds.

---

## What's Not Displayed Here

Additional capabilities exist in the live system that aren't represented in this portfolio:

- **Comparison and org-chart views.** The application includes department and supervisor-level comparison views — a Director can pull up their org structure and see where every team and every manager's group sits in the population, with side-by-side employee breakdowns built on the same underlying scores.

- **Error-to-qualification correlation analysis.** Human error events are cross-referenced against specific OJTs to determine whether an error pattern belongs to an individual, a shared training gap across a team, or a systemic issue with the task itself — informing whether the response is coaching, retraining, or a process change.

- **Additional event stream integration.** The same pipeline has been extended to ingest other employee-level event data beyond training and qualification records, applying the same percentile ranking, recency weighting, and composite scoring logic without any structural changes to the architecture.

---

## Stack

| Layer | Technology |
|---|---|
| **Frontend** | React, TypeScript, Vite |
| **Routing** | TanStack Router (file-based) |
| **UI Components** | shadcn/ui |
| **Data Grid** | AG Grid Community v33 |
| **Charts** | AG Charts |
| **Backend** | Node.js, Express |
| **Database** | Databricks SQL Warehouse (`@databricks/sql`) |
| **Hosting** | Databricks Apps |
| **Data Sources** | Workday, Learning Management, Batch Records |

---

## Method

The scoring system is a five-item pipeline applied daily on a rolling 12-month execution window. A 15-month lookback is pulled to support decay visibility.

### Item 1 — Practice Rate Normalization

Raw practice counts are meaningless in isolation: a task performed 10 times by an employee in a 5-person pool is very different from the same count in a 200-person pool.

Each employee's task-execution count is normalized as a **share of total population activity** for that qualification, then ranked into a **percentile within the OJT population**. This gives a population-relative engagement score that is stable across OJTs of very different sizes.

Recalculated daily as the 12-month window shifts.

### Item 2 — Audit Outcome Validation *(future input)*

A structured audit intake form (built into the app) captures performance classifications for completed field audits. Once a sufficient number of audit records accumulate (100+), these outcomes are cross-tabulated against Item 1 score tiers to validate that high-flag employees actually predict performance failures — and to recalibrate thresholds where they don't.

This feedback loop is what converts a static scoring model into a statistically defensible one over time.

### Item 3 — Scoring Dimensions

Eight dimensions are computed per employee and used as inputs to the composite score. Each is calculated as a percentile rank (0–100) normalized within department × shift — so comparisons are always apples-to-apples against an employee's actual peer group, not the broader workforce.

| Dimension | Group | Definition |
|---|---|---|
| **% On-Time Training** | Training | Measures how consistently an employee completes assigned training on time relative to their peer group |
| **Training Rank** | Training | Overall training standing within the employee's department and shift |
| **Qualification Rank** | Qualification | Relative standing based on task execution activity compared to others qualified for the same tasks |
| **Qualification Depth** | Qualification | Reflects how broadly an employee is engaged across the full range of tasks they are qualified to perform |
| **Qualification Recency** | Qualification | Captures how recently an employee has been active across their qualifications, with older activity weighted lower |
| **Human Error** | Performance | Inverted error rate — a higher score means fewer errors relative to peers; normalized so higher is always better |
| **Quality Conversations** | Performance | Reflects the frequency of structured quality interactions logged for the employee within their peer group |
| **Attendance** | Performance | Attendance standing relative to the employee's department and shift |

Before surfacing to Director and VP-level stakeholders, all dimension scores are transformed to fit a normal distribution. This ensures the composite score and its tier boundaries are interpretable in plain terms — a score of 50 is the midpoint, the tails are genuinely rare — rather than being artifacts of raw percentile skew in the underlying data.

### Item 4 — Composite Score Distribution

The eight dimensions above are combined into a single weighted composite score per employee. Dimensions tied more directly to active task engagement — Qualification Rank, Qualification Recency, and Qualification Depth — carry higher weight, reflecting that how an employee is actually performing against their responsibilities is a stronger signal than training scheduling alone.

The composite score is then bucketed into five tiers. The majority of the workforce lands in the Normal band (20th–80th percentile). The tails — employees consistently outperforming or underperforming across most of their dimensions — are the primary targets for action:

![Weighted composite score distribution — 5 tiers, n=175 employees, synthetic data](./assets/score_distribution.png)

---

## Results

The platform delivered a first-of-its-kind view of workforce standing at this organization. Key capabilities:

- **Daily composite qualification rankings** across the full qualified workforce, surfaced in a purpose-built dashboard for AD/VP users — no SQL, no spreadsheets
- **Audit intake form** with structured classification outcomes (Continue / Coach & Continue / Retrain Required / Stop & Escalate), integrated directly into the scheduling workflow
- **Audit outcome tracking** with month-over-month trend visibility, ready to feed the Item 2 validation loop once audit records accumulate

The chart below shows audit outcome classifications (Continue / Coach & Continue / Retrain Required / Stop & Escalate) stacked by month. As audit volume grows, this view becomes the primary input for the Item 2 calibration loop:

![Audit outcomes by month, stacked by classification — synthetic data](./assets/audit_outcomes.png)

- **Employee Profile** surfacing percentile ranks across eight dimensions spanning three groups — Training (% On-Time Training, Training Rank), Qualification (Qualification Rank, Qualification Depth, Qualification Recency), and Performance (Attendance, Quality Conversations, Human Error) — all normalized within department × shift and benchmarked against department and global averages. This gives managers a complete picture of an employee across training, standing, and day-to-day behavior in a single view, not just their qualification score:

![Employee Profile — 8 axes across Training, Qualification, and Performance — Employee E-2847 vs Department Avg and Global Avg — synthetic data](./assets/spider_chart.png)


- **Adaptive qualification model** designed to self-calibrate: lambda auto-adjusts daily, hard cutoffs are logged and ready for per-OJT refinement once audit data validates them


The system represents the first quantitative, data-driven approach to qualification tracking and monitoring at this organization. The scoring methodology, pipeline architecture, and application design are original work.

---

*All charts in this README use synthetic data generated to illustrate system behavior. No real employee records, organizational data, or proprietary figures are represented.*
