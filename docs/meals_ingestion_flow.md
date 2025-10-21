# IvyBears Health App — Meals Ingestion & Confirmation Flow

This spec defines how IvyBears ingests purchased meals from delivery services and Amazon, maps them to nutrition, and asks the user to confirm consumption and sharing.

## Goals
- Automatically discover meals a user likely purchased and present them for quick confirmation.
- Estimate nutrition from vendor menus or a food database; adjust via portion/sharing confirmation.
- Respect consent and privacy; only read allowed senders and store minimal necessary data.

## Sources & Integrations
- Email Connectors (primary): Gmail, Outlook, generic IMAP.
  - Target senders: Uber Eats, DoorDash, Grubhub, Postmates, Deliveroo, Swiggy, Zomato, Seamless, Caviar, Instacart, Deliveries, FreshDirect, HelloFresh, Blue Apron, Amazon (Order Confirmation/Amazon Fresh/Whole Foods).
  - Query filters: `from:(<known_senders>) AND newer_than:30d`.
- Amazon Purchases (two paths):
  - Preferred: "Login with Amazon" (if available) with read-only order history scopes; if unsupported, fallback to email parsing.
  - Optional: user-uploaded Order History CSV (manual import).
- Receipt OCR (optional): photo of paper receipt → OCR → parse items; used when email not available.

## Ingestion Pipeline
1. Consent & Permissions
   - User grants access to provider (Gmail/Outlook/IMAP) with limited scopes.
   - User selects which senders to scan (toggle list) and time window (e.g., last 90 days).
2. Fetch & Filter
   - Retrieve metadata (sender, subject, date) and body for matching senders only.
   - Do not retain raw bodies long-term; parse and keep structured records.
3. Parse Orders
   - Template-based parsers per provider (e.g., Uber Eats HTML → order id, items, quantities, prices).
   - ML fallback: NER over email text to extract vendor, items, prices.
   - Deduplicate by `(provider, order_id, timestamp)`; handle cancellations/refunds.
4. Normalize
   - Unified schema: `provider`, `order_id`, `order_time`, `items[] { name, qty, price }`, `subtotal`, `fees`, `tax`, `delivery_address`.
5. Nutrition Mapping
   - Strategy hierarchy:
     - Provider menu catalog (if accessible) → exact item mapping.
     - Food database (USDA FoodData Central) → best-match by name + cuisine.
     - Heuristics for portion size (standard serving unless user adjusts).
   - Compute estimates: macros (kcal, protein, carbs, fat) and key micronutrients (sugar, fiber, sodium; optional vitamins).
6. Confidence & Flags
   - Confidence score: high (exact menu match), medium (catalog + heuristic), low (NER only).
   - Flags: incomplete item list, ambiguous portions, group order indicators.

## UI Surfaces
- Meals Inbox (screen):
  - Sections: "New (Unconfirmed)" and "Confirmed".
  - Cards: vendor logo, order time, items summary, nutrition estimate, confidence badge.
  - Actions: Confirm, Edit items, Not mine, Hide sender.
- New Meal Pop-Up (modal):
  - Title: "Did you have this meal?"
  - Fields:
    - Consumed: `Yes / No`
    - Shared: `Alone / Shared`
      - If Shared: `Number of people` (2–10), `Your portion` (slider: 1/n, custom %)
    - Time: default order time; editable.
    - Items summary with per-item portion toggle (optional advanced).
  - Footer: `Confirm` (applies portioning to nutrition), `Skip` (leaves unconfirmed), `Not mine` (archive).
- Settings → Connections:
  - Email providers with connect/disconnect and sender toggles.
  - Amazon connection (OAuth) or CSV import.
  - Privacy policy and data usage notes.

## Data Model Additions
- `Meal`:
  - `mealId`, `userId`, `sourceType` (email|amazon|ocr|manual), `provider`, `orderId`, `orderTime`, `status` (unconfirmed|confirmed|archived), `confidence`.
  - `items[]`: `{ itemId, name, qty, price, mappedFoodId?, portionSize? }`.
  - `nutritionEstimate`: `{ kcal, protein_g, carbs_g, fat_g, sugar_g, fiber_g, sodium_mg, vitamins? }` with `assumptions`.
  - `consumption`: `{ consumedByUser: boolean, shared: boolean, shareCount?: number, portionFraction?: number, consumedTime?: datetime }`.
- Feature Store rollups (daily):
  - `calories_day`, `protein_day`, `carbs_day`, `fat_day`, `sugar_day`, `fiber_day`, `sodium_day`.
  - Derived: `diet_quality_score`, `added_sugar_day`, `high_sodium_flag`.

## Backend APIs
- `POST /connections/email/connect` → start OAuth; scopes and sender list.
- `POST /meals/scan` → triggers ingestion for window; returns discovered meals.
- `GET /meals?status=unconfirmed` → list inbox.
- `POST /meals/:mealId/confirm` → body `{ consumedByUser, shared, shareCount, portionFraction, consumedTime }`.
- `POST /meals/:mealId/not-mine` → archive.
- `POST /meals/import/amazon` → CSV upload.

## Parsing & Mapping Notes
- Per-provider parsers maintained in templates repo; unit tests with sample emails.
- Fallback NER model for item extraction; confidence threshold for UI.
- Menu catalog cache keyed by `provider+cuisine+item_name`; expiry and invalidation rules.

## Privacy & Consent
- Read only allowed senders; do not index full mailbox.
- Store structured order data; discard raw email bodies after parsing.
- Clear disconnect controls; data delete/export available.
- On-device parsing option for supported clients (privacy-first), syncing only structured results.

## Analytics Events
- `meal_discovered` { provider, confidence }
- `meal_confirmed` { shared, shareCount, portionFraction }
- `meal_not_mine`
- `sender_hidden`
- `connection_granted` { provider, scopes }
- `connection_revoked` { provider }
- Rollup KPIs: confirmation rate, time-to-confirm, nutrition completeness.

## Edge Cases
- Group orders: multiple recipients in email; infer shared flag.
- Scheduled deliveries: consumed time differs from order time.
- Refunds/cancellations: suppress nutrition rollup; archive.
- Multi-account emails; forwarded receipts; language variants.
- Amazon: limited public APIs; rely on emails/CSV unless OAuth is available.

## Flow Summary
1. User connects email/Amazon and selects senders.
2. System scans recent messages/orders and parses structured meals.
3. System maps items to nutrition and assigns confidence.
4. User receives a pop-up for each new meal to confirm, indicate Alone/Shared, and portion.
5. Confirmed meals update daily nutrition features and influence tips/recommendations.

## Definition of Done
- Connectors for Gmail/Outlook/IMAP with sender filters.
- Parsers for ≥5 major providers; NER fallback; dedupe and cancellations handling.
- Inbox and confirmation modal functional; analytics instrumented.
- Feature store rollups updated on confirmation; privacy controls implemented.