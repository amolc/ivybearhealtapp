# IvyBears Health App — Screens 1–15 Technical Specification

This document defines each screen’s purpose, core UI, primary actions, data, edge cases, analytics, routing, and definition of done. It extends the existing 11‑screen spec and maps to available assets in `assets/`.

## Assets & Mapping
- Available assets: `assets/screen1.jpeg` … `assets/screen9.jpeg`, `assets/screen13.jpeg`, `assets/screen14.jpeg`, `assets/screen15.jpeg`.
- Missing assets (spec only for now): screens 10–12.
- Normalized exports recommended under `outputs/` as `screen_<n>.png`.

## Navigation (High‑Level)
- `Splash → Authentication → Home/Scanner`
- `Home/Scanner → Scan Result → (Add to Regimen | Buy | Back)`
- `Home/Scanner → Vitamin Status → Vitamin Detail → Regimen Builder`
- Bottom Tabs: `START`, `PROFILE`, `+ (Actions Hub)`, `PROGRESS`, `MORE`
- `Profile View → Profile Edit → Photo Picker`
- `More → Legal/Static`

## Screen Specs

### 1) Splash
- Purpose: Brand moment and session bootstrap.
- Core UI: Logo, tagline.
- Primary Actions: Auto‑advance based on auth state.
- Data: Cached auth token; feature flags.
- Edge Cases: Slow startup; offline mode.
- Analytics: `app_launch`, cold/warm start timing.
- DoD: ≤1.5s splash, smooth transition.

### 2) Authentication
- Purpose: Sign in/up via Facebook, Apple, or Email.
- Core UI: Social buttons; legal links (Terms, Privacy).
- Primary Actions: OAuth; email signup; password rules.
- Data: User profile; consent flags.
- Edge Cases: Provider linking; Apple Hide My Email.
- Analytics: `auth_start`, `auth_success`, `auth_error`.
- DoD: Accessible, secure, clear failures.

### 3) Home/Scanner
- Purpose: Discover supplements via barcode or manual entry.
- Core UI: Search input; tiles (Scan, Add manually); history list.
- Primary Actions: Launch camera; add manually; quick actions.
- Data: Scan records; product catalog.
- Edge Cases: Camera denied; unknown barcode.
- Analytics: `scan_start`, `scan_success`, `scan_unknown`.
- DoD: Fast camera, offline queue, haptics.

### 4) Scan Result
- Purpose: Product detail, Supplement Facts, next steps.
- Core UI: Product image, EAN, supplements list, action buttons.
- Primary Actions: Add to regimen; buy; share.
- Data: Product; RegimenItem.
- Edge Cases: Variant selection; ambiguous products.
- Analytics: `product_view`, `regimen_add`, `buy_click`.
- DoD: Clear facts, DV %, quick pathways.

### 5) Vitamin Status
- Purpose: Daily intake vs DV visualization.
- Core UI: Vitamins (e.g., Biotin/Zinc/Vit‑C); `%DV`, TODAY, REMAINING.
- Primary Actions: Log intake; favorite; share.
- Data: VitaminLevel; IntakeLog.
- Edge Cases: Overconsumption alerts; conflicting supplements.
- Analytics: `vitamin_view`, `intake_log`, `over_dv_alert_shown`.
- DoD: Accurate calculations; optional Apple Health.

### 6) Actions Hub (+)
- Purpose: Central actions (Sugar Control, Tips, Sync with Doc, Meals, IvyBears).
- Core UI: Tile grid.
- Primary Actions: Open flows; connect devices; export.
- Data: DeviceLink; ContentTips; MealLog; ExportReport.
- Edge Cases: No device; offline fallback.
- Analytics: `action_tile_open`, `report_export`, `meal_logged`.
- DoD: Contextual ranking; fast navigation.

### 7) Progress
- Purpose: Trends and progress per vitamin.
- Core UI: Overall chart; list with trend icons and last sync.
- Primary Actions: Change range; detail view; export.
- Data: VitaminLevel history; computed trends.
- Edge Cases: Sparse data → encouragement.
- Analytics: `progress_view`, `range_change`, `detail_open`, `progress_export`.
- DoD: Smooth charts; annotations; optional goals.

### 8) Profile (View)
- Purpose: View user info and membership status.
- Core UI: Avatar, name, URL, bio, phone, gender.
- Primary Actions: Edit; change password; photo picker; health records.
- Data: User profile fields.
- Edge Cases: Missing fields → prompts.
- Analytics: `profile_view`.
- DoD: Clean layout; quick actions.

### 9) Profile (Edit & Health Records)
- Purpose: Update credentials and medical flags.
- Core UI: Inputs (password/confirm); health toggles.
- Primary Actions: Save changes; logout.
- Data: HealthRecord; auth updates.
- Edge Cases: Strong password; re‑auth for sensitive.
- Analytics: `profile_edit_save`, `logout`.
- DoD: Security‑first; inline validations.

