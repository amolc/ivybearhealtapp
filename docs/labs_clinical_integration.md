# IvyBears Health App — Pathological Labs & Clinical Reports Integration

This specification defines how IvyBears ingests laboratory results and clinical reports from health systems and lab providers, normalizes them, and uses them for safety gates, personalization, and recommendations.

## Objectives
- Connect to health records securely (SMART on FHIR, Apple Health Records) to retrieve labs, diagnoses, medications, and allergies.
- Normalize labs (units, LOINC codes, reference ranges) and surface explainable insights.
- Feed rules engine (contraindications, upper limits) and recommendations (e.g., vitamin D deficiency) with trusted medical data.

## Sources & Standards
- SMART on FHIR Patient Access APIs (EHRs): `Patient`, `Observation`, `DiagnosticReport`, `Condition`, `MedicationStatement`, `AllergyIntolerance`.
- Apple Health Records (on iOS): device-mediated FHIR bundle import.
- Lab providers: Quest, LabCorp patient portals (via SMART on FHIR, where available) or Health Records.
- Payers/aggregators: some provide FHIR endpoints for claims and lab results.
- Manual import: PDF/CSV uploads with OCR + parsing; human review prompts for ambiguous items.

## Key Lab Mappings (LOINC)
- Vitamin D (25-OH): `1989-3` (preferred), alt `62292-8`.
- Vitamin B12: `2132-9`.
- Ferritin: `2276-4`.
- Hemoglobin A1c: `4548-4`.
- Thyroid (TSH): `3016-3`.
- Lipid Panel:
  - Total Cholesterol: `2093-3`
  - LDL Cholesterol: `13457-7`
  - HDL Cholesterol: `2085-9`
  - Triglycerides: `2571-8`

## Normalization & Interpretation
- Units: convert to canonical (e.g., Vitamin D ng/mL, ferritin ng/mL). Store raw and normalized values.
- Reference ranges: prefer provider-supplied ranges; maintain internal ranges for consistency and flagging.
- Flags: `low`, `normal`, `high`, `critical` per lab; store provenance and `effectiveDateTime` for recency.
- Confidence: source confidence (EHR > Health Records > manual OCR) informs UI badges and rule strictness.

## Data Model Additions
- `LabObservation`:
  - `id`, `userId`, `loinc`, `displayName`, `valueRaw`, `unitRaw`, `valueNormalized`, `unitNormalized`, `referenceRange`, `flag`, `source`, `effectiveDateTime`, `reportId?`.
- `DiagnosticReport`:
  - `id`, `userId`, `reportType`, `issued`, `conclusion`, `attachments[]` (PDF/images), `source`.
- `Condition`:
  - `id`, `userId`, `code` (SNOMED/ICD), `display`, `clinicalStatus`, `verificationStatus`, `onsetDateTime`.
- `MedicationStatement`:
  - `id`, `userId`, `medCode` (RxNorm), `display`, `status`, `effectivePeriod`, `dosageText`.
- `AllergyIntolerance`:
  - `id`, `userId`, `substance`, `reaction`, `severity`, `verificationStatus`.
- Feature Store augmentations:
  - `vitaminDLast`, `vitaminDFlag`, `b12Last`, `ferritinLast`, `lipidsLatest { ldl, hdl, trig, total }`, `a1cLast`, `tshLast`.

## Consent & Privacy
- Granular scopes by resource type; show which providers are connected.
- Encrypt at rest; retain minimal structured data; allow export/delete.
- On-device parsing for Apple Health Records where possible; sync structured results only.

## Backend APIs
- `POST /connections/fhir/connect` → begin SMART on FHIR OAuth; select scopes/providers.
- `POST /records/sync` → pull `Observation`, `DiagnosticReport`, `Condition`, `MedicationStatement`, `AllergyIntolerance`.
- `GET /labs/latest` → normalized latest labs for key panels.
- `POST /labs/import` → upload PDF/CSV; returns parsed observations with confidence.
- `GET /reports` → list diagnostic reports and attachments.

## Rules Engine Integration
- Safety gates:
  - Suppress vitamin recommendations if lab shows `high` or `critical` (e.g., Vitamin D high → block D gummies).
  - Interactions: medications/allergies/conditions inform contraindications.
- Overrides:
  - If `vitaminDLast` is `low`, elevate D product ranking and surface rationale.
  - Ferritin `low` may trigger coaching to consult clinician; do not recommend iron unless clinician-guided.
- Recency logic:
  - Labs older than 12 months down-weight; show “out-of-date” badge.

## UI Surfaces
- Screen 9 (Profile Edit & Health Records):
  - Labs panel: latest key labs with flags and dates; view details → history chart.
  - Reports panel: diagnostic reports list with previews and attachments.
  - Connections: manage EHR/Health Records; resync; view scopes.
- Screen 8 (Profile View):
  - Quick lab badges: "Vitamin D low (last 2m)" with tap-through.
- Vitamin Status & Recommends:
  - Use lab-informed statuses and display rationales on product cards.

## Analytics
- `health_connect_granted` { provider, scopes }
- `health_sync_completed` { observationsCount, reportsCount }
- `lab_normalized` { loinc, flag, source }
- `recommends_safety_blocked` { reason, loinc? }
- `lab_view_details`, `report_open_attachment`

## Edge Cases
- Multiple lab entries same day → choose most recent; keep history.
- Different units across providers → normalize and show original in details.
- Missing reference ranges → fallback internal ranges with caution badge.
- Non-standard LOINC or textual reports → manual review prompt.

## Definition of Done
- SMART on FHIR connection flow implemented; Apple Health Records import supported on iOS.
- Observations mapped for key labs with LOINC normalization and unit conversion.
- Diagnostic reports listing with attachment preview; conditions/medications/allergies ingested.
- Rules engine consumes labs for safety gates and recommendation overrides with explainable UI.
- Analytics instrumented; privacy controls available.

## Open Questions
- Which EHR providers to prioritize (Epic/Cerner/Allscripts/InterSystems)?
- Region-specific lab codes/ranges to include?
- Clinician review policy for iron/thyroid-sensitive recommendations?