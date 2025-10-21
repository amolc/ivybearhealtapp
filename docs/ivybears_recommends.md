# IvyBears Health App — "IvyBear Recommends" Specification

This document defines how the app recommends IvyBears products based on monitored signals and user goals, with safety gates, transparent rationale, and actionable scheduling.

## Objectives
- Suggest relevant IvyBears products to address deficiencies or goals (3m/6m).
- Ensure recommendations are safe, personalized, and explain the “why”.
- Integrate smoothly with Vitamin Status, Scan Result, Actions Hub, and Profile.

## Inputs & Signals
- Profile: age, sex at birth, height/weight (optional).
- Lifestyle: sleep hours/quality, hydration, exercise minutes, stress, diet type.
- Goals: weight change, steps/day, sleep hours, focus/mood, hair/skin/nails.
- Monitored: vitamin DV% trends (Biotin/Zinc/Vit‑C…), days below DV, days over UL.
- Health data (optional): weight trend, resting HR, HRV, sleep efficiency, steps.
- Medical: conditions, allergies, meds; labs (Vit D, B12, ferritin) if available.

## Product Catalog (Concept)
- IvyBears products with metadata:
  - `id`, `name`, `category` (e.g., Hair, Energy, Immunity), `supplements`[{ name, amount, unit, dvPercent }], `contraindications`[], `ageMin`, `pregnancySafe?`.
  - `benefits` tags (hair/skin/nails; focus; energy; immunity; sleep).
  - `dosage` and `schedule` (e.g., daily, 2 gummies AM).
- Example (illustrative):
  - Hair Gummies: Biotin, Zinc, Vit‑C; focus on hair/skin/nails.
  - Energy Gummies: B‑complex; supports fatigue; avoid if certain conditions apply.
  - Immunity Gummies: Vit‑C, Zinc; supports deficiency in cold season.

## Rules & Safety Gates
- Never exceed Upper Limits; aggregate across `Regimen` + diet.
- Respect interactions with conditions/meds; filter or warn.
- Age and pregnancy constraints; product gating by `ageMin` and `pregnancySafe`.
- Allergy exclusions (ingredients and additives).
- Labs override (if present): known high values suppress related recommendations.
- Cooldown: avoid rapid changes; re‑evaluate weekly unless user triggers.

## Recommendation Logic (V1)
- Step 1: Identify deficiencies (vitamin DV% consistently < target over last 7–14 days).
- Step 2: Map deficiencies + goals to product categories (e.g., low Biotin + hair goal → Hair Gummies).
- Step 3: Filter by safety gates (age, conditions, allergies, interactions).
- Step 4: Rank by:
  - Signal strength (deficiency magnitude, goal relevance).
  - Lifestyle fit (sleep/stress/hydration patterns).
  - Data confidence (integration freshness, coverage).
- Step 5: Generate a plan:
  - dosage & schedule suggestions
  - expected benefit window (e.g., 4–6 weeks)
  - rationale bullets tied to user signals
- Step 6: Present options:
  - Primary pick + alternatives (2–3), explain differences.

## UI Surfaces
- Vitamin Status: "IvyBear Recommends" card when DV% is low or trend negative.
- Actions Hub: tile for "IvyBear Recommends" showing top picks and a detail screen.
- Scan Result: if product scanned matches needs, show "Best Match" ribbon and regimen add.
- Profile View: quick recommendations panel with trend arrows and one‑tap add.

## Rationale & Transparency
- Show the signals used (e.g., "Biotin is 5 days below DV", "Hair goal selected").
- Safety notes: "This avoids interactions with your condition: Cardiology".
- Include "Learn more" link to product details and supplement facts.

## Scheduling & Adherence
- Default times (morning/evening) based on product; editable.
- Reminder toggle with `reminderTime`; allow snooze.
- Track `dose_taken`, `missed`, `on_time`; adapt suggestions (e.g., move time).

## Analytics Events
- `recommends_view`, `recommends_card_open`, `recommends_add_to_regimen`, `recommends_decline`.
- `best_match_shown` (on Scan Result), `best_match_add_clicked`.
- `recommendation_safety_blocked` (gated), `recommendation_adjusted` (user tweaks).

## Data Model Additions
- `Product`: id, name, category, supplements[], contraindications[], ageMin, pregnancySafe?
- `Recommendation`: id, productId, createdAt, reasons[], safetyFlags[], rank, plan{ dosage, schedule }.
- `InteractionRule`: ingredient, contraindication, conflicts[], upperLimit.

## Example (Pseudocode)
```
inputs = signalsForUser(userId)
deficiencies = findDeficiencies(inputs.vitamins, window=14)
eligible = filterProductsBySafety(catalog, userProfile, medicalFlags)
candidates = mapDeficienciesToProducts(deficiencies, goals, eligible)
ranked = rank(candidates, signals=inputs, dataConfidence=scoreData(inputs))
recommendations = format(ranked[:3], rationale=True, plan=True)
```

## Edge Cases
- No deficiencies or safety conflicts → show helpful tips (hydrate, sleep routine).
- Stale data → prompt reconnect health feeds; show lower‑confidence badge.
- User declines repeatedly → reduce frequency; show alternative actions.

## Next Steps
- Finalize product catalog metadata with clinical review.
- Implement rule engine with centralized limits and interactions.
- Build UI cards and detail screen; wire analytics and regimen add.
- A/B test ranking weights; optimize acceptance vs outcomes.