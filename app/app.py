from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import auth
from routers import notes
from routers import profile
from database.db import engine, Base


app = FastAPI(title="Auth & DB added Notes backend")


origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173" # Add more frontend address here
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*']
)


app.include_router(auth.router)
app.include_router(notes.router)
app.include_router(profile.router)

@app.on_event('startup')
def on_startup():
    Base.metadata.create_all(bind=engine)



@app.get('/health')
def server_health_check():
    return {'running': True, 'message': 'server is running'}



from models.user import User
from database.db import get_db
from fastapi import Depends
from sqlalchemy.orm import Session
from typing import List
from schemas.user import UserResponse
# Get all notes of an logged in user
@app.get('/', response_model=List[UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()

    return users


