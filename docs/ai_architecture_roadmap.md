# IvyBears Health App — AI Architecture Roadmap

This roadmap outlines the AI and data architecture to power personalization, recommendations, coaching, and monitoring while maintaining strong safety and privacy.

## Objectives
- Deliver trustworthy, explainable recommendations and coaching that improve adherence and outcomes.
- Centralize rules (safety/upper limits/interactions) and features for consistent decisions across screens.
- Maintain privacy and consent, with options for on-device inference and federated learning.

## System Overview (Components)
- Feature Store: normalized signals for models and rules (e.g., dvPercent, adherence, sleep_efficiency, connected_scopes).
- Rules Engine: DV tables, upper limits, contraindications, age/pregnancy gates; reusable across Recommends, Scan Result, Regimen Builder.
- Recommendation Service: maps deficiencies and goals to IvyBears products; ranks with safety gates and data confidence.
- Reminder Optimizer: reinforcement learning to adapt notification timing for better on-time rates.
- Recovery Readiness Scorer: combines sleep quality, HRV, resting HR, stress to suggest lighter vs push days.
- Plateau Detector: detects stalled progress and proposes regimen/habit adjustments.
- Coaching Service: conversational assistant with curated knowledge base (RAG) and product facts, explains rationale and next actions.
- Integration Adapters: Apple Health, Google Fit, SMART on FHIR; handle scopes, sync cadence, and data normalization.
- Analytics & Telemetry: event pipeline (onboarding, adherence, safety, recommendations, engagement) with consent-aware tracking.
- Model Serving: hybrid (cloud + on-device) for low-latency scoring and better privacy.

## Data Sources
- App: onboarding answers, goals, regimen, adherence, side-effect logs.
- Health: Apple Health/Google Fit (steps, workouts, sleep, weight, heart rate).
- Medical: FHIR labs (Vitamin D, B12, ferritin, etc.), conditions, meds, allergies.
- Commerce: product catalog metadata and purchase funnels.

## Feature Store (Initial Schema)
- Identity: `userId`, `updatedAt`.
- Vitamins: `{ name, dvPercent, source(regimen|diet), date }` aggregated daily/weekly.
- Adherence: `doseTakenRate`, `missedDoseCount`, `onTimeRate`, `reminderOpenRate`, `snoozeRate`.
- Lifestyle: `waterPerDay`, `sugarPerDay`, `exerciseMinutesWeek`, `sleepHoursAvg`, `sleepEfficiency`.
- Health: `restingHr`, `hrv`, `weightTrend`, `stepsPerDay`.
- Integrations: `connectedScopes[]`, `lastSyncAt`, `dataQualityScore`.
- Labs: `vitaminDLast`, `b12Last`, `ferritinLast` (optional if present).
- Goals: `deltaWeightKg`, `deltaSleepHours`, `deltaStepsPerDay` per horizon (3m/6m).

## Rules Engine
- DV reference + Upper Limits per vitamin.
- Contraindications and interactions with conditions/meds/allergies.
- Age/pregnancy filters; lab-based overrides (suppress recommendations if high).
- Centralized service/API used by Recommendation and Scan Result flows.

## Personalization Models (V1)
- Deficiency Detection: time-windowed DV% below target (7–14 days) per vitamin.
- Recommendation Ranking: gradient scoring of (deficiency magnitude + goal relevance + lifestyle fit + data confidence).
- Reminder Optimization: multi-armed bandit to adapt notification times for higher `onTimeRate`.
- Recovery Readiness: composite score of sleep quality, HRV, resting HR, stress.
- Plateau Detection: trend analysis to flag stagnation and propose tweaks.

## Coaching (RAG)
- Curated, versioned health knowledge base; cite sources.
- Product facts and regimen guidance surfaced via conversational UI with explainability.
- Guardrails: avoid generic web responses; prefer vetted content.

## Privacy & Security
- Consent management for analytics and health connections; granular scopes.
- Encryption at rest; minimal data retention; user export/delete controls.
- Federated learning and differential privacy (where applicable) for global models.
- On-device inference for sensitive scoring tasks when feasible.

## Evaluation & KPIs
- Adherence: `doseTakenRate`, `onTimeRate`, `missedDoseCount`.
- Outcomes: `delta_weight_3m/6m`, `sleep_hours_delta`, `steps_per_day_delta`.
- Safety: `over_dv_alert_shown/resolved`, `recommendation_safety_blocked`.
- Engagement: `recommends_add_to_regimen`, `vitamin_status_view_rate`, `progress_view_rate`, `tip_apply`.
- Data Quality: `connected_scopes_count`, `last_sync_at`, `data_quality_score`.

## Roadmap (10 Weeks)
- Week 1–2: Feature store scaffolding; DV/UL tables; rules engine stub.
- Week 2–4: Deficiency detection and recommendation ranking (v1) with explainability.
- Week 3–5: Coaching MVP with curated knowledge base; analytics instrumentation.
- Week 5–7: Reminder optimizer (bandits), adherence overlays on charts; micro-challenges.
- Week 7–10: Labs normalizer (FHIR), recovery readiness score, plateau detection; A/B tests for ranking weights.

## APIs (Example)
- `GET /features/:userId` → current normalized features.
- `POST /recommendations` → inputs: goals + recent features; outputs: ranked products + rationale.
- `POST /rules/check` → product + user flags → safety results.
- `POST /coach/query` → question + context → cited answer.

## Risks & Mitigations
- Stale data → freshness checks; reconnect prompts; show confidence badges.
- Over-personalization → explainability and user control; easy opt-out.
- Safety gaps → centralized rules and clinical review; telemetry on blocks.

## Dependencies
- Product catalog metadata (supplements, benefits, contraindications).
- DV reference table; interaction rules.
- Analytics and event pipeline; consent UX.

## Implementation Notes
- Keep services modular; prefer typed contracts and versioned schemas.
- Start simple; iterate with A/B tests and cohort reviews.
- Document model changes and evaluation results for governance.