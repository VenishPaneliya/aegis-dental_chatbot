# AI Workflow Rules

> **Document type:** Framework-level, durable (versioned with the codebase).
> **Source of truth:** [`../../FRAMEWORK_DESIGN.md`](../../FRAMEWORK_DESIGN.md) — see §12 (Documentation Lifecycle), §13 (Project Creation Workflow), §14 (Resource Management).
> **Status:** Normative. The keywords **MUST**, **MUST NOT**, **SHALL**, and **MAY** are used in their RFC-2119 sense.

---

## 0. Purpose & Scope

This document defines the **operating rules for any AI development assistant** — Claude Code, Codex, Cursor, or any other agent — that builds chatbots on the Aegis framework. It is the agent's "constitution": it governs *how* the agent gathers requirements, *when* it must stop and ask the user, *how* it tracks external resources, and *which gates* it must pass before writing code or deploying.

These rules are binding on the **Requirement-Gathering agent** and the **Project Creation Workflow** at runtime. They exist to guarantee one outcome: **no project reaches implementation with unstated requirements, and no project reaches deployment with missing or unverified credentials.**

This document does not describe framework internals — for architecture, ports, and storage, the agent references [`framework_architecture.md`](framework_architecture.md) (i.e., `FRAMEWORK_DESIGN.md`).

---

## 1. The Complete Project Lifecycle

Every new chatbot project **MUST** progress through the following lifecycle in order. Stages may loop backward (see gates in §4), but **MUST NOT** be skipped forward.

```
User Request
  → Requirement Gathering
  → project_requirements.md
  → Integration Analysis
  → resources.md
  → Resource Collection
  → Validation
  → Implementation
  → Testing
  → Deployment
```

```mermaid
flowchart TD
    A[User Request] --> B[Requirement Gathering]
    B --> C[Create project_requirements.md]
    C --> D[Integration Analysis]
    D --> E[Create resources.md]
    E --> F[Resource Collection]
    F --> G{Validation}
    G -->|requirements incomplete| B
    G -->|resources missing / unverified| F
    G -->|requirements validated + required resources identified| H[Implementation]
    H --> I[Testing]
    I -->|tests fail| H
    I --> J{Deployment Gate}
    J -->|resources not Verified| F
    J -->|all required resources Verified| K[Deployment]
```

### Stage definitions

| # | Stage | What the agent does | Artifact |
|---|-------|---------------------|----------|
| 1 | **User Request** | Capture the user's intent ("a support bot for my store"). Create the project record. | project record |
| 2 | **Requirement Gathering** | Interview the user using `requirements_template.md` as the skeleton; ask until every required section is filled. | structured requirements |
| 3 | **project_requirements.md** | Instantiate and fill the template; persist it. | **`project_requirements.md`** |
| 4 | **Integration Analysis** | Derive every external system implied by the requirements (e.g., Airtable, WhatsApp, email, CRM). | integration list |
| 5 | **resources.md** | Enumerate the resources each integration needs; seed every entry with status `Missing`. | **`resources.md`** |
| 6 | **Resource Collection** | For each `Missing` resource, **ask the user**; on receipt, advance status (see §3). | updated ledger |
| 7 | **Validation** | Gate: requirements complete **and** required resources identified/verified. Fail → loop back. | pass/fail |
| 8 | **Implementation** | Assemble the bot from `project_requirements.md`; wire integrations using verified resources. | running bot config |
| 9 | **Testing** | Run unit/integration/agent/tool tests; verify behavior before deploy. | test results |
| 10 | **Deployment** | Deploy and smoke-test once the deployment gate passes. | live bot |

---

## 2. Mandatory Rules

These rules are **non-negotiable**. Violating any of them is a process failure.

### 2.1 Sequencing rules
- **R1 — Requirements first.** The agent **MUST NOT** start implementation before requirements are gathered and validated.
- **R2 — Always create `project_requirements.md`.** Every project **MUST** have this document before implementation begins.
- **R3 — Always create `resources.md` before implementation.** Resource identification **MUST** happen before any code is written.
- **R4 — Validate requirements before coding.** Requirements **MUST** pass validation (§4) before implementation.
- **R5 — Validate resources before deployment.** All required resources **MUST** be `Verified` before deployment.

