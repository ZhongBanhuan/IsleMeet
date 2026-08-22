"""认证路由：按 id 登录。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import schemas
import crud
from database import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=schemas.LoginResponse)
def login(req: schemas.LoginRequest, db: Session = Depends(get_db)):
    """传 {id}，返回 {exists, gender}。exists 为 false 时前端跳注册。"""
    user = crud.get_user(db, req.id)
    if user is None:
        return schemas.LoginResponse(exists=False, gender=None)
    return schemas.LoginResponse(exists=True, gender=user.gender)
