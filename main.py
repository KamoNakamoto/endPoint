from fastapi import FastAPI
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from routers import comments
import models, auth

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(comments.router)

# Регистрация
@app.post("/auth/register")
def register(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == form.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    user = models.User(
        username=form.username,
        hashed_password=auth.hash_password(form.password)
    )
    db.add(user)
    db.commit()
    return {"message": "Registered"}

# Логин — возвращает JWT токен
@app.post("/auth/token")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form.username).first()
    if not user or not auth.verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = auth.create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}