### 10) Profile (Photo Picker) [no asset yet]
- Purpose: Update profile photo via camera/library.
- Core UI: Action sheet (Library, Take Photo, Cancel); crop preview.
- Primary Actions: Select/capture; crop; upload with progress.
- Data: MediaAsset; `User.avatarUrl`.
- Edge Cases: Permissions; large files; retries.
- Analytics: `avatar_update_start`, `avatar_update_success`.
- DoD: Face‑centered crop; graceful offline queue.

### 11) More & Legal
- Purpose: Static info, legal docs, logout.
- Core UI: List: About, Contact, Privacy, Disclaimer, Terms, Logout.
- Primary Actions: Open docs; copy contact; logout.
- Data: Static content; versions.
- Edge Cases: Offline docs; cached copies.
- Analytics: `legal_view`, `logout`.
- DoD: Localized content; accessible targets.

### 12) Vitamin Detail [inferred; no asset]
- Purpose: Deep dive per vitamin (history, DV, sources).
- Core UI: Chart; recommended DV; recent intakes; actions.
- Primary Actions: Log intake; view details; open Regimen Builder.
- Data: VitaminLevel history; DV table; content tips.
- Edge Cases: Insufficient data; out‑of‑range values.
- Analytics: `vitamin_detail_view`, `vitamin_intake_log`.
- DoD: Clear trend; DV context; actionable links.

### 13) Regimen Builder
- Purpose: Configure schedule and dosage for product/vitamin.
- Core UI: Frequency selector; dose; reminders toggle; time picker.
- Primary Actions: Save regimen; enable notifications.
- Data: RegimenItem; notification settings.
- Edge Cases: DV conflicts; interactions; permissions.
- Analytics: `regimen_config_save`, `reminder_enabled`.
- DoD: Validations; conflict warnings; one‑tap save.

### 14) Cart / Buy
- Purpose: Purchase products.
- Core UI: Product summary; price; quantity; promo; checkout.
- Primary Actions: Checkout; apply code; choose shipping.
- Data: Cart; Order; payment token.
- Edge Cases: Payment failure; stock; shipping.
- Analytics: `buy_click`, `checkout_start`, `checkout_success`.
- DoD: Secure payments; clear error states; deeplinks.

### 15) Settings & Preferences
- Purpose: App preferences and privacy controls.
- Core UI: Toggles (notifications, units); privacy; data export.
- Primary Actions: Change settings; enable/disable sharing; export data.
- Data: User preferences; privacy flags.
- Edge Cases: Regulatory locales; consent revocation.
- Analytics: `settings_change`, `privacy_toggle`.
- DoD: Immediate apply; clear copy; audit trail.

## Data Model (Additions)
- `RegimenItem`: add `reminderTime`, `frequency`.
- `UserPreferences`: notificationsEnabled, units, privacyShare.
- `Order`: id, userId, items[], total, status, createdAt.
- `MediaAsset`: id, url, type, createdAt.
- DV reference table used by VitaminStatus/Detail.

## Routing (Example Names)
- `Splash`, `Auth`, `HomeScanner`, `ScanResult`, `VitaminStatus`, `VitaminDetail`, `ActionsHub`, `RegimenBuilder`, `Progress`, `ProfileView`, `ProfileEdit`, `ProfilePhotoPicker`, `CartBuy`, `MoreLegal`, `Settings`.

## Definition of Done (per screen)
- Accessibility: labels, contrast, dynamic type, VoiceOver.
- Performance: first paint ≤2s; interactions <100ms.
- Error handling: graceful fallbacks; clear messages.
- Telemetry: emits defined analytics events.
- Privacy: minimum necessary data; secure storage; opt‑in sharing.

## Insights & Monitoring (Screens 8 & 9)

- Screen 8 — Profile View
  - Quick Health Summary: DV compliance for key vitamins with trend arrows.
  - Lifestyle Panel: hydration, sleep avg, steps/week, stress check-ins.
  - Integrations Status: connected scopes, last sync, data quality badge.
  - Safety Notices: over-DV and interaction flags with link to details.
  - Actions: connect health apps, upload medical records, edit profile.

- Screen 9 — Profile Edit & Health Records
  - Health Flags: conditions, allergies, meds/supplements (structured + free text).
  - Medical Records: upload status, connected providers (SMART on FHIR), labs summary.
  - Side Effects: quick log + severity; link to regimen adjustments.
  - Permissions: scopes management; revoke/refresh; read-only explanation.
  - Actions: save, disconnect integrations, export summary.

- Metrics & Events
  - Fields: adherence (doseTakenRate, missedDoseCount), lifestyle (waterPerDay, sleepHoursAvg), integrations (connectedScopes, lastSyncAt), safety (interactionRiskDetected, overDvAlertsCount), labs (vitaminDLast, b12Last, ferritinLast).
  - Events: `dose_taken`, `dose_missed`, `over_dv_alert_shown`, `interaction_risk_detected`, `health_link_connected`, `medical_upload_added`, `vitamin_status_view`, `progress_view`, `regimen_adjusted`.