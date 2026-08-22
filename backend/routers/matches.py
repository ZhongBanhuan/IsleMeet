"""匹配路由：跨游戏聚合某用户匹配到的所有异性，每人带统计。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import schemas
import crud
import game_loader
from database import get_db

router = APIRouter(prefix="/api/matches", tags=["matches"])


def _compute_percent(my_answers, other_answers, match_node_ids, total_points):
    """计算两个用户在某游戏上的相似率。"""
    if total_points == 0:
        return 0
    same = sum(
        1
        for nid in match_node_ids
        if my_answers.get(nid) is not None
        and my_answers.get(nid) == other_answers.get(nid)
    )
    return round(same / total_points * 100)


@router.get("/{user_id}", response_model=schemas.MatchesResponse)
def get_matches(user_id: str, db: Session = Depends(get_db)):
    """返回该用户在所有玩过的游戏中匹配到的异性信息块。

    每个异性条目包含：
    - match_count: 在多少个游戏中达到门槛（≥ MATCH_THRESHOLD）
    - avg_percent: 所有共同游戏的平均相似率
    - match_percent: 最高一次相似率（用于排序展示）

    只返回 match_count >= 1 的异性（至少在一个游戏中匹配成功）。
    """
    user = crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")

    all_games = game_loader.list_games()
    threshold = schemas.MATCH_THRESHOLD

    # {other_user_id: {"percents": [..], "user": User}}
    other_stats: dict = {}

    for game_summary in all_games:
        game_raw = game_loader.get_game_raw(game_summary["id"])
        if game_raw is None:
            continue
        match_node_ids = crud.get_match_points(game_raw)
        total_points = len(match_node_ids)
        if total_points == 0:
            continue

        my_answers = crud.get_user_answers_for_game(db, user_id, game_summary["id"])
        if not my_answers:
            continue  # 该用户没玩过这个游戏，跳过

        all_answers = crud.get_all_answers_for_game(db, game_summary["id"])
        for other_user_id, other_answers in all_answers.items():
            if other_user_id == user_id:
                continue
            other_user = crud.get_user(db, other_user_id)
            if other_user is None or other_user.gender == user.gender:
                continue
            percent = _compute_percent(my_answers, other_answers, match_node_ids, total_points)
            if other_user_id not in other_stats:
                other_stats[other_user_id] = {"percents": [], "user": other_user}
            other_stats[other_user_id]["percents"].append(percent)

    # 构造结果：只保留至少一个游戏达到门槛的异性
    matches = []
    for other_user_id, info in other_stats.items():
        percents = info["percents"]
        match_count = sum(1 for p in percents if p >= threshold)
        if match_count == 0:
            continue  # 没有任何游戏达到门槛，不展示
        avg_percent = round(sum(percents) / len(percents)) if percents else 0
        best_percent = max(percents) if percents else 0
        u = info["user"]
        matches.append(
            schemas.MatchesMatchItem(
                user_id=u.id,
                nickname=u.nickname,
                gender=u.gender,
                match_percent=best_percent,
                match_count=match_count,
                avg_percent=avg_percent,
                age=u.age,
                height=u.height,
                education=u.education,
            )
        )

    # 按匹配成功次数降序，再按平均相似率降序
    matches.sort(key=lambda m: (m.match_count, m.avg_percent), reverse=True)
    return schemas.MatchesResponse(user_id=user_id, matches=matches)
