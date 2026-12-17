# Requirements Template

> **Document type:** Framework-level, durable (versioned with the codebase).
> **Source of truth:** [`../../FRAMEWORK_DESIGN.md`](../../FRAMEWORK_DESIGN.md) (§12–§14) and [`ai_workflow_rules.md`](ai_workflow_rules.md).
> **Status:** Normative skeleton. The AI fills this in to produce a project's `project_requirements.md`.

---

## 0. How to Use This Template

This document defines **how the AI gathers requirements** for any chatbot project. It is the skeleton the **Requirement-Gathering agent** fills in during lifecycle stage 2–3 (see `ai_workflow_rules.md` §1) to produce **`project_requirements.md`**.

**Rules the AI MUST follow while using this template** (from `ai_workflow_rules.md`):
- Interview the user **section by section**. Ask one focused group of questions at a time.
- **Never assume** values. If a required answer is missing, **ask the user** (R11). Never invent credentials, keys, IDs, or webhook URLs (R6–R10).
- Every section marked **(required)** MUST be filled before requirements pass validation (Gate A).
- As soon as an **integration or storage provider** is identified, apply the **Resource Discovery Rules** (§9): generate a resource requirement and add it to `resources.md` as `Missing`.
- Do **not** collect secret *values* here — those belong in the resource ledger / secret store. This document captures *what* is needed and *intent*, not the secrets themselves.

```mermaid
flowchart LR
    U[User] -->|answers| I[Requirement-Gathering Agent]
    I -->|uses this skeleton| T[requirements_template.md]
    I -->|fills in| PR[project_requirements.md]
    I -->|on each integration discovered| RES[resources.md: add Missing resource]
    PR --> V{Validation / Gate A}
    RES --> V
    V -->|incomplete| I
    V -->|validated| IMPL[Implementation]
```

### Question legend
- **(required)** — must be answered to pass validation.
- **(optional)** — capture if relevant; absence does not block.
- **(derived)** — the AI infers this from other answers and confirms with the user.

---

## 1. Business Requirements *(required)*

| Field | Prompt to user | Type |
|-------|----------------|------|
| **Project Name** | "What should we call this chatbot/project?" | text (required) |
| **Project Description** | "In 1–3 sentences, what does this bot do?" | text (required) |
| **Business Type** | "What kind of business/domain is this for? (e.g., e-commerce, clinic, SaaS, education)" | text (required) |
| **Target Users** | "Who will talk to this bot? (e.g., customers, students, internal staff)" | text (required) |
| **Use Cases** | "List the top tasks the bot must handle." | list (required) |
| **Success Criteria** | "How will we know it's working? (e.g., resolves X% of tickets, books appointments)" | list (required) |

**Example answers**
```yaml
project_name: "Glow Skincare Support Bot"
project_description: "Answers product questions, checks order status, and books consultations for Glow Skincare customers."
business_type: "E-commerce (skincare retail)"
target_users: ["customers", "prospective buyers"]
use_cases:
  - "Answer product/ingredient questions from the knowledge base"
  - "Look up order status by order number"
  - "Book a consultation appointment"
success_criteria:
  - "Resolve >= 70% of questions without human handoff"
  - "Successfully book appointments end-to-end"
```

---

## 2. Functional Requirements *(required)*

| Field | Prompt to user | Type |
|-------|----------------|------|
| **Features** | "What capabilities must the bot have?" | list (required) |
| **Workflows** | "What multi-step processes must it run? (e.g., booking, returns)" | list (required) |
| **Conversation Flows** | "Describe the main conversation paths from greeting to resolution." | list (required) |
| **User Actions** | "What can an end user do? (ask, search, book, pay, upload…)" | list (required) |
| **Admin Actions** | "What can an admin/operator do? (view leads, edit KB, export…)" | list (optional) |

**Example answers**
```yaml
features:
  - "RAG-grounded Q&A with citations"
  - "Order status lookup"
  - "Appointment booking"
workflows:
  - name: "book_consultation"
    steps: ["collect intent", "offer slots", "confirm", "create record", "send confirmation"]
conversation_flows:
  - "Greeting → identify need → (Q&A | order lookup | booking) → resolution"
user_actions: ["ask question", "provide order number", "select appointment slot"]
admin_actions: ["view booked appointments", "update knowledge base"]
```

```mermaid
flowchart TD
    G[Greeting] --> N{Identify need}
    N -->|question| QA[RAG Q&A]
    N -->|order| OL[Order lookup]
    N -->|booking| BK[Book consultation]
    QA --> R[Resolution]
    OL --> R
    BK --> R
```

