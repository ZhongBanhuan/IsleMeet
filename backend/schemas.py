"""Pydantic 请求/响应模型。

游戏剧情采用树状（DAG）结构：
- dialog 节点：纯剧情，点击"继续"跳到 next
- choice 节点：选项分支，每个 option 指向各自的 next；标记 match_point 的选项参与匹配
- ending 节点：结局，剧情结束
- 合流：多个节点/选项的 next 指向同一节点 id 即可
"""
from typing import Optional, List
from pydantic import BaseModel, Field

# 匹配门槛：相似率达到此值才算"匹配成功"
MATCH_THRESHOLD = 66


# ---------- 用户相关 ----------
class UserCreate(BaseModel):
    id: str = Field(..., description="用户登录 id")
    gender: str = Field(..., description="male / female")
    nickname: str
    height: Optional[int] = None
    weight: Optional[int] = None
    age: Optional[int] = None
    education: Optional[str] = None


class UserUpdate(BaseModel):
    nickname: Optional[str] = None
    height: Optional[int] = None
    weight: Optional[int] = None
    age: Optional[int] = None
    education: Optional[str] = None


class UserOut(BaseModel):
    id: str
    gender: str
    nickname: str
    height: Optional[int] = None
    weight: Optional[int] = None
    age: Optional[int] = None
    education: Optional[str] = None

    class Config:
        from_attributes = True


# ---------- 登录相关 ----------
class LoginRequest(BaseModel):
    id: str


class LoginResponse(BaseModel):
    exists: bool
    gender: Optional[str] = None


# ---------- 游戏剧情节点 ----------
class OptionOut(BaseModel):
    id: str
    text: str  # 按性别填充后的选项文本
    next: str  # 指向下一节点 id
    match_point: bool = False  # 是否参与匹配比较


class NodeOut(BaseModel):
    id: str
    type: str  # dialog / choice / ending
    speaker: Optional[str] = None  # 按性别填充后的说话人
    text: Optional[str] = None  # 按性别填充后的对话文本（dialog/ending）
    next: Optional[str] = None  # dialog 节点的下一节点
    options: Optional[List[OptionOut]] = None  # choice 节点的选项
    ending_title: Optional[str] = None  # ending 节点的结局标题（按性别填充）


class GameSummary(BaseModel):
    id: str
    name: str
    description: str
    cover: str
    node_count: int


class GameDetail(BaseModel):
    id: str
    name: str
    description: str
    cover: str
    start_node: str  # 起始节点 id
    nodes: dict  # {node_id: NodeOut}


# ---------- 答案提交与匹配 ----------
class AnswerItem(BaseModel):
    """一次选择记录：在哪个 choice 节点选了哪个 option。"""

    node_id: str  # choice 节点 id
    option_id: str  # 选择的选项 id


class SubmitAnswersRequest(BaseModel):
    user_id: str
    answers: List[AnswerItem]


class MatchItem(BaseModel):
    user_id: str
    nickname: str
    gender: str
    match_percent: int  # 0-100，本次或最高相似率
    age: Optional[int] = None
    height: Optional[int] = None
    education: Optional[str] = None


class MatchesMatchItem(MatchItem):
    """匹配页每个异性的条目：带跨游戏统计。"""

    match_count: int = 0  # 在多少个游戏中达到门槛（匹配成功次数）
    avg_percent: int = 0  # 所有玩过共同游戏的平均相似率


class SubmitAnswersResponse(BaseModel):
    game_id: str
    matches: List[MatchItem]  # 所有异性匹配（按相似率降序）
    success_count: int = 0  # 本次达到门槛的异性数量


class MatchesResponse(BaseModel):
    user_id: str
    matches: List[MatchesMatchItem]  # 每个异性带 match_count + avg_percent
