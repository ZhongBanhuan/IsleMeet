"""游戏路由：列表、详情、提交答案并匹配。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import schemas
import crud
import game_loader
from database import get_db

router = APIRouter(prefix="/api/games", tags=["games"])


def _require_user(db: Session, user_id: str):
    user = crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


@router.get("", response_model=list[schemas.GameSummary])
def list_games():
    """返回所有游戏摘要。"""
    return game_loader.list_games()


@router.get("/{game_id}")
def get_game(game_id: str, gender: str = None):
    """返回单个游戏详情（含解析后的节点）。gender 决定男女视角。"""
    game = game_loader.get_game(game_id, gender=gender)
    if game is None:
        raise HTTPException(status_code=404, detail="游戏不存在")
    return game


@router.post("/{game_id}/answers", response_model=schemas.SubmitAnswersResponse)
def submit_answers(
    game_id: str,
    req: schemas.SubmitAnswersRequest,
    db: Session = Depends(get_db),
):
    """提交本局所有选择，保存并计算与异性用户的匹配度。

    匹配逻辑：
    1. 取出游戏中所有标记 match_point 的 choice 节点。
    2. 取出当前用户本次选择。
    3. 遍历所有异性用户对同一游戏的选择，计算在每个匹配点上的选择是否一致。
    4. match_percent = 一致数 / 匹配点总数 * 100。
    5. 按匹配度降序返回。
    """
    user = _require_user(db, req.user_id)

    # 保存答案
    crud.save_answers(db, req.user_id, game_id, req.answers)

    # 取匹配点
    game_raw = game_loader.get_game_raw(game_id)
    if game_raw is None:
        raise HTTPException(status_code=404, detail="游戏不存在")
    match_node_ids = crud.get_match_points(game_raw)
    total_points = len(match_node_ids)

    # 当前用户本次选择 {node_id: option_id}
    my_answers = {a.node_id: a.option_id for a in req.answers}

    # 所有用户对同一游戏的答案
    all_answers = crud.get_all_answers_for_game(db, game_id)

    matches = []
    for other_user_id, other_answers in all_answers.items():
        if other_user_id == req.user_id:
            continue
        other_user = crud.get_user(db, other_user_id)
        if other_user is None or other_user.gender == user.gender:
            continue  # 只匹配异性
        if total_points == 0:
            percent = 0
        else:
            same = sum(
                1
                for nid in match_node_ids
                if my_answers.get(nid) is not None
                and my_answers.get(nid) == other_answers.get(nid)
            )
            percent = round(same / total_points * 100)
        matches.append(
            schemas.MatchItem(
                user_id=other_user.id,
                nickname=other_user.nickname,
                gender=other_user.gender,
                match_percent=percent,
                age=other_user.age,
                height=other_user.height,
                education=other_user.education,
            )
        )

    # 按匹配度降序，取前 20
    matches.sort(key=lambda m: m.match_percent, reverse=True)
    top_matches = matches[:20]

    # 达到门槛的数量
    success_count = sum(1 for m in top_matches if m.match_percent >= schemas.MATCH_THRESHOLD)

    return schemas.SubmitAnswersResponse(
        game_id=game_id,
        matches=top_matches,
        success_count=success_count,
    )
