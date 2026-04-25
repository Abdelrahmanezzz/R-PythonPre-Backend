from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.database.session import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)
    author = Column(String(200), nullable=False)
    isbn = Column(String(50), unique=True, nullable=False)

    total_copies = Column(Integer, nullable=False)
    available_copies = Column(Integer, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)