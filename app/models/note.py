from database.db import Base
from sqlalchemy.orm import relationship
from sqlalchemy import Integer, String, DateTime, Column, ForeignKey, func

class Note(Base):

    __tablename__ = "notes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    context = Column(String, nullable=False)

    owner_id = Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)

    date_created = Column(DateTime(timezone=True), server_default=func.now())
    date_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    owner = relationship('User', back_populates='notes')

