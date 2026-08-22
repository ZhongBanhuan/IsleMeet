"""数据库注入脚本：批量生成几十位玩家及其游戏记录。

设计目标：让任意真实玩家（无论怎么选）都能大概率匹配到异性。
- 每个 match_point 的每个选项都有多名异性玩家选过。
- 通过"覆盖所有 match_point 选项组合" + 随机补充，保证匹配度分布从高到低都有。

用法：
    cd backend
    python seed_data.py            # 注入（已存在的种子用户会跳过）
    python seed_data.py --reset    # 先清空再注入
"""
import os
import sys
import random
import itertools
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, engine, Base
import models
import game_loader

# 固定随机种子，保证可复现
random.seed(42)

# ---------- 种子数据池 ----------
MALE_NAMES = [
    "子轩", "浩然", "俊杰", "宇航", "泽宇", "明轩", "皓宇", "博文",
    "锦程", "嘉懿", "煜城", "懿轩", "烨伟", "苑博", "伟泽", "思远",
    "峻熙", "弘文", "熠彤", "鸿煊", "煜祺", "懿轩", "远航", "旭尧",
    "鸿涛", "伟祺", "荣轩", "越彬", "风桦", "驰", "睿渊", "楷瑞",
]
FEMALE_NAMES = [
    "梓萱", "欣怡", "可馨", "雨萱", "诗涵", "紫萱", "梦琪", "忆丹",
    "若枫", "笑寒", "瑾萱", "雅静", "玥婷", "梦洁", "雅芙", "思雨",
    "梦璐", "惠茜", "佳怡", "思琪", "婉婷", "雪琪", "曼柔", "语琴",
    "馨彤", "芳华", "若熙", "诗晴", "婉清", "芷若", "清韵", "凝安",
]

EDUCATIONS = ["大专", "本科", "硕士", "博士", "本科", "本科", "硕士"]
CITIES_HINT = ["", "", ""]  # 不强制


def random_basic_info(gender: str, idx: int, name: str):
    """生成随机基本信息。"""
    return {
        "height": random.randint(160, 185) if gender == "male" else random.randint(155, 175),
        "weight": random.randint(55, 85) if gender == "male" else random.randint(42, 65),
        "age": random.randint(20, 35),
        "education": random.choice(EDUCATIONS),
    }


def get_match_points(game_raw: dict):
    """返回 [(node_id, [option_ids])]，只含 match_point 节点。"""
    points = []
    for nid, node in game_raw["nodes"].items():
        if node["type"] != "choice":
            continue
        opts = [o["id"] for o in node.get("options", []) if o.get("match_point", False)]
        if opts:
            points.append((nid, opts))
    return points


def build_answer_combinations(match_points):
    """生成所有 match_point 选项组合（笛卡尔积）。

    返回 [{node_id: option_id}, ...]
    """
    node_ids = [nid for nid, _ in match_points]
    option_lists = [opts for _, opts in match_points]
    combos = []
    for combo in itertools.product(*option_lists):
        combos.append(dict(zip(node_ids, combo)))
    return combos


def get_full_answer_path(game_raw, combo):
    """根据 match_point 选择，走通整条剧情路径，补齐非匹配 choice 节点的随机选项。

    返回 [{node_id, option_id}, ...] 包含所有 choice 节点（含非匹配点）。
    """
    answers = []
    nodes = game_raw["nodes"]
    current = game_raw["start_node"]
    visited = set()
    while current and current not in visited:
        visited.add(current)
        node = nodes.get(current)
        if node is None:
            break
        if node["type"] == "ending":
            break
        if node["type"] == "dialog":
            current = node.get("next")
            continue
        if node["type"] == "choice":
            opts = node.get("options", [])
            if current in combo:
                # 匹配点：用指定选项
                chosen_id = combo[current]
                chosen = next((o for o in opts if o["id"] == chosen_id), opts[0])
            else:
                # 非匹配 choice：随机选
                chosen = random.choice(opts)
            answers.append({"node_id": current, "option_id": chosen["id"]})
            current = chosen.get("next")
    return answers


def seed(reset: bool = False):
    # 建表
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if reset:
        print("🧹 清空 answers / users ...")
        db.query(models.Answer).delete()
        db.query(models.User).delete()
        db.commit()
        # 删除非种子用户（id 以 seed_ 开头）更彻底
        db.query(models.User).filter(models.User.id.like("seed_%")).delete()
        db.query(models.Answer).filter(models.Answer.user_id.like("seed_%")).delete()
        db.commit()

    # 检查已存在的种子用户数
    existing = db.query(models.User).filter(models.User.id.like("seed_%")).count()
    if existing > 0 and not reset:
        print(f"⚠️  已存在 {existing} 个种子用户。如需重新注入请加 --reset")
        db.close()
        return

    # 三个游戏的匹配点
    games_info = {}
    for gid in ["first_date", "values", "lifestyle"]:
        raw = game_loader.get_game_raw(gid)
        mp = get_match_points(raw)
        combos = build_answer_combinations(mp)
        games_info[gid] = {"raw": raw, "match_points": mp, "combos": combos}
        print(f"📋 {gid}: {len(mp)} 个匹配点, {len(combos)} 种组合")

    total_users = 0
    total_answers = 0

    # 为每个性别生成玩家，覆盖所有组合 + 随机补充
    for gender, names in [("male", MALE_NAMES), ("female", FEMALE_NAMES)]:
        prefix = "seed_m" if gender == "male" else "seed_f"
        for i, name in enumerate(names):
            user_id = f"{prefix}_{i+1:02d}"
            # 已存在则跳过
            if db.query(models.User).filter(models.User.id == user_id).first():
                continue
            info = random_basic_info(gender, i, name)
            created = datetime.utcnow() - timedelta(days=random.randint(1, 90))
            user = models.User(
                id=user_id,
                gender=gender,
                nickname=name,
                height=info["height"],
                weight=info["weight"],
                age=info["age"],
                education=info["education"],
                created_at=created,
            )
            db.add(user)
            total_users += 1

            # 为该玩家在每个游戏注入答题记录
            for gid, ginfo in games_info.items():
                combos = ginfo["combos"]
                # 前 len(combos) 个玩家覆盖所有组合；之后的玩家随机选组合
                if i < len(combos):
                    combo = combos[i]
                else:
                    combo = random.choice(combos)

                full_path = get_full_answer_path(ginfo["raw"], combo)
                base_time = datetime.utcnow() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))
                for j, ans in enumerate(full_path):
                    db.add(
                        models.Answer(
                            user_id=user_id,
                            game_id=gid,
                            node_id=ans["node_id"],
                            option_id=ans["option_id"],
                            created_at=base_time + timedelta(seconds=j * 30),
                        )
                    )
                    total_answers += 1
        db.commit()

    db.close()
    print(f"\n✅ 注入完成：{total_users} 位玩家，{total_answers} 条答题记录")
    print(f"   每个性别约 {total_users // 2} 人，覆盖所有游戏的全部匹配点组合")


if __name__ == "__main__":
    reset = "--reset" in sys.argv
    seed(reset=reset)
