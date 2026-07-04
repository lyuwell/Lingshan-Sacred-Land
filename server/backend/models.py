"""
SQLAlchemy 数据模型
4张表支撑全部功能
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float, Boolean
from database import Base


class Interaction(Base):
    """游客交互记录 — 支撑：感受度报告 + 数据大屏"""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), index=True, comment="游客会话ID")
    question = Column(Text, nullable=False, comment="游客问题/输入")
    answer = Column(Text, nullable=False, comment="AI回答")
    emotion = Column(String(10), default="正常", comment="提取的表情标签")
    sentiment = Column(String(10), default="neutral", comment="positive/neutral/negative")
    response_time_ms = Column(Integer, default=0, comment="响应耗时(毫秒)")
    language = Column(String(5), default="zh", comment="语言 zh/en/ja/ko")
    conversation_type = Column(String(20), default="chat", comment="chat/vision/voice")
    created_at = Column(DateTime, default=datetime.now, index=True, comment="创建时间")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class DigitalHumanConfig(Base):
    """数字人配置 — 支撑：形象管理"""
    __tablename__ = "digital_human_config"

    id = Column(Integer, primary_key=True, autoincrement=True)
    config_key = Column(String(50), unique=True, nullable=False, comment="配置键")
    config_value = Column(JSON, nullable=False, comment="配置值(JSON)")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 预设配置键: appearance, voice, persona


class ScenicSpot(Base):
    """景点信息 — 支撑：知识库 + 路线推荐"""
    __tablename__ = "scenic_spots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="景点名称")
    description = Column(Text, comment="景点介绍")
    category = Column(String(30), index=True, comment="分类：自然风光/历史遗迹/文化体验/休闲娱乐/美食购物")
    tags = Column(JSON, comment="标签列表，如['古建筑','佛教','唐朝']")
    recommended_duration = Column(Integer, default=30, comment="建议游玩时长(分钟)")
    difficulty = Column(String(10), default="easy", comment="easy/medium/hard")
    route_order = Column(Integer, default=0, comment="推荐路线排序")
    created_at = Column(DateTime, default=datetime.now)


class FAQStats(Base):
    """热门问答统计 — 支撑：数据大屏热门问题"""
    __tablename__ = "faq_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question = Column(Text, nullable=False, comment="问题文本")
    normalized_question = Column(Text, comment="归一化后的问题（合并相似问法）")
    count = Column(Integer, default=1, comment="被问次数")
    category = Column(String(30), comment="问题类别")
    last_asked = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class KnowledgeDoc(Base):
    """知识库文档 — 支撑：知识库管理"""
    __tablename__ = "knowledge_docs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="文档标题")
    content = Column(Text, nullable=False, comment="文档内容（讲解词/文史资料/常见问答等）")
    category = Column(String(30), index=True, comment="分类：讲解词/文史资料/常见问答/其他")
    tags = Column(JSON, comment="标签列表")
    source = Column(String(200), comment="来源")
    word_count = Column(Integer, default=0, comment="字数统计")
    anythingllm_doc_id = Column(String(100), comment="同步到 AnythingLLM 的文档ID")
    created_at = Column(DateTime, default=datetime.now, index=True)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Broadcast(Base):
    """景区广播 — 支撑：景区动态与广播发布"""
    __tablename__ = "broadcasts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content = Column(Text, nullable=False, comment="广播内容")
    repeat_count = Column(Integer, default=3, comment="重复播报次数")
    speed = Column(Integer, default=60, comment="滚动速度(秒)")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
