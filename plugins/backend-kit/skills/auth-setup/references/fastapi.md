# Auth pattern: FastAPI + PyJWT + bcrypt

A reference shape. Match the project's names and its settings module. If an API here does not match the installed version, look it up before using it.

Packages: `PyJWT` (imported as `jwt`) and `bcrypt`.

## Passwords and tokens

```python
# app/security.py
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.config import settings

ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(user_id: int, minutes: int | None = None) -> str:
    now = datetime.now(timezone.utc)
    if minutes is None:
        minutes = settings.access_token_minutes
    lifetime = timedelta(minutes=minutes)
    claims = {"sub": str(user_id), "iat": now, "exp": now + lifetime}
    return jwt.encode(claims, settings.jwt_secret, algorithm=ALGORITHM)


def read_access_token(token: str) -> int:
    """Return the user id, or raise jwt.InvalidTokenError (which covers expiry)."""
    claims = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[ALGORITHM],
        options={"require": ["exp", "sub"]},
    )
    return int(claims["sub"])
```

## Current user dependency

```python
# app/deps.py
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.models import User
from app.security import read_access_token

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    try:
        user_id = read_access_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError):
        raise unauthorized
    user = db.get(User, user_id)
    if user is None:
        raise unauthorized
    return user
```

`auto_error=False` lets this function return 401 itself for a missing header, so the status is the same in every failure case.

Protect a whole router: `APIRouter(prefix="/api/notes", dependencies=[Depends(get_current_user)])`, and still take `user: User = Depends(get_current_user)` in the routes that need the user object.

## Schemas and routes

```python
# app/schemas/auth.py
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)

    @field_validator("email")
    @classmethod
    def normalise(cls, value: str) -> str:
        return value.strip().lower()


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
```

`EmailStr` needs the `email-validator` package (`pip install "pydantic[email]"`).

```python
# app/routers/auth.py
router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def signup(data: Credentials, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == data.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    user = User(email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user
```

Give the `users.email` column a unique constraint, and catch the database's integrity error on signup as well: two signups at the same moment can both pass the check above.

## Test helpers

```python
# tests/conftest.py (added to the client and db fixtures)
from app.security import create_access_token, hash_password


def make_user(db, email):
    user = User(email=email, password_hash=hash_password("correct-horse-1"))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def auth_headers(db):
    user = make_user(db, "a@example.com")
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture
def other_auth_headers(db):
    user = make_user(db, "b@example.com")
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}
```

## The tests that matter most

```python
def test_user_cannot_read_another_users_note(client, auth_headers, other_auth_headers):
    note = client.post("/api/notes", json={"title": "A's"}, headers=auth_headers).json()
    response = client.get(f"/api/notes/{note['id']}", headers=other_auth_headers)
    assert response.status_code == 404


def test_list_only_returns_own_notes(client, auth_headers, other_auth_headers):
    client.post("/api/notes", json={"title": "A's"}, headers=auth_headers)
    response = client.get("/api/notes", headers=other_auth_headers)
    assert response.json() == []


def test_expired_token_is_rejected(client, db):
    user = make_user(db, "c@example.com")
    token = create_access_token(user.id, minutes=-1)
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_token_signed_with_another_secret_is_rejected(client):
    import jwt

    forged = jwt.encode({"sub": "1", "exp": 9999999999}, "another-secret", algorithm="HS256")
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {forged}"})
    assert response.status_code == 401
```
