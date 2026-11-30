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