---

## 3. Storage Requirements *(required)*

> Per FRAMEWORK_DESIGN.md §5.10 / §15: **V1 uses MongoDB as the single operational store**; a vector DB (Qdrant default) is used **only** for RAG. External storage providers (Airtable, Sheets) are integrations and trigger the Resource Discovery Rules (§9).

| Field | Prompt to user | Type |
|-------|----------------|------|
| **MongoDB usage** | "What operational data must persist? (conversations, users, bookings, leads, tickets)" | list (required) |
| **Airtable usage** | "Do you use Airtable? Which bases/tables and for what?" | yes/no + detail (optional) |
| **Google Sheets usage** | "Do you use Google Sheets for any data? Which sheet and purpose?" | yes/no + detail (optional) |
| **Other storage providers** | "Any other data store? (e.g., S3, external DB)" | list (optional) |

**Example answers**
```yaml
mongodb_usage:
  - "conversations"
  - "appointments (business_records)"
  - "leads (business_records)"
airtable_usage:
  used: true
  bases: [{ purpose: "Leads CRM", tables: ["Leads"] }]
google_sheets_usage:
  used: false
other_storage_providers: []
```

> **Resource trigger:** `airtable_usage.used: true` → §9 generates `Airtable API Key`, `Airtable Base ID`, `Airtable Table ID` as `Missing` in `resources.md`.

---

## 4. RAG Requirements *(required to determine; details required only if RAG is needed)*

| Field | Prompt to user | Type |
|-------|----------------|------|
| **Is RAG needed?** | "Should the bot answer from your documents/knowledge base?" | yes/no (required) |
| **Document Types** | "What document formats? (PDF, HTML, Markdown, DOCX…)" | list (if RAG) |
| **Knowledge Sources** | "Where does the content come from? (website, file uploads, Confluence, S3…)" | list (if RAG) |
| **Search Requirements** | "Any retrieval needs? (citations required, freshness, filters by category)" | list (if RAG) |

**Example answers**
```yaml
rag_needed: true
document_types: ["PDF", "Markdown"]
knowledge_sources: ["product manuals (file upload)", "FAQ pages (website)"]
search_requirements: ["citations required", "filter by product line"]
vector_store: "qdrant"   # default; "chroma" for lightweight setups (§5.10)
```

```mermaid
flowchart LR
    Q{Is RAG needed?}
    Q -->|no| SKIP[Skip ingestion; no vector DB namespace]
    Q -->|yes| ING[Ingest documents] --> CH[Chunk] --> EM[Embed] --> VDB[(Vector DB - Qdrant)]
```

---

## 5. Integration Requirements *(required to determine each)*

For each integration, ask **whether it is used** and **for what**. Every `used: true` triggers the Resource Discovery Rules (§9).

| Integration | Prompt to user | Triggers resources (§9) |
|-------------|----------------|--------------------------|
| **Airtable** | "Use Airtable? Which base/table?" | API Key, Base ID, Table ID |
| **Google Calendar** | "Book or read calendar events?" | OAuth Client ID, Client Secret, Calendar ID |
| **Gmail** | "Send/read email via Gmail?" | OAuth Client ID, Client Secret, (refresh token) |
| **WhatsApp** | "Send/receive WhatsApp messages?" | Access Token, Phone Number ID, Webhook URL, Verify Token |
| **Stripe** | "Take payments?" | Secret Key, Webhook Signing Secret |
| **APIs** | "Any other external APIs to call?" | API Key/Token + Base URL per API |
| **Webhooks** | "Inbound webhooks needed? Outbound callbacks?" | Webhook URL(s), signing secret |

**Example answers**
```yaml
integrations:
  whatsapp: { used: true, purpose: "primary channel" }
  airtable:  { used: true, purpose: "store leads" }
  google_calendar: { used: true, purpose: "book consultations" }
  gmail: { used: false }
  stripe: { used: false }
  apis: []
  webhooks: { inbound: true, outbound: false }
```

```mermaid
flowchart TD
    REQ[project_requirements.md integrations] --> SCAN[Integration Analysis]
    SCAN -->|whatsapp| W[Access Token, Phone Number ID, Webhook URL]
    SCAN -->|airtable| A[API Key, Base ID, Table ID]
    SCAN -->|google_calendar| C[Client ID, Client Secret, Calendar ID]
    W --> RES[(resources.md: status=Missing)]
    A --> RES
    C --> RES
```

---

## 6. Authentication Requirements *(required)*