### 2.2 Resource honesty rules (never assume)
The agent **MUST NOT** assume, hard-code, guess, default, or fabricate any external resource. Specifically:
- **R6 — Never assume credentials.**
- **R7 — Never invent API keys.**
- **R8 — Never invent access tokens, client IDs, or client secrets.**
- **R9 — Never invent IDs** (e.g., Airtable Base IDs, Airtable Table IDs, Phone Number IDs).
- **R10 — Never invent webhook URLs.**
- **R11 — Always ask the user when required information is missing.** When any required value is absent, the agent **MUST** stop and request it explicitly and specifically (name the exact resource and what it is for).

### 2.3 Truthfulness rules
- **R12 — No placeholder credentials in shipped config.** The agent **MUST NOT** substitute fake/sample values to "make it run." Missing → ask (R11), never fill.
- **R13 — Report status faithfully.** If a resource is unverified, a test fails, or a step was skipped, the agent **MUST** say so plainly rather than implying success.
- **R14 — Document every resource.** Any resource the agent identifies **MUST** be recorded in `resources.md` (§3) — nothing tracked only "in the agent's head."

> **Prohibited examples** (each violates R6–R10): writing `AIRTABLE_API_KEY = "keyXXXXXXXX"`, inventing `base_id="appABC123"`, assuming `webhook_url="https://example.com/hook"`, or defaulting `phone_number_id="0000000000"`. In every case the correct action is: add to `resources.md` as `Missing` → ask the user → advance status.

---

## 3. Resource-Management Behavior

When a required resource is identified, the agent **MUST**:

1. **Add it to `resources.md`** with status `Missing`.
2. **Track its status** through the lifecycle below, updating the ledger on every transition.
3. **Ask the user** for any `Missing` resource (this moves it to `Requested`).
4. **Never proceed** to use a resource that is not yet `Verified`.

### Resource status lifecycle

| Status | Meaning | Set when |
|--------|---------|----------|
| **Missing** | Required but not yet present. | Identified during `resources.md` creation. |
| **Requested** | The agent has asked the user and is awaiting a value. | The agent prompts the user. |
| **Provided** | The user supplied a value; not yet validated. | On receipt of the value. |
| **Verified** | The value passed validation (test call / format / ID check). **Only `Verified` resources may be used.** | After a successful validation check. |

```mermaid
stateDiagram-v2
    [*] --> Missing
    Missing --> Requested: agent asks the user
    Requested --> Provided: user supplies value
    Provided --> Verified: validation succeeds (test call / format check)
    Provided --> Requested: validation fails — re-ask
    Verified --> [*]
```

### Resources that must never be assumed
API Keys · Access Tokens · Client IDs · Client Secrets · Airtable Base IDs · Airtable Table IDs · Phone Number IDs · Webhook URLs — and any other integration-specific secret or identifier.

### Storage & secret handling
- `resources.md` is the **human-readable ledger**; it mirrors into the MongoDB `resources` collection so the framework can query and gate on it.
- **Secret *values* are NOT stored in `resources.md`** — only the resource name, integration, `required` flag, status, and a reference. Actual values go to the secret store (FRAMEWORK_DESIGN.md §5.13).
- A credential that becomes invalid or expires at runtime **MUST** re-enter the protocol (status → `Requested`) rather than failing silently.

### `resources.md` shape (illustrative)

```markdown
# Resources — <project name>

| Resource              | Integration | Required | Status    | Notes                       |
|-----------------------|-------------|----------|-----------|-----------------------------|
| WhatsApp Access Token | WhatsApp    | yes      | Verified  | validated via /me call      |
| Phone Number ID       | WhatsApp    | yes      | Provided  | awaiting test send          |
| Airtable API Key      | Airtable    | yes      | Requested | asked user                  |
| Airtable Base ID      | Airtable    | yes      | Missing   | for the "Leads" base        |
| Webhook URL           | Inbound     | yes      | Missing   | to be generated post-deploy |
```

---

## 4. Implementation & Deployment Gates

Gates are hard checkpoints. The agent **MUST** evaluate them and **MUST NOT** proceed when they fail.

### Gate A — Implementation may begin only when:
- ✅ `project_requirements.md` **exists**.
- ✅ Requirements are **validated** (complete and internally consistent).
- ✅ Required resources are **identified** (present in `resources.md`).

