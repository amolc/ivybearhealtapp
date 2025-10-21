# IvyBears Health App — Userflow Diagrams

This document visualizes end-to-end user flows across onboarding, connections, ingestion (meals/labs), recommendations, coaching, and daily usage. Diagrams use Mermaid for clarity and can be embedded into design specs or tickets.

## 1) High-Level Journey
```mermaid
flowchart TD
  A[Open App] --> B{Authenticated?}
  B -- No --> O[Onboarding & Personalization]
  B -- Yes --> C[Home]
  O --> C
  C --> D[Connectors: Health Records / Apple Health / Email]
  D --> E[Daily Loop]
  E --> F[Ingest Meals]
  E --> G[Sync Labs & Records]
  E --> H[Track Lifestyle & Signals]
  H --> I[Vitamin Status]
  I --> J[Recommendations (Safety-Gated)]
  J --> K[Add to Regimen]
  K --> L[Reminders & Adherence]
  L --> M[Coaching (Tips/Challenges)]
  M --> N[Progress & Outcomes]
  N --> E
```

## 2) Onboarding & Personalization (Sequence)
```mermaid
sequenceDiagram
  participant U as User
  participant A as App
  participant FS as Feature Store
  participant R as Rules Engine
  participant RC as Recommender
  U->>A: Sign up / Answer questionnaire
  A->>FS: Store profile, lifestyle, goals
  A->>R: Evaluate safety gates (age/pregnancy/contraindications)
  R-->>A: Safety status
  A->>RC: Initialize regimen suggestion (goals + signals)
  RC-->>A: Ranked suggestions + rationale
  A->>U: Show personalized plan + opt-in connectors
```

## 3) Meals Ingestion & Confirmation Flow
```mermaid
flowchart LR
  subgraph Permissions
    P1[Connect Email Providers (Gmail/Outlook/IMAP)]
    P2[Select Senders & Window]
  end
  P1 --> P2 --> F[Fetch & Filter Emails]
  F --> PR[Parse Orders (Templates/NER)]
  PR --> N[Normalize Items]
  N --> M[Nutrition Mapping (Menu/USDA/Heuristics)]
  M --> C{Confidence Tier}
  C -->|High/Med| UI[Meals Inbox + Pop-up]
  C -->|Low| UI
  UI --> Q{Consumed?}
  Q -- Yes --> S{Alone or Shared?}
  S -- Alone --> R1[Confirm → Rollup Nutrition]
  S -- Shared --> R2[Portion/Share Count → Rollup]
  Q -- Not Mine --> X[Archive]
```

## 4) Labs & Clinical Integration Sync
```mermaid
flowchart TD
  L1[Connect SMART on FHIR / Health Records]
  L1 --> L2[Consent & Scopes]
  L2 --> L3[Sync Observations/Reports/Conditions/Medications/Allergies]
  L3 --> L4[Normalize (LOINC, Units, Ranges, Flags)]
  L4 --> L5[Update Feature Store]
  L5 --> R1[Rules Engine Safety Gates]
  R1 --> RS[Recommends Overrides & Suppressions]
  L5 --> UI1[Health Records UI → Latest Labs & History]
```

## 5) Recommendations & Safety (Sequence)
```mermaid
sequenceDiagram
  participant U as User
  participant A as App
  participant FS as Feature Store
  participant R as Rules Engine
  participant RC as Recommender
  U->>A: Open Vitamin Status / Recommends
  A->>FS: Fetch recent features (dv%, adherence, labs)
  A->>R: Check safety limits & contraindications
  R-->>A: Safety result (ok/blocked/needs clinician)
  A->>RC: Request ranked recommendations with rationale
  RC-->>A: Product cards + explainability + confidence
  A->>U: Display recs; user adds to regimen
```

## 6) Coaching & Reminder Optimization Loop
```mermaid
flowchart LR
  A1[Scheduled Reminder] --> A2{User Action}
  A2 -- On Time --> A3[Log Dose]
  A2 -- Snooze/Ignore --> A4[Bandit Update Timing]
  A3 --> A5[Update Adherence Features]
  A5 --> A6[Coaching Tips & Micro-challenges]
  A6 --> A7[Progress View]
  A4 --> A1
```

## 7) Data Pipeline Overview
```mermaid
flowchart TB
  subgraph Ingestion
    I1[Apple Health / HealthKit]
    I2[SMART on FHIR]
    I3[Email Receipts / Amazon]
    I4[Manual/OCR]
  end
  I1 --> N1[Normalizer]
  I2 --> N1
  I3 --> N2[Parser & Nutrition Mapper]
  I4 --> N2
  N1 --> FS[Feature Store]
  N2 --> FS
  FS --> RE[Rules Engine]
  FS --> RC[Recommender]
  FS --> CO[Coaching]
  RE --> RC
  RC --> App[UI Surfaces]
  CO --> App
```

## Legend & Notes
- Confidence tiers drive UI badges and editing prompts.
- Safety gates are centralized; they are consulted before any recommendation.
- Feature Store is the source of truth for normalized signals powering insights across screens.
- Privacy-first: connectors use granular scopes; raw sources are minimized to structured records.

## Next Steps to Implement
- Use these diagrams to create engineering tickets per flow step.
- Keep Mermaid diagrams versioned with specs (`ivybears_recommends.md`, `meals_ingestion_flow.md`, `labs_clinical_integration.md`).
- Add sequence diagrams for commerce/refill cadence if needed.