# IvyBears Health App — Onboarding & Personalization Userflow

This doc outlines a motivating onboarding that captures essentials (age/sex), lifestyle, goals (3–6 months), and optional medical/health data to initialize a safe, personalized regimen.

## Goals
- Fast, friendly onboarding that builds trust and value in minutes.
- Collect just enough signal to recommend an initial regimen and tracking plan.
- Offer optional deep data (medical records, Apple Health/Google Fit) for richer insights.

## Flow Overview
1) Welcome & Value
- Short pitch: benefits, privacy-first, skip anytime.
2) Consent & Privacy
- Explain data use; toggles: analytics, health linking. Link to Terms/Privacy.
3) Profile Basics
- Required: age, sex at birth. Optional: height, weight.
4) Lifestyle Questions
- Diet: typical pattern (omnivore/vegetarian/vegan), sugar intake, hydration.
- Exercise: days/week, intensity, minutes/session.
- Sleep: avg hours, quality rating.
- Stress: perceived level, coping habits.
- Substances: smoking (Y/N), alcohol frequency.
5) Medical Background (optional)
- Known conditions (checkboxes), allergies, meds/supplements.
6) Goals (3 and 6 months)
- Select primary goals: lose weight, gain weight, improve hair/nails/skin, energy focus, immunity support.
- Secondary interests: focus/mood, cardio/overall fitness, digestive health.
- Target metrics: weight change (kg), steps/day, sleep hours, weekly exercise mins.
7) Health Data Connections (optional)
- Apple Health / Google Fit permissions: steps, workouts, sleep, weight, heart rate (read-only).
8) Medical Records Upload (optional)
- Upload PDFs/images or connect via SMART on FHIR for structured data.
9) Initial Plan
- Show recommended regimen, rationale, and safety notes; allow edits.
10) Reminders & Scheduling
- Pick notification times; frequency (daily/weekly); enable reminders.
11) Summary & Start
- Recap settings; start tracking; easy path to edit later.

## Questionnaire (Condensed)
- Age (years), Sex at birth (male/female/other).
- Height (cm), Weight (kg) [optional for BMI context].
- Diet: type; sugary snacks per day (0–5+); water glasses/day (0–10).
- Exercise: days/week (0–7); intensity (low/med/high); minutes/session.
- Sleep: hours/night (3–10); quality (1–5).
- Stress: level (1–5); coping (none/basic/regular).
- Smoking (Y/N); Alcohol frequency (none/weekly/daily).
- Conditions: select list (e.g., cardiology, endocrine, dermatology).
- Allergies; Current meds/supplements (free text).
- Goals 3m: primary; metrics.
- Goals 6m: primary; metrics.

## Scoring & Personalization
- Lifestyle score (0–100) from hydration, sleep, exercise, stress, substances.
- Goal weight deltas inform calorie guidance and regimen emphasis (e.g., energy vs recovery).
- Safety gates: conflicts with conditions/allergies → warnings and alternative suggestions.
- Example weighting: sleep 25%, exercise 25%, hydration 15%, stress 20%, substances 15.
- Personalization rules:
  - Low sleep → prioritize magnesium/Vit‑B consideration and sleep hygiene tips.
  - High stress → recommend zinc/Vit‑C support with stress-management content.
  - Vegan/vegetarian → flag B12/iron/check DV; suggest appropriate sources.

## Initial Regimen Logic
- Base recommendations from goals + lifestyle score.
- Cap total intake below upper limits; respect interactions and user conditions.
- Provide rationale per item; allow user to remove/adjust dosage/schedule.
- Include non-supplement actions: hydration target, steps/day, sleep routine.

## Health Integrations
- Apple Health (iOS): read steps, workouts, sleep, weight, heart rate.
- Google Fit (Android): read steps, activity, sleep, weight.
- Permission prompts explain read-only use and how it powers insights.
- Sync cadence: daily with user override; background-friendly.

## Medical Records
- Upload PDFs/images with OCR for key terms (optional).
- SMART on FHIR: connect to provider portal to fetch labs/problems/meds (with consent).
- Store only minimally necessary structured data; allow easy disconnect/delete.

## Data Model Additions
- UserProfile: age, sexAtBirth, heightCm?, weightKg?.
- Lifestyle: dietType, sugarPerDay, waterPerDay, exerciseDays, exerciseMinutes, intensity, sleepHours, sleepQuality, stressLevel, coping, smoking, alcohol.
- HealthBackground: conditions[], allergies[], medsText.
- Goals: [{ horizon: "3m"|"6m", primary, metrics:{ weightDeltaKg?, stepsPerDay?, sleepHours? } }].
- Consents: analyticsEnabled, healthLinkEnabled.
- HealthLink: provider (AppleHealth|GoogleFit|FHIR), scopes[], connectedAt.
- OnboardingStatus: currentStep, completed, lastUpdated.

## Analytics
- `onboarding_start`, `onboarding_step_view`, `onboarding_skip`, `onboarding_complete`.
- `consent_enabled`, `health_link_connected`, `medical_upload_added`.
- `regimen_init_view`, `reminder_set`.

## Definition of Done
- Clear value/consent; accessible forms; skip/continue anytime.
- Safe recommendations with conflict checks and rationale.
- Health links and uploads optional; easy disconnect; privacy-first storage.
- Telemetry implemented for all key steps; performance smooth.

## UX Notes
- Progress indicator (1/11); celebratory finish.
- Microcopy: empathetic, empowering; highlight control and privacy.
- Review screen allows quick edits before starting.

## Edge Cases & Privacy
- Low trust: allow full skip; still show value.
- No data: degrade gracefully; suggest manual logs.
- Data retention: explain, allow export/delete; encrypted at rest.

## Next Steps
- Finalize question list with clinical review.
- Implement stepper UI and analytics.
- Wire Apple Health/Google Fit permissions; test flows.
- Prototype scoring and regimen rules; run with sample users.