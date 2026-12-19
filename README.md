# UniCare: Build It, Then Attack It

A small university complaints system (FastAPI + DynamoDB Local) built for the Cloud Security assignment "Build It, Then Attack It". The app is built with security controls at eight levels (L1-L8), then attacked on purpose. All data is synthetic.

## Roles
- **Student**: creates complaints and sees only their own.
- **Staff**: sees and updates only complaints assigned to them.
- **Admin**: sees complaint metadata only (no title or description), assigns complaints, cannot assign to self.

## API operations (6)
| Method | Path | Purpose |
|---|---|---|
| POST | `/complaints` | Create a complaint |
| GET | `/complaints` | List complaints allowed for the caller |
| GET | `/complaints/{id}` | Read one complaint |
| PATCH | `/complaints/{id}/status` | Change status |
| PATCH | `/complaints/{id}/assign` | Assign to staff (admin) |
| DELETE | `/complaints/{id}` | Delete a complaint |

## Security design (summary)
- **Authentication (TB1)**: JWT (HS256 locally). Signature, `iss`, `aud` and `exp` are checked.
- **Authorization (TB2)**: explicit deny first, then RBAC, then ownership/assignment checks (ReBAC), otherwise deny. The role is read from the Users table, never from the token.
- A non-owner receives **404**, so the existence of other users' data is not leaked.
- **Input validation**: Pydantic v2 with `extra="forbid"` blocks mass assignment (422).
- **Rate limit** (simulated L4): 20 requests per 60 s per user, then 429.
- **Detection** (simulated L7): every decision is logged; 5 denials in 60 s write an alert to `evidence/L7/alerts.log`.

See `docs/report.md` for each level marked IMPLEMENTED / SIMULATED / NOT IMPLEMENTED, and `docs/attack_register.md` for the attack register and the honest gaps.

## Run locally (Windows)
1. Start DynamoDB Local (outside this repo) on port 8001:
   ```
   java -Duser.language=en -Duser.country=US -Dfile.encoding=UTF-8 -Djava.library.path=./DynamoDBLocal_lib -jar DynamoDBLocal.jar -inMemory -port 8001
   ```
2. In the project folder:
   ```
   python -m venv .venv
   .venv\Scripts\activate.bat
   pip install -r requirements.txt
   python -m app.database.dynamo
   uvicorn app.main:app --port 8000
   ```
   `-inMemory` wipes the tables on restart, so re-run `python -m app.database.dynamo` after restarting DynamoDB Local.
3. Open `http://127.0.0.1:8000/` for the button UI, or `http://127.0.0.1:8000/docs`.

Optional: set the environment variable `UNICARE_JWT_SECRET` to your own secret.

## Tests and attacks
```
pytest
python -m attacks.attack_idor
python -m attacks.attack_jwt
python -m attacks.attack_guardrail
python -m attacks.attack_alert
python -m attacks.attack_ratelimit
```
Evidence is in `evidence/`.

## Known limitations
- Runs locally; AWS parts (KMS, IAM guardrail, CloudTrail) are not deployed with the app.
- Some levels (L2, L4, L7) are simulated in code.
- `POST /dev/token/{sub}` issues tokens without a password. It exists **for the local demo only**, is listed as gap G7, and must never be deployed.

## Libraries
FastAPI, Uvicorn, Pydantic v2, PyJWT, boto3, pytest, httpx. DynamoDB Local is used as the database.

## AI declaration
Parts of the code, tests and documentation were written with help from Claude (Anthropic). I reviewed, ran and tested them. See section 6 of `docs/report.md`.
