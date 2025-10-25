from pydantic import BaseModel,field_validator,model_validator,EmailStr
from .models import Choisetransactionenum
from sqlalchemy import (Column, Integer, String, Date, ForeignKey, Table, Float,DateTime,DECIMAL)
from decimal import Decimal 
class UserSchema(BaseModel):
    username:str
    email:EmailStr
    
    role:str
    password:str
    confirm:str

    
    @model_validator(mode="before")
    def password(value):
        if value['password'] != value['confirm']:
            raise ValueError('Parol Ne sovpadaet')
        return value
    


class LoginSchema(BaseModel):
    username:str
    password:str


class TransactionSchema(BaseModel):
    transaction_type: Choisetransactionenum
    amount: Decimal
    description: str

class BalanceSchema(BaseModel):
    balance: Decimal