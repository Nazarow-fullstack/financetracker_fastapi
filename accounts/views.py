import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Response,Request
from .schemas import *
from sqlalchemy.orm import Session
from db_config import get_my_db
from .helpers import *
from .models import UserModel,SessionModel,BalanceModel,TransactionModel
from .permission import *

account_app = APIRouter()



@account_app.post("/register")
async def register_view(user_data:UserSchema,db:Session = Depends(get_my_db)):
    hashed_password = hash_password(user_data.password)
    user =  UserModel(username = user_data.username,email=user_data.email,password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return f'User created succesfully'



@account_app.post("/login")
async def login_view(user_data:LoginSchema,response:Response,db:Session = Depends(get_my_db)):
    user = authenticate(user_data.username,user_data.password)
    if not user:
        raise ValueError('Inxel odam nest')

    session_id = db.query(SessionModel).filter(SessionModel.user_id == user.id).first()

    if not session_id:
        token = str(uuid.uuid4())
        session = SessionModel(token=token,user_id=user.id)
        db.add(session)
        db.commit()

        response.set_cookie(key="session_key",value=token,httponly=True)

        return f'Loged succesfully'


@account_app.post("/logout",dependencies=[Depends(is_authenticated)])
async def logout_view(response:Response,request:Request,db:Session = Depends(get_my_db)):
    session_key = request.cookies.get("session_key")
    session = db.query(SessionModel).filter(SessionModel.token == session_key).first()
    
    if session:
        db.delete(session)
        db.commit()
        response.delete_cookie("session_key")
        return {"message": "User logged out"}
    return {"message":"Not logged in user"}


@account_app.get("/profile")
async def profile_view(request:Request,db:Session = Depends(get_my_db)):
    session_key = request.cookies.get("session_key")

    if not session_key:
        raise ValueError('Vi ne avtorizovanie')
    
    session = db.query(SessionModel).filter(SessionModel.token == session_key).first()

    if not session:
        raise ValueError('Vi ne avtorizovanie')
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()

    dct = {
        "id":user.id,
        "username":user.username,
        "email":user.email,
        "role":user.role
    }

    return dct





@account_app.get("/balance", dependencies=[Depends(is_authenticated)])
async def get_balance_view(request: Request, db: Session = Depends(get_my_db)):

    user = is_authenticated(request)
    balance = db.query(BalanceModel).filter(BalanceModel.user_id == user.id).first()

    if not balance:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="this account not exists.")

    return {"balance": balance.balance}



@account_app.post("/transaction", dependencies=[Depends(is_authenticated)])
async def create_transaction_view(
    transaction_data: TransactionSchema, 
    request: Request, 
    db: Session = Depends(get_my_db)
):
    user = is_authenticated(request)
    balance = db.query(BalanceModel).filter(BalanceModel.user_id == user.id).first()


    if not balance:
        balance = BalanceModel(user_id=user.id, balance=0)
        db.add(balance)
        db.commit()
        db.refresh(balance)


    if transaction_data.transaction_type == Choisetransactionenum.coming:
        balance.balance += transaction_data.amount
    elif transaction_data.transaction_type == Choisetransactionenum.consumption:
        if balance.balance < transaction_data.amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="you don't have enough money"
            )
        balance.balance -= transaction_data.amount

    new_transaction = TransactionModel(transaction_type=transaction_data.transaction_type,amount=transaction_data.amount,description=transaction_data.description,user_id=user.id)

    db.add(new_transaction)
    db.commit()
    db.refresh(balance)

    return {
        "message": "The operation successfully completed",
        "new_balance": balance.balance
    }




@account_app.get("/transactions", dependencies=[Depends(is_authenticated)])
async def get_transactions_view(request: Request, db: Session = Depends(get_my_db)):

    user = is_authenticated(request)
    transactions = db.query(TransactionModel).filter(TransactionModel.user_id == user.id).all()

    return transactions