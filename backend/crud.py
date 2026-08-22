"""数据库操作函数（树状剧情结构）。"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

import models
import schemas


# ---------- 用户 ----------
def get_user(db: Session, user_id: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    db_user = models.User(
        id=user.id,
        gender=user.gender,
        nickname=user.nickname,
        height=user.height,
        weight=user.weight,
        age=user.age,
        education=user.education,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: str, data: schemas.UserUpdate) -> Optional[models.User]:
    db_user = get_user(db, user_id)
    if db_user is None:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)
    db.commit()
    db.refresh(db_user)
    return db_user


# ---------- 答案 ----------
def save_answers(db: Session, user_id: str, game_id: str, answers: List[schemas.AnswerItem]):
    """保存本局全部选择记录。同一用户对同一游戏可多次作答，每次都新增记录。"""
    for item in answers:
        db.add(
            models.Answer(
                user_id=user_id,
                game_id=game_id,
                node_id=item.node_id,
                option_id=item.option_id,
            )
        )
    db.commit()


def get_user_answers_for_game(db: Session, user_id: str, game_id: str) -> Dict[str, str]:
    """返回某用户某游戏最近一次的答案 {node_id: option_id}。

    取该用户该游戏最后一次提交：按 created_at 倒序，取每个 choice 节点最新一条。
    """
    rows = (
        db.query(models.Answer)
        .filter(and_(models.Answer.user_id == user_id, models.Answer.game_id == game_id))
        .order_by(models.Answer.created_at.desc())
        .all()
    )
    result: Dict[str, str] = {}
    for row in rows:
        if row.node_id not in result:
            result[row.node_id] = row.option_id
    return result


def get_all_answers_for_game(db: Session, game_id: str):
    """返回某游戏所有用户的答案，按 user_id 分组。

    {user_id: {node_id: option_id}}（每节点取最新一条）
    """
    rows = db.query(models.Answer).filter(models.Answer.game_id == game_id).all()
    grouped: Dict[str, Dict[str, str]] = {}
    for row in sorted(rows, key=lambda r: r.created_at):
        grouped.setdefault(row.user_id, {})[row.node_id] = row.option_id
    return grouped


# ---------- 匹配计算 ----------
def get_match_points(game_raw: Dict) -> List[str]:
    """从游戏原始数据中提取所有标记为 match_point 的 choice 节点 id 列表。"""
    points = []
    for node_id, node in game_raw.get("nodes", {}).items():
        if node.get("type") != "choice":
            continue
        for opt in node.get("options", []):
            if opt.get("match_point", False):
                points.append(node_id)
                break  # 同一节点有一个 match_point 选项即可算作匹配点
    return points
