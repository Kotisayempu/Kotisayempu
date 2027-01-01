# backend/app/main.py
import os
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File as UploadFileType
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from pathlib import Path
import shutil
import uuid

from . import models, schemas, database, config
from .routers import auth

# ----------------------------------------------------------------------
# FastAPI app creation
# ----------------------------------------------------------------------
app = FastAPI(
    title="Expense Tracker – Personal Content Vault",
    description="Full‑stack app with JWT auth, MySQL, and file storage.",
    version="0.1.0",
)

# ----------------------------------------------------------------------
# CORS – allow the Vite dev server (http://localhost:5173) to call the API
# ----------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # In production replace with your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------------------------------------
# Include routers
# ----------------------------------------------------------------------
app.include_router(auth.router)

# ----------------------------------------------------------------------
# Dependency for extracting the current user from the JWT token
# ----------------------------------------------------------------------
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(database.get_db),
) -> models.User:
    """
    Re‑use the same logic from auth router but without circular import.
    """
    from jose import JWTError, jwt

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, config.settings.JWT_SECRET, algorithms=[config.settings.JWT_ALGORITHM])
        user_id: int = int(payload.get("sub"))
        if user_id is None:
            raise credentials_exception
    except (JWTError, ValueError):
        raise credentials_exception

    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if user is None:
        raise credentials_exception
    return user


# ----------------------------------------------------------------------
# File storage configuration
# ----------------------------------------------------------------------
UPLOAD_ROOT = Path(__file__).resolve().parent.parent / "uploaded_files"
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)   # create if missing


def _store_file(file: UploadFile) -> tuple[str, int]:
    """
    Saves the uploaded file to disk.
    Returns (stored_filename, size_in_bytes)
    """
    ext = Path(file.filename).suffix
    stored_name = f"{uuid.uuid4().hex}{ext}"
    dest_path = UPLOAD_ROOT / stored_name

    # Write file in chunks (async not needed for small uploads)
    with dest_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    size = dest_path.stat().st_size
    return stored_name, size


# ----------------------------------------------------------------------
# Dashboard endpoint – returns all notes & files for the logged‑in user
# ----------------------------------------------------------------------
@app.get("/dashboard", response_model=schemas.DashboardData)
async def get_dashboard(
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(database.get_db),
):
    notes_res = await db.execute(select(models.Note).where(models.Note.user_id == current_user.id))
    notes = notes_res.scalars().all()

    files_res = await db.execute(select(models.File).where(models.File.user_id == current_user.id))
    files = files_res.scalars().all()

    return schemas.DashboardData(
        notes=[schemas.NoteRead.from_orm(n) for n in notes],
        files=[schemas.FileRead.from_orm(f) for f in files],
    )


# ----------------------------------------------------------------------
# Note CRUD
# ----------------------------------------------------------------------
@app.post("/notes", response_model=schemas.NoteRead, status_code=status.HTTP_201_CREATED)
async def create_note(
    note_in: schemas.NoteCreate,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(database.get_db),
):
    note = models.Note(user_id=current_user.id, title=note_in.title, content=note_in.content)
    db.add(note)
    await db.commit()
    await db.refresh(note)
    return schemas.NoteRead.from_orm(note)


@app.put("/notes/{note_id}", response_model=schemas.NoteRead)
async def update_note(
    note_id: int,
    note_in: schemas.NoteCreate,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(database.get_db),
):
    result = await db.execute(select(models.Note).where(models.Note.id == note_id, models.Note.user_id == current_user.id))
    note = result.scalars().first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    note.title = note_in.title
    note.content = note_in.content
    await db.commit()
    await db.refresh(note)
    return schemas.NoteRead.from_orm(note)


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: int,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(database.get_db),
):
    result = await db.execute(select(models.Note).where(models.Note.id == note_id, models.Note.user_id == current_user.id))
    note = result.scalars().first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    await db.delete(note)
    await db.commit()
    return None


# ----------------------------------------------------------------------
# File upload endpoint
# ----------------------------------------------------------------------
@app.post("/files", response_model=schemas.FileRead, status_code=status.HTTP_201_CREATED)
async def upload_file(
    uploaded_file: UploadFile = File(...),
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(database.get_db),
):
    stored_name, size = _store_file(uploaded_file)

    file_record = models.File(
        user_id=current_user.id,
        filename=stored_name,
        original_name=uploaded_file.filename,
        mime_type=uploaded_file.content_type or "application/octet-stream",
        size=size,
    )
    db.add(file_record)
    await db.commit()
    await db.refresh(file_record)
    return schemas.FileRead.from_orm(file_record)


# ----------------------------------------------------------------------
# File download endpoint (returns the raw file)
# ----------------------------------------------------------------------
@app.get("/files/{file_id}")
async def download_file(
    file_id: int,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(database.get_db),
):
    result = await db.execute(select(models.File).where(models.File.id == file_id, models.File.user_id == current_user.id))
    file_rec = result.scalars().first()
    if not file_rec:
        raise HTTPException(status_code=404, detail="File not found")

    file_path = UPLOAD_ROOT / file_rec.filename
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Stored file missing")

    return FileResponse(
        path=file_path,
        media_type=file_rec.mime_type,
        filename=file_rec.original_name,
    )


# ----------------------------------------------------------------------
# File delete endpoint
# ----------------------------------------------------------------------
@app.delete("/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(
    file_id: int,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(database.get_db),
):
    result
