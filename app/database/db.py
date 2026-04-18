from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import create_engine


# Database Section db.py
engine = create_engine('sqlite:///development.db', connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# End Database Section db.py

