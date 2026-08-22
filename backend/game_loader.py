"""游戏 JSON 文件加载工具（树状剧情结构）。

JSON 结构概览：
{
  "id": "...", "name": "...", "description": "...", "cover": "🎮",
  "start_node": "n1",
  "nodes": {
    "n1": {
      "type": "dialog",
      "speaker": {...}, "text": {...},
      "next": "n2"
    },
    "n2": {
      "type": "choice",
      "speaker": {...}, "text": {...},
      "options": [
        {"id":"A","text":{...},"next":"n3","match_point":true},
        {"id":"B","text":{...},"next":"n4","match_point":true}
      ]
    },
    "n5": {"type":"ending","ending_title":{...}}
  }
}

speaker/text/option.text/ending_title 可以是字符串（男女通用）或对象 {"male":"...","female":"..."}。
gender 参数决定最终返回哪个版本。
"""
import os
import json
from typing import Dict, List, Optional, Any

GAMES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "games")


def _resolve_field(value: Any, gender: Optional[str]) -> Any:
    """把字段值按性别解析为最终字符串。

    - 字符串：直接返回（男女通用）
    - 对象 {"male":..,"female":..}：返回对应性别，缺失则回退另一性别
    """
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        if gender in value:
            return value[gender]
        # 回退：取任一可用值
        for v in value.values():
            return v
    return value


def _resolve_node(node_id: str, node: Dict, gender: Optional[str]) -> Dict:
    """把单个节点的所有性别相关字段解析为最终字符串。"""
    resolved = {"id": node_id, "type": node["type"]}

    if node["type"] == "dialog":
        resolved["speaker"] = _resolve_field(node.get("speaker", ""), gender)
        resolved["text"] = _resolve_field(node.get("text", ""), gender)
        resolved["next"] = node.get("next")
    elif node["type"] == "choice":
        resolved["speaker"] = _resolve_field(node.get("speaker", ""), gender)
        resolved["text"] = _resolve_field(node.get("text", ""), gender)
        options = []
        for opt in node.get("options", []):
            options.append(
                {
                    "id": opt["id"],
                    "text": _resolve_field(opt.get("text", ""), gender),
                    "next": opt["next"],
                    "match_point": opt.get("match_point", False),
                }
            )
        resolved["options"] = options
    elif node["type"] == "ending":
        resolved["ending_title"] = _resolve_field(node.get("ending_title", ""), gender)

    return resolved


def list_games() -> List[Dict]:
    """返回所有游戏摘要。"""
    games = []
    if not os.path.isdir(GAMES_DIR):
        return games
    for fname in sorted(os.listdir(GAMES_DIR)):
        if not fname.endswith(".json"):
            continue
        path = os.path.join(GAMES_DIR, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            games.append(
                {
                    "id": data["id"],
                    "name": data["name"],
                    "description": data.get("description", ""),
                    "cover": data.get("cover", "🎮"),
                    "node_count": len(data.get("nodes", {})),
                }
            )
        except (json.JSONDecodeError, KeyError):
            continue
    return games


def get_game(game_id: str, gender: Optional[str] = None) -> Optional[Dict]:
    """读取单个游戏，并把所有节点按性别解析。返回包含 nodes 字典的完整游戏对象。"""
    path = os.path.join(GAMES_DIR, f"{game_id}.json")
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    resolved_nodes = {}
    for node_id, node in data.get("nodes", {}).items():
        resolved_nodes[node_id] = _resolve_node(node_id, node, gender)

    return {
        "id": data["id"],
        "name": data["name"],
        "description": data.get("description", ""),
        "cover": data.get("cover", "🎮"),
        "start_node": data.get("start_node"),
        "nodes": resolved_nodes,
    }


def get_game_raw(game_id: str) -> Optional[Dict]:
    """读取原始游戏数据（未做性别解析），供匹配逻辑用。"""
    path = os.path.join(GAMES_DIR, f"{game_id}.json")
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
