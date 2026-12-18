# UniCare: Build It, Then Attack It
Cloud Security, M.Tech (CSE) Sem I, Assignment 2. Group of one (approved by instructor).

## 1. Application and classification

UniCare is a university complaint system. Students file complaints, staff resolve only
the complaints assigned to them, and an admin routes and removes complaints.

| Role | Allowed |
|---|---|
| Student | create a complaint, list and read own complaints |
| Staff | list and read assigned complaints, update their status |
| Admin | list complaint metadata, assign, delete (soft). Cannot read complaint text |

API operations (6): POST /complaints, GET /complaints, GET /complaints/{id},
PATCH /complaints/{id}/status, PATCH /complaints/{id}/assign, DELETE /complaints/{id}.

Sensitive data: complaint title and description. A complaint may describe harassment,
bullying or misconduct, which must not reach a newspaper. All data is synthetic.

Classification (FIPS 199, high-water mark):
- Confidentiality: HIGH. A leaked harassment complaint harms real people.
- Integrity: MODERATE. Changing status or assignee can bury a complaint.
- Availability: LOW. A delay of hours does not cause serious harm.
- Overall: HIGH.

Status of this build: the application runs locally (FastAPI, DynamoDB Local).
No cloud account was available (see section 3 and gaps). Each level below is marked
IMPLEMENTED, SIMULATED or NOT IMPLEMENTED.

## 2. Architecture and numbered trust boundaries

```text
Client (curl / Postman / attack scripts)
   |  Authorization: Bearer <JWT>
   v
[TB1] jwt_auth.get_current_user: signature, issuer, audience, expiry, HS256 only;
      role is read from the Users table by sub, never from the token
   v
FastAPI routers (6 operations); strict schemas (extra="forbid")
   v
[TB2] authz.authorize: explicit deny first, then RBAC, then ReBAC, else DENY;
      every decision is logged with the rule name
   v
[TB3] services layer -> DynamoDB Local (UniCareUsers, UniCareComplaints)
```

| TB | Boundary | Enforced by | Status |
|---|---|---|---|
| TB1 | Internet to API (who is calling) | `app/security/jwt_auth.py` | IMPLEMENTED (local IdP, HS256) |
| TB2 | API to business logic (what may they do) | `app/security/authz.py` | IMPLEMENTED |
| TB3 | Application to data | `app/services`, DynamoDB Local | PARTIAL (emulator, no KMS or backup) |
| TB4 | Human admin to cloud account | IAM, MFA, guardrails | NOT IMPLEMENTED (no cloud account) |
| TB5 | Events to evidence | CloudTrail, alarms | NOT IMPLEMENTED |

## 3. One decision per level

Status key: IMPLEMENTED = built and proven by evidence; SIMULATED = application-level
stand-in, not a cloud control; NOT IMPLEMENTED = needs a cloud account (none available).

| Level | Decision (allow / deny) | Enforced by | Status |
|---|---|---|---|
| L1 Tenancy | Region ap-south-1, root MFA, no root keys, budget alert | cloud sign-in, Budgets | NOT IMPLEMENTED |
| L2 Guardrails | Explicit deny:self-assign, applies even to admin | `authz.py` | SIMULATED |
| L3 Identity | Signed JWT only (signature, iss, aud, exp, HS256); role from Users table, never from token | `jwt_auth.py` | IMPLEMENTED (local IdP, no MFA) |
| L4 Network | Per-user limit 20 requests/60s, returns 429 | `ratelimit.py` | SIMULATED |
| L5 Egress | No outbound destinations except the database | cloud routing | NOT IMPLEMENTED |
| L6 Data and keys | Persistent store; encryption, backup, restore test | DynamoDB Local | PARTIAL (no KMS, no backup) |
| L7 Evidence | Every authz decision logged; file alert after 5 denials/60s | `authz.py`, `alerts.py` | SIMULATED (no control-plane logs, no human delivery) |
| L8 Per-request authz | Deny first, then RBAC, then ReBAC, else deny; admin sees metadata only | `authz.py` | IMPLEMENTED |


## 4. Attack and gap register (summary)

Full register with evidence paths: `docs/attack_register.md`. 16 attacks, all run against
this local build; levels covered: L2, L3, L4, L7, L8.

| Level | Attacks | Result |
|---|---|---|
| L2 | admin self-assign (16) | 403, `deny:self-assign` |
| L3 | garbage, tampered, expired, wrong-audience, wrong-key, alg=none tokens, role claim, forged header (6-13) | 401 or ignored |
| L4 | single-user flood (14) | 429 on request 21 |
| L7 | repeated probing (15) | ALERT line after 5 denials |
| L8 | IDOR (1), student delete (2), unassigned staff (3), admin reads text (4), mass assignment (5) | 404 / 403 / metadata only / 422 |

Live scripts: `attacks/attack_idor.py`, `attack_jwt.py`, `attack_ratelimit.py`,
`attack_alert.py`, `attack_guardrail.py`.

Honest gaps (not closed): G1 identity is local (shared HS256 secret, no IdP, no MFA);
G2 weak storage guarantees (emulator, no KMS, backup or restore); G3 no control-plane
logging or human-delivered alerts; G4 stolen token valid until expiry; G5 L1 and L5 not
implemented (no cloud account); G6 L2, L4 and L7 simulated in application code, so
whoever can edit the code can disable them. Risk owner for all gaps: the student
(project owner), accepted for the demo period only.


## 5. Who built what

Group of one (approved by the instructor). The student built and can explain every
control: L2, L3, L4, L7 and L8 (simulated or implemented as marked in section 3), the
local data layer (DynamoDB Local), the API, the tests and all attack scripts.
Levels L1 and L5 were not built (no cloud account, see gaps).


## 6. AI declaration

- Tool: Claude (Anthropic).
- What I asked: a step-by-step plan, code (FastAPI app, schemas, authz, JWT, DynamoDB
  layer, rate limit, alerts, tests, attack scripts), commands and debugging help.
- What it produced: the code and commands above, the report structure and the register.
<!-- - What I changed: [اكتب هنا بصدق ما عدّلته أنت، مثل: أصلحت المسافات في الاختبارات، حدّدت الحدود والمستخدمين التجريبيين، نفّذت وتحققت من كل أمر] -->
- One thing it got wrong: it claimed a missing `.venv` in `git status` proved `.gitignore`
  worked, when Python had created its own `.gitignore` inside `.venv`. Other errors:
  PowerShell vs cmd commands, wrong match counts for `Select-String`, and unverified
  guesses about `0 insertions` (the cause was UTF-16 output from PowerShell).