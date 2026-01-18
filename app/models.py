from .database import Base
from sqlalchemy import Column, Integer, String

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable = False)
    profile_url = Column(String, nullable = True, default="/uploads/defaults/default.png")