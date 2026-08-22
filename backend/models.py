"""SQLAlchemy 数据模型。"""
from datetime import datetime
from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey
from database import Base


class User(Base):
    """用户表：登录 id + 基本信息。"""

    __tablename__ = "users"
    id = Column(Text, primary_key=True)  # 用户登录 id
    gender = Column(Text, nullable=False)  # male / female，必填
    nickname = Column(Text, nullable=False)  # 必填
    height = Column(Integer, nullable=True)  # 选填，cm
    weight = Column(Integer, nullable=True)  # 选填，kg
    age = Column(Integer, nullable=True)  # 选填
    education = Column(Text, nullable=True)  # 选填
    created_at = Column(DateTime, default=datetime.utcnow)


class Answer(Base):
    """用户回答表：每次在一个 choice 节点选择一个 option，一条记录。"""

    __tablename__ = "answers"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Text, ForeignKey("users.id"), nullable=False, index=True)
    game_id = Column(Text, nullable=False, index=True)  # 对应 json 文件名
    node_id = Column(Text, nullable=False, index=True)  # choice 节点 id
    option_id = Column(Text, nullable=False)  # 选择的选项 id
    created_at = Column(DateTime, default=datetime.utcnow)
