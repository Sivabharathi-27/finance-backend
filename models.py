from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.sql import func

from database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id         = Column(Integer,  primary_key=True, index=True)
    title      = Column(String,   nullable=False)
    amount     = Column(Float,    nullable=False)
    category   = Column(String,   default="general")
    type       = Column(String,   default="expense")
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<Transaction {self.title}: {self.amount}>"
