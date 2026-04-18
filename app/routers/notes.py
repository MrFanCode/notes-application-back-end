from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from schemas.note import NoteCreate, NoteListResponse, NoteResponse, NoteUpdate
from models.user import User
from models.note import Note
from routers.auth import get_current_active_user
from database.db import get_db


router = APIRouter(prefix='/user', tags=['User Notes CRUD'])


# Get all notes of an logged in user
@router.get('/notes', response_model=NoteListResponse)
def get_all_notes(current_user: User = Depends(get_current_active_user),limit: int = 10, offset: int = 0, db: Session = Depends(get_db)):
    query = db.query(Note).filter(Note.owner_id == current_user.id).order_by(Note.date_created.desc())

    total = db.query(func.count(Note.id)).filter(Note.owner_id == current_user.id).scalar()

    notes = query.offset(offset).limit(limit).all()


    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "data": notes
    }


# Get searched note of an logged in user
@router.post('/notes/{note_id}', response_model=NoteResponse)
def get_note(note_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Note not found'
        )
    
    if note.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Note not found'
        )
    
    return note
    

# Add note endpoint
@router.post('/notes', response_model=NoteResponse)
def create_note(note: NoteCreate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):

    if not db.query(User).filter(User.id == current_user.id).first():
        raise HTTPException(
            status_code=404,
            detail='User not found'
        )
    
    new_note = Note(
        title= note.title,
        context = note.context,
        owner_id = current_user.id
    )
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note



# Delete note endpoint
@router.delete('/notes/{note_id}', status_code=204)
def remove_note(note_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    note = db.get(Note, note_id)

    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Note not found'
        )
    
    if note.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Not authorized'
        )


    db.delete(note)
    db.commit()

    return



# Edit note endpoint
@router.patch('/notes/{note_id}')
def update_note(
    note_id: int,
    note_update: NoteUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    note = db.get(Note, note_id)

    # Check if the note exist
    if not note:
        raise HTTPException(
            status_code=404,
            detail='Note not found'
        )
    
    # Check if the note is owned by the user
    if note.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail='Not authorized'
        )
    
    update_data = note_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(note, key, value)
    
    db.commit()
    db.refresh(note)

    return note


