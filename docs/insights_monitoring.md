# IvyBears Health App — Insights & Monitoring Reference

This document defines the signals we should monitor, how they feed insights, and which screens should surface them. It aligns with Screens 8 (Profile View) and 9 (Profile Edit & Health Records), plus Progress and Vitamin Status.

## Core Signal Groups
- Health Signals: vitamin trends (DV%), days below DV, days over UL, intake mix (Regimen vs diet), weight trend, sleep hours/efficiency, steps/active minutes, resting heart rate & HRV (if available).
- Adherence & Outcomes: dose taken rate, missed dose count, on-time rate, reminder effectiveness (open/snooze/time-to-action), goal deltas (weight/sleep/steps at 3m/6m).
- Lifestyle & Behavior: hydration (water glasses/day), sugar snacks/day, meal log frequency, stress/mood check-ins.
- Safety & Risk: interaction risk with conditions/meds, over-DV alerts/resolutions, side-effect logs, allergy flags.
- Integrations & Data Quality: connected scopes (Apple Health/Google Fit/FHIR), last sync timestamps, coverage score, labs presence (Vit D, B12, ferritin when available).
- Engagement & UX: scanner usage rate, vitamin status view rate, progress view rate, tip view/apply, commerce funnel (buy click, checkout start/success).
- Derived Indicators: recovery readiness (sleep + HRV + resting HR), deficiency risk (diet type + labs + intake), plateau detection for goals.

## Screen Placement
- Screen 8 — Profile View
  - Quick Health Summary: DV compliance snapshot (e.g., Biotin/Zinc/Vit‑C), trend arrows.
  - Lifestyle Panel: hydration, sleep avg, steps/week, stress check-ins.
  - Integrations Status: connected scopes, last sync, data quality badge.
  - Safety Notices: over-DV and interaction flags (if present) with link to details.
  - Actions: connect health apps, upload medical records, edit profile.
- Screen 9 — Profile Edit & Health Records
  - Health Flags: conditions, allergies, meds/supplements (structured + free text).
  - Medical Records: upload status, connected providers (SMART on FHIR), recent labs summary.
  - Side Effects: log + severity; link to regimen adjustments.
  - Permissions: health data scopes (read-only explanation), revoke/refresh.
  - Actions: save, disconnect integrations, export summary.
- Progress & Vitamin Status
  - Trends Charts: adherence overlay; DV %, days below/over DV.
  - Outcomes Panels: goals deltas (weight/sleep/steps); tips for course correction.

## Suggested Metrics (Fields)
- VitaminLevel: `dvPercent`, `source` (regimen|diet), `date`, `amount`.
- Adherence: `doseTakenRate`, `missedDoseCount`, `onTimeRate`, `reminderOpenRate`, `snoozeRate`.
- Lifestyle: `waterPerDay`, `sugarPerDay`, `exerciseMinutesWeek`, `sleepHoursAvg`, `sleepEfficiency`.
- Health: `restingHr`, `hrv`, `weightTrend`, `bodyFatPercent?`.
- Safety: `interactionRiskDetected` (boolean), `overDvAlertsCount`, `sideEffectReports[]`.
- Integration: `connectedScopes[]`, `lastSyncAt`, `dataQualityScore` (0–100).
- Labs: `vitaminDLast`, `b12Last`, `ferritinLast` (optional, if present).
- Goals: `deltaWeightKg`, `deltaSleepHours`, `deltaStepsPerDay` (per horizon).
- Engagement: `scannerUsageRate`, `statusViewRate`, `progressViewRate`, `tipApplyCount`.

## Suggested Events (Analytics)
- `dose_taken`, `dose_missed`, `reminder_open`, `reminder_snooze`.
- `over_dv_alert_shown`, `over_dv_resolved`, `interaction_risk_detected`.
- `tip_view`, `tip_apply`, `scanner_use`, `vitamin_status_view`, `progress_view`.
- `health_link_connected`, `health_link_revoked`, `medical_upload_added`.
- `goal_progress_view`, `regimen_adjusted`, `checkout_start`, `checkout_success`.

## Data Quality & Privacy
- Data freshness indicators per integration; prompt reconnect when stale.
- Read-only health permissions; scoped access; explain benefits clearly.
- Local encryption at rest; user controls for export/delete.

## UI Guidance
- Keep Profile View scannable: 3–4 tiles with clear labels and trend arrows.
- Use badges for risk states; tap-through to detailed rationales.
- Show “last sync” and scope icons to build trust.
- Offer contextual tips (hydrate, sleep routine, stress relief) based on signals.

## Engineering Checklist
- Instrument events listed above with consistent naming.
- Define DV reference table and upper limits; centralize interaction rules.
- Build data freshness service and quality score.
- Render charts with adherence overlays and goal trend lines.

## Open Questions
- Which labs to prioritize for v1 (e.g., Vit D, B12, ferritin)?
- How to weight recovery readiness components per user (sports vs general wellness)?
- Where to surface plateau detection nudges (Progress vs Regimen Builder)?