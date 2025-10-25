from sqlalchemy import (Column, Integer, String, Date, ForeignKey, Table, Float,DateTime,DECIMAL)
from sqlalchemy.orm import relationship, DeclarativeBase
import uuid
from enum import Enum
from datetime import datetime
from sqlalchemy import Enum as SqlEnum

class BaseModel(DeclarativeBase):
    pass

class UserModel(BaseModel):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String, nullable=False)

    
    user_session = relationship("SessionModel", back_populates="user")
    user_balance = relationship("BalanceModel", back_populates="user")
    user_transaction = relationship("TransactionModel", back_populates="user")

    def __repr__(self):
        return f"user {self.username}"



class SessionModel(BaseModel):
    __tablename__ = "sessions_table"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    token = Column(String, unique=True, nullable=False, default=str(uuid.uuid4()))
    created_at = Column(DateTime, default=datetime.now)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    user = relationship("UserModel", back_populates="user_session")





class BalanceModel(BaseModel):
    __tablename__ = "balance"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    balance = Column(DECIMAL(10,2))
    created_at = Column(DateTime, default=datetime.now)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    user = relationship("UserModel", back_populates="user_balance")


class Choisetransactionenum(Enum):
    coming = 'comming'
    consumption = 'consumption'
    

class TransactionModel(BaseModel):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    transaction_type = Column(SqlEnum(Choisetransactionenum), nullable=False)
    amount = Column(DECIMAL(10,2))
    transaction_date = Column(DateTime, default=datetime.now)
    description = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))


    user = relationship("UserModel", back_populates="user_transaction")