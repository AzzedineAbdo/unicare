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
1 file changed, 26 insertions(+), 1 deletion(-)
(.venv) PS C:\Users\Azz\Documents\unicare> git log --oneline -3
dcd7340 (HEAD -> master) Report: section 2 (architecture and trust boundaries)
1ccdc4b Report: section 1 (application and classification)
ff8bf3b Phase 4 (local): DynamoDB Local storage, roles read from Users table
(.venv) PS C:\Users\Azz\Documents\unicare> (Select-String -Path docs\report.md -Pattern "^\| TB").Count
6
(.venv) PS C: