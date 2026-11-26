import time

import httpx
import jwt

from app.security import jwt_auth
from app.security.jwt_auth import make_token

BASE = "http://127.0.0.1:8000"


def claims(**over):
    now = int(time.time())
    c = {"sub": "stu-1", "iss": jwt_auth.ISSUER, "aud": jwt_auth.AUDIENCE,
         "iat": now, "exp": now + 900}
    c.update(over)
    return c


def call(c, title, token):
    r = c.get("/complaints", headers={"Authorization": f"Bearer {token}"})
    print(f"{title}\n  -> HTTP {r.status_code} {r.text[:80]}\n")


good = make_token("stu-1")
with httpx.Client(base_url=BASE) as c:
    call(c, "CONTROL: valid token", good)
    call(c, "ATTACK 6: garbage token", "abc.def.ghi")
    call(c, "ATTACK 7: tampered signature", good[:-2] + "xx")
    call(c, "ATTACK 8: expired token",
         jwt.encode(claims(exp=int(time.time()) - 10), jwt_auth.SECRET, algorithm="HS256"))
    call(c, "ATTACK 9: wrong audience",
         jwt.encode(claims(aud="other-api"), jwt_auth.SECRET, algorithm="HS256"))
    call(c, "ATTACK 10: attacker key",
         jwt.encode(claims(), "attacker-key-attacker-key-attacker-key", algorithm="HS256"))
    call(c, "ATTACK 12: role=admin claim ignored",
         jwt.encode(claims(role="admin"), jwt_auth.SECRET, algorithm="HS256"))