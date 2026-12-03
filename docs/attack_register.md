# UniCare: Attack & Gap Register (draft 1, local build only)

Legend: P = preventive, D = detective. Status = verified by evidence in this repo.

## Attacks

| # | Attacker / goal | Level | Defence -> enforcement point | Type | Test that must fail | Evidence |
|---|---|---|---|---|---|---|
| 1 | Student B reads Student A's complaint by ID (IDOR/BOLA) | L8 | ReBAC owner check -> `authz._decide` (`deny:rebac-owner`) | P+D | GET /complaints/{id} as stu-2 -> 404 | `evidence/L8/attacks_after.txt`, `authz_log.txt`, pytest |
| 2 | Student performs admin action (delete) | L8 | RBAC -> `authz._decide` (`deny:rbac`) | P+D | DELETE as stu-1 -> 403 | `attacks_after.txt`, `authz_log.txt` |
| 3 | Unassigned staff changes another's complaint | L8 | ReBAC assignee check (`deny:rebac-assignee`) | P+D | PATCH status as staff-9 -> 404 | `authz_log.txt`, pytest |
| 4 | Admin reads complaint text (insider access) | L8 | Metadata-only schema `ComplaintMetaOut` | P | GET as admin-1 -> no title/description | `attacks_after.txt`, pytest |
| 5 | Student sends `owner_sub` in body (mass assignment) | L8 | `extra="forbid"` -> Pydantic schema | P | POST with extra field -> 422 | `mass_assignment_http_422.txt`, pytest |
| 6 | Garbage bearer token | L3 | JWT signature check -> `jwt_auth.get_current_user` | P | -> 401 | pytest `test_jwt_garbage_token_401` |
| 7 | Tampered token signature | L3 | HS256 signature verification | P | -> 401 | pytest `test_jwt_tampered_signature_401` |
| 8 | Expired token replay | L3 | `exp` required and checked | P | -> 401 | pytest `test_jwt_expired_401` |
| 9 | Token for another audience | L3 | `aud` check | P | -> 401 | pytest `test_jwt_wrong_audience_401` |
| 10 | Token signed with attacker key | L3 | Signature check | P | -> 401 | pytest `test_jwt_wrong_key_401` |
| 11 | `alg=none` unsigned token | L3 | Fixed algorithm allow-list | P | -> 401 | pytest `test_jwt_alg_none_401` |
| 12 | Valid token with `role=admin` claim (privilege escalation) | L3/L8 | Role read from Users table by `sub`, never from token | P | still student view | pytest `test_role_claim_in_token_ignored` |
| 13 | Forged `X-Dev-Role: admin` header | L3 | Header no longer used; `Authorization` required | P | -> 422 | curl output in session (save to `evidence/L3/`) |
| 14 | User floods the API | L4 | Per-user rate limit -> `ratelimit.check` | P | 21st request in 60s -> 429 | `evidence/L8/attack_ratelimit.txt` |
| 15 | Repeated probing of others' complaints | L7 | Denial counter -> `alerts.record_denial` | D | 5 denials in 60s -> ALERT line | `evidence/L7/alerts.log` |
| 16 | Admin assigns a complaint to himself | L2 | Explicit deny `deny:self-assign` -> `authz._decide` | P+D | PATCH assign target=self -> 403 | `evidence/L8/attack_guardrail.txt` |

Levels covered so far: **L3 and L8 only** (need 6+).

## Gaps (not closed)

| # | Gap | Why it exists | Impact | Future fix | Risk owner |
|---|---|---|---|---|---|
| G1 | Identity is local: shared HS256 secret in code, no IdP, no MFA | No cloud account yet | Anyone with the secret mints any token | Cognito/IdP with RS256 public keys, MFA | Student (project owner) |
| G2 | Data in process memory only | DynamoDB not built | No encryption, backup, restore, or persistence | DynamoDB + KMS + PITR | Student |
| G3 | No control-plane logging or alerts | No cloud account | Logging can be disabled unseen; nobody is alerted | CloudTrail + alarms | Student |
| G4 | Stolen token valid until expiry (15 min) | JWT has no revocation | Replay window | Short TTL, revocation list | Student |
| G5 | L1, L2, L4, L5, L6, L7 not implemented | Cloud blocked by identity verification | Fails the 6+ levels requirement | Deploy on an approved cloud | Instructor decision |
| G6 | L2, L4 and L7 are simulated inside application code | No cloud IAM, gateway or CloudTrail | Anyone who can edit the code can disable them | Real IAM guardrails, API gateway throttle, CloudTrail + SNS | Student |
## Not yet run live
Attacks 1-5 have a runnable script (`attacks/attack_idor.py`); JWT attacks need a live script for the demo.
| G7 | `/dev/token` demo endpoint issues a token for any test user without authentication | Added for the local button demo | Anyone who can reach the server can impersonate any user | Delete the endpoint before any real deployment; real IdP login | Student |