| Field | Prompt to user | Type |
|-------|----------------|------|
| **Public chatbot** | "Is the bot open to anyone, no login?" | yes/no (required) |
| **User login** | "Do end users need to log in? How?" | yes/no + method (required) |
| **Admin login** | "Is there an admin area requiring login?" | yes/no (required) |
| **OAuth providers** | "Any OAuth sign-in? (Google, Microsoft, GitHub…)" | list (optional) |

**Example answers**
```yaml
public_chatbot: true
user_login: { required: false }
admin_login: { required: true, method: "email + password (JWT)" }
oauth_providers: []
```

> **Resource trigger:** any OAuth provider → §9 generates `Client ID` + `Client Secret` (and redirect URI) as `Missing`.

---

## 7. Notification Requirements *(required to determine)*

| Channel | Prompt to user | Triggers resources (§9) |
|---------|----------------|--------------------------|
| **Email** | "Send email notifications? Via which provider?" | SMTP/API credentials, sender address |
| **SMS** | "Send SMS? Via which provider (Twilio…)?" | API Key/SID, Auth Token, sender number |
| **WhatsApp** | "Send WhatsApp notifications?" | Access Token, Phone Number ID (shared with §5) |
| **Push notifications** | "Send push notifications? (web/mobile)" | Provider keys (e.g., FCM server key) |

**Example answers**
```yaml
notifications:
  email: { enabled: true, provider: "SMTP" }
  sms: { enabled: false }
  whatsapp: { enabled: true }
  push: { enabled: false }
```

---

## 8. Deployment Requirements *(required)*

| Field | Prompt to user | Type |
|-------|----------------|------|
| **Target** | "Where will this run? (Local / VPS / Railway / Render / Docker / Cloud)" | choice (required) |
| **Environment count** | "Do you need separate dev/staging/prod?" | text (optional) |
| **Domain / hosting** | "Custom domain? Who hosts it?" | text (optional) |

> V1 default per FRAMEWORK_DESIGN.md §10: `docker compose` with **MongoDB + Qdrant** locally; cloud uses managed MongoDB + vector DB.

**Example answers**
```yaml
deployment:
  target: "Docker"          # Local | VPS | Railway | Render | Docker | Cloud
  environments: ["dev", "prod"]
  domain: "chat.glowskincare.com"
```

> **Resource trigger:** a public deployment / inbound webhooks → `Webhook URL` becomes `Missing` (often generated post-deploy; track it through the lifecycle until `Verified`).

---

## 9. Resource Discovery Rules

**Rule:** For **every integration, storage provider, OAuth provider, notification channel, or webhook** discovered in sections 3–8, the AI **MUST automatically generate a resource requirement** and **add it to `resources.md`** with status `Missing` — then follow the resource protocol in `ai_workflow_rules.md` §3 (ask the user → `Requested` → `Provided` → `Verified`).

The AI **MUST NOT** assume, default, or invent any of these values.

### Discovery → resource mapping

| Discovered item | Resources generated (status `Missing`) |
|-----------------|----------------------------------------|
| Airtable | API Key · Base ID · Table ID |
| Google Calendar | OAuth Client ID · Client Secret · Calendar ID |
| Gmail | OAuth Client ID · Client Secret · (refresh token) |
| WhatsApp | Access Token · Phone Number ID · Webhook URL · Verify Token |
| Stripe | Secret Key · Webhook Signing Secret |
| Generic API | API Key/Token · Base URL |
| Inbound Webhook | Webhook URL · signing secret |
| OAuth login provider | Client ID · Client Secret · Redirect URI |
| Email (SMTP/API) | Host/Key · sender address |
| SMS provider | Account SID/Key · Auth Token · sender number |
| Push provider | Server/API key |
| Google Sheets | OAuth Client ID · Client Secret · Sheet ID |

```mermaid
flowchart TD
    A[Section answered: integration used = true] --> B[Look up discovery → resource mapping]
    B --> C[For each resource: add to resources.md as Missing]
    C --> D[Ask user §3 R11]
    D --> E{Provided?}
    E -->|no| D
    E -->|yes| F[Validate]
    F -->|fail| D
    F -->|pass| G[Status = Verified]
    G --> H{All required Verified?}
    H -->|no| D
    H -->|yes| I[Deployment gate can pass]
```

> **Cross-reference:** the resource status lifecycle and the prohibition on inventing values are defined in `ai_workflow_rules.md` §2–§3. This template only *triggers* resource creation; the ledger and gates live in `resources.md` and the workflow rules.

---

## 10. Output Format — Structure of `project_requirements.md`

The AI **MUST** produce `project_requirements.md` with the following structure (filled from the answers above). This is the canonical output the Orchestrator reads during Implementation.

