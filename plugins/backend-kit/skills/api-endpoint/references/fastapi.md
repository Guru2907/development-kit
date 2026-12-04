# Endpoint pattern: FastAPI + Pydantic v2 + SQLAlchemy 2

A reference shape, not code to paste blindly. Match the project's existing names, folders and dependencies (`get_db`, `get_current_user`). If an API here does not match the installed version, look it up before using it.

## Schemas

```python
# app/schemas/note.py
from pydantic import BaseModel, ConfigDict, Field


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(default="", max_length=10_000)


class NoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    body: str
```

## Service

```python
# app/services/notes.py
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Note
from app.schemas.note import NoteCreate


def create_note(db: Session, owner_id: int, data: NoteCreate) -> Note:
    note = Note(owner_id=owner_id, **data.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def get_note(db: Session, owner_id: int, note_id: int) -> Note | None:
    # Filtering by owner_id here is what stops user A reading user B's note.
    return db.scalar(select(Note).where(Note.id == note_id, Note.owner_id == owner_id))


def list_notes(db: Session, owner_id: int, limit: int, offset: int) -> list[Note]:
    query = (
        select(Note)
        .where(Note.owner_id == owner_id)
        .order_by(Note.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(query))
```

## Route

```python
# app/routers/notes.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db
from app.models import User
from app.schemas.note import NoteCreate, NoteRead
from app.services import notes

router = APIRouter(prefix="/api/notes", tags=["notes"])


@router.post("", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def create_note(
    data: NoteCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return notes.create_note(db, user.id, data)


@router.get("/{note_id}", response_model=NoteRead)
def read_note(
    note_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    note = notes.get_note(db, user.id, note_id)
    if note is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Note not found")
    return note


@router.get("", response_model=list[NoteRead])
def list_notes(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return notes.list_notes(db, user.id, limit, offset)
```

Register it once: `app.include_router(notes.router)` in the app module.

## Test setup

An in-memory SQLite database shared across connections, with the app's `get_db` overridden.

```python
# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.deps import get_db
from app.main import app


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()
```

Add an `auth_headers` fixture that creates a user and returns `{"Authorization": "Bearer <token>"}` using the project's own token function, and a second one for another user.

## Tests

```python
# tests/test_notes.py
def test_create_note_returns_201_and_the_note(client, auth_headers):
    response = client.post("/api/notes", json={"title": "First"}, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["title"] == "First"


def test_create_note_rejects_empty_title(client, auth_headers):
    response = client.post("/api/notes", json={"title": ""}, headers=auth_headers)
    assert response.status_code == 422


def test_create_note_requires_auth(client):
    response = client.post("/api/notes", json={"title": "First"})
    assert response.status_code == 401


def test_read_missing_note_returns_404(client, auth_headers):
    response = client.get("/api/notes/999999", headers=auth_headers)
    assert response.status_code == 404


def test_read_another_users_note_returns_404(client, auth_headers, other_auth_headers):
    created = client.post("/api/notes", json={"title": "Mine"}, headers=auth_headers)
    response = client.get(f"/api/notes/{created.json()['id']}", headers=other_auth_headers)
    assert response.status_code == 404
```

## Notes

- FastAPI answers a failed Pydantic validation with 422 by default. If the project maps validation errors to 400 in its error handler, test for 400.
- Whether a missing token gives 401 or 403 depends on the security dependency the project uses. Check what the project returns and make it 401 if it is not.
- For an async project (`AsyncSession`), the same shape applies with `await db.scalar(...)` and `async def`. Follow whichever the project already uses; do not mix.