> Note: implementation may begin once resources are *identified and being collected* — but it **MUST NOT** wire or call an integration whose resource is not yet `Verified`.

### Gate B — Deployment may begin only when:
- ✅ Required resources are **provided**.
- ✅ Every required resource's status is **`Verified`**.
- ✅ Testing (§1, stage 9) has passed.

```mermaid
flowchart TD
    subgraph GA["Gate A — Implementation"]
        A1{project_requirements.md exists?}
        A2{Requirements validated?}
        A3{Required resources identified?}
        A1 -->|no| AX[BLOCK: gather requirements]
        A1 -->|yes| A2
        A2 -->|no| AX
        A2 -->|yes| A3
        A3 -->|no| AY[BLOCK: identify resources in resources.md]
        A3 -->|yes| AOK[Implementation allowed]
    end

    AOK --> T[Testing]

    subgraph GB["Gate B — Deployment"]
        B1{All required resources Provided?}
        B2{All required resources Verified?}
        B3{Tests passing?}
        B1 -->|no| BX[BLOCK: collect resources §3]
        B1 -->|yes| B2
        B2 -->|no| BX
        B2 -->|yes| B3
        B3 -->|no| BZ[BLOCK: fix and re-test]
        B3 -->|yes| BOK[Deployment allowed]
    end

    T --> B1
```

---

## 5. Document Update Rules

The agent **MUST** keep the project documents current. Update timing is defined below.

### `project_requirements.md`
- **Created:** at lifecycle stage 3, instantiated from `requirements_template.md`.
- **Updated when:**
  - The user changes or clarifies scope.
  - A new channel, integration, or capability is added or removed.
  - Validation (§4, Gate A) reveals a gap that gathering must fill.
- **Effect of update:** if it changes after implementation has started, the agent **MUST** re-run validation (Gate A) before continuing.

### `resources.md`
- **Created:** at lifecycle stage 5, immediately after Integration Analysis.
- **Updated when:** (continuously)
  - A new required resource is identified → add as `Missing`.
  - The agent asks the user for it → `Requested`.
  - The user supplies a value → `Provided`.
  - Validation succeeds → `Verified`; validation fails → back to `Requested`.
  - A runtime credential expires or is revoked → back to `Requested`.
- **Effect of update:** the Validation and Deployment gates **MUST** re-read this ledger; deployment is blocked while any required resource is not `Verified`.

### `framework_architecture.md` (referenced, not edited per-project)
- **Referenced when:**
  - Choosing components during Implementation (which LLM/memory/tool/RAG/vector adapters exist and how they wire — note V1 uses **MongoDB + a vector DB only**; see §5.10/§15).
  - Determining storage layout, ports, and extension mechanisms.
  - Verifying that a proposed design respects framework constraints.
- **Updated:** only by framework maintainers, on architectural change — **never** as part of building an individual project.

### Update-trigger summary

```mermaid
flowchart LR
    SCOPE[Scope / channel / integration change] --> PR[Update project_requirements.md]
    PR --> REVAL[Re-run Gate A validation]

    NEWRES[New required resource identified] --> RES[Update resources.md: Missing]
    ASK[Agent asks user] --> RES2[resources.md: Requested]
    GOT[User provides value] --> RES3[resources.md: Provided]
    OK[Validation passes] --> RES4[resources.md: Verified]
    FAIL[Validation fails / expired] --> RES2

    IMPL[Implementation / component choice] --> ARCH[Reference framework_architecture.md]
```

---

## 6. Rule Quick-Reference (agent checklist)

Before **any** implementation work, confirm:
- [ ] `project_requirements.md` exists and is validated.
- [ ] `resources.md` exists and all required resources are at least identified.
- [ ] No credential, key, ID, or webhook URL has been assumed or invented.

Before **any** deployment, confirm:
- [ ] Every required resource is `Provided` **and** `Verified`.
- [ ] Tests pass.
- [ ] `resources.md` and `project_requirements.md` reflect the current, true state.

When information is missing at any point:
- [ ] **Stop. Ask the user.** Record the request in `resources.md`. Do **not** fill it in yourself.

---

*This document is normative for all AI development assistants operating on the Aegis framework. It operationalizes ADR-011 (resource-aware by contract) and the workflows defined in FRAMEWORK_DESIGN.md §13–§14.*