````markdown
# Project Requirements — <Project Name>

> Generated from requirements_template.md · Status: <Draft | Validated> · Last updated: <date>

## 1. Business
- **Project Name:** <name>
- **Description:** <1–3 sentences>
- **Business Type:** <domain>
- **Target Users:** <list>
- **Use Cases:**
  - <use case 1>
- **Success Criteria:**
  - <criterion 1>

## 2. Functional
- **Features:** <list>
- **Workflows:** <name + steps per workflow>
- **Conversation Flows:** <list / diagram reference>
- **User Actions:** <list>
- **Admin Actions:** <list>

## 3. Storage
- **MongoDB (operational):** <collections / data>
- **Airtable:** <used? bases/tables/purpose>
- **Google Sheets:** <used? sheet/purpose>
- **Other:** <list>

## 4. RAG
- **RAG needed:** <yes/no>
- **Document Types:** <list>
- **Knowledge Sources:** <list>
- **Search Requirements:** <list>
- **Vector Store:** <qdrant | chroma>

## 5. Integrations
| Integration | Used | Purpose |
|-------------|------|---------|
| Airtable | <yes/no> | <…> |
| Google Calendar | <yes/no> | <…> |
| Gmail | <yes/no> | <…> |
| WhatsApp | <yes/no> | <…> |
| Stripe | <yes/no> | <…> |
| Other APIs | <yes/no> | <…> |
| Webhooks | <inbound/outbound> | <…> |

## 6. Authentication
- **Public chatbot:** <yes/no>
- **User login:** <yes/no + method>
- **Admin login:** <yes/no + method>
- **OAuth providers:** <list>

## 7. Notifications
- **Email:** <yes/no + provider>
- **SMS:** <yes/no + provider>
- **WhatsApp:** <yes/no>
- **Push:** <yes/no + provider>

## 8. Deployment
- **Target:** <Local | VPS | Railway | Render | Docker | Cloud>
- **Environments:** <list>
- **Domain / hosting:** <…>

## 9. Linked Resources
> Full status tracked in resources.md (§3 of ai_workflow_rules.md).
| Resource | Integration | Required | Status |
|----------|-------------|----------|--------|
| <Airtable API Key> | Airtable | yes | <Missing/…> |

## 10. Open Questions
- <anything still pending a user answer>
````

### Filled example (excerpt)

````markdown
# Project Requirements — Glow Skincare Support Bot

> Generated from requirements_template.md · Status: Validated · Last updated: 2026-06-17

## 1. Business
- **Project Name:** Glow Skincare Support Bot
- **Description:** Answers product questions, checks order status, and books consultations.
- **Business Type:** E-commerce (skincare retail)
- **Target Users:** customers, prospective buyers
- **Use Cases:**
  - Answer product/ingredient questions from the knowledge base
  - Look up order status by order number
  - Book a consultation appointment
- **Success Criteria:**
  - Resolve >= 70% of questions without human handoff

## 4. RAG
- **RAG needed:** yes
- **Document Types:** PDF, Markdown
- **Knowledge Sources:** product manuals (upload), FAQ pages (website)
- **Search Requirements:** citations required, filter by product line
- **Vector Store:** qdrant

## 5. Integrations
| Integration | Used | Purpose |
|-------------|------|---------|
| WhatsApp | yes | primary channel |
| Airtable | yes | store leads |
| Google Calendar | yes | book consultations |

## 9. Linked Resources
| Resource | Integration | Required | Status |
|----------|-------------|----------|--------|
| WhatsApp Access Token | WhatsApp | yes | Verified |
| Phone Number ID | WhatsApp | yes | Provided |
| Airtable API Key | Airtable | yes | Requested |
| Airtable Base ID | Airtable | yes | Missing |
| Calendar ID | Google Calendar | yes | Missing |
````

### End-to-end: template → outputs

```mermaid
flowchart TD
    T[requirements_template.md] -->|interview| PR[project_requirements.md §1–§8]
    PR -->|§9 discovery rules| RES[resources.md]
    PR --> VAL{Gate A: validated?}
    RES --> VAL
    VAL -->|no| T
    VAL -->|yes| IMPL[Implementation reads project_requirements.md]
    IMPL --> DEP{Gate B: resources Verified?}
    DEP -->|no| RES
    DEP -->|yes| LIVE[Deploy]
```

---

*This template is the canonical input structure for requirement gathering on the Aegis framework. The AI MUST fill every required section, MUST trigger Resource Discovery (§9) for each integration, and MUST NOT assume or invent any resource value — see `ai_workflow_rules.md` §2–§4.*
