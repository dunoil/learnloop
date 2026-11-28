# LearnLoop: Proposal

**Team 343 | 10Alytics Global Hackathon 2026 | Track: Education | SDG 12: Responsible Consumption and Production**

## Problem

Schools in Sub-Saharan Africa, with a focus on Nigeria and Ghana, face a persistent mismatch between learning resources and learning needs. Textbooks, devices, and printed materials are limited, and they are not always where they are needed most. Some classrooms hold resources that sit unused, while others go without. School leaders often lack a shared, up to date view of what exists, what is being used, and what is missing, so purchasing, sharing, and reuse decisions are made without evidence.

The problem is not only scarcity. It is also waste and misallocation: buying duplicates of what is already available, letting usable materials sit idle, and replacing items that could be repaired or shared. For schools with tight budgets, each wasted purchase is learning time lost for students.

## Evidence

All figures cited in this proposal come from `data/SOURCES.md`, which lists each source, its origin, its licence, and the date it was accessed.

TODO: Add the evidence figures here once the data track has collected and verified them. Each figure must cite its source file and the exact value in `data/SOURCES.md`. No figure is stated here until it is verified.

Planned evidence to collect:

- Resource availability and shortage in schools in Nigeria and Ghana.
- Textbook and device sharing, reuse, and loss rates where published data exists.
- Cost and budget pressure on school resource purchasing where published data exists.
- Any gaps in the published data, stated plainly where no reliable figure exists.

## Solution

LearnLoop is an AI learning resource optimizer. It gives a school a clear answer to three questions: what do we have, what do we need, and what should we do next.

The product has three parts:

1. **Data intake:** a simple way to record resources by type, subject, class, location, condition, and use.
2. **Model:** an analysis that estimates demand, flags surplus and shortage, and ranks reuse, sharing, repair, and purchase actions.
3. **Dashboard:** a plain language view for school leaders showing gaps, surplus, and recommended next steps.

LearnLoop does not ask schools to buy new systems or hardware. It works with the records they already keep, and it prioritises using what exists before recommending any purchase.

## How LearnLoop works

TODO: Fill in the end to end flow once the data, model, and dashboard tracks have agreed the data schema.

Planned flow:

1. A school records its resources and recent use.
2. The data is cleaned and standardised into the shared schema in `data/processed/`.
3. The model estimates demand per subject and class, and compares it with available stock.
4. The dashboard shows surplus, shortage, and recommended actions, with the underlying numbers visible for checking.
5. The school acts on the recommendations, updates the records, and the picture improves over time.

## Model approach

TODO: Fill in once the model track has chosen the approach and run the first evaluation.

Planned content for this section:

- Problem framing: what the model predicts or ranks, and what counts as a correct output.
- Features: the inputs used, and why each one is included.
- Model type: the algorithm or approach chosen, and the reason for choosing it.
- Training and evaluation: how the data is split, which metric is used, and what baseline it is compared with.
- Limits: what the model cannot do, and where human judgement stays in charge.

No metrics are reported in this proposal until they are measured from a real training run and recorded in `model/`.

## Dashboard

TODO: Fill in once the dashboard track has built the first version.

Planned content for this section:

- Who uses the dashboard, and what decision each view supports.
- The main views: overview, surplus and shortage, recommendations, and school level detail.
- How the dashboard loads data from `app/data/`, and how often that data is refreshed.
- Accessibility and low bandwidth notes, including that the dashboard must work as a static site with no paid service.

## Impact method

Impact is measured as described in `IMPACT.md`. In short: we measure changes in resource use that can be traced to LearnLoop recommendations, using the formulas in `IMPACT.md` once the model exists. We report evidence and estimates separately, and we state every assumption in plain language.

TODO: Add the headline impact figures here once they are calculated from real model outputs using the method in `IMPACT.md`. No impact figure is stated until it is calculated.

## Scalability

TODO: Fill in once the data schema and dashboard are built.

Planned points:

- How a new school onboards, and what data it needs to start.
- How the same approach extends from one school to a district, and from Nigeria and Ghana to other countries in Sub-Saharan Africa.
- What stays free: the dashboard is a static site, the model runs on open tooling, and no paid service is required to run the core product.
- What would need to change for a larger deployment, stated honestly.

## Risks and limits

- **Data quality:** school records may be incomplete or out of date. LearnLoop must show data gaps clearly rather than hide them behind a confident output.
- **Data availability:** published figures for the region may be sparse or dated. Where no reliable figure exists, we say so instead of inventing one.
- **Model limits:** a model trained on limited data will make mistakes. Recommendations are advisory, and school leaders keep the final decision.
- **Adoption:** a dashboard only helps if staff use it. The design must stay simple enough to use with limited time and limited connectivity.
- **Scope:** LearnLoop optimises the resources a school already has. It does not fix funding gaps, and it does not replace the need for investment in schools.

## Team

Team 343, 10Alytics Global Hackathon 2026.

TODO: Add team member names, roles, and responsibilities once confirmed.
