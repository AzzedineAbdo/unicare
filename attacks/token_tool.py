import sys

from app.security.jwt_auth import make_token

print(make_token(sys.argv[1]))