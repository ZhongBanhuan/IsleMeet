"""用户路由：创建/查询/更新。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import schemas
import crud
from database import get_db

router = APIRouter(prefix="/api/users", tags=["users"])


@router.post("", response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """创建新用户。若 id 已存在则报错。"""
    if crud.get_user(db, user.id) is not None:
        raise HTTPException(status_code=400, detail="用户 id 已存在")
    return crud.create_user(db, user)


@router.get("/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: str, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


@router.put("/{user_id}", response_model=schemas.UserOut)
def update_user(user_id: str, data: schemas.UserUpdate, db: Session = Depends(get_db)):
    user = crud.update_user(db, user_id, data)
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user
