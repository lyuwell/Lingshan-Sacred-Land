"""
Pydantic 请求/响应模型
定义所有API的输入输出格式
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ── 对话相关 ─────────────────────────────
class ChatRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000, description="用户输入文本")
    session_id: Optional[str] = Field(None, description="游客会话ID，用于关联上下文")
    lang: Optional[str] = Field(None, description="语言代码 auto/zh/en/ja/ko，不传则自动检测")
    voice_preset: Optional[str] = Field(None, description="音色预设 young_monk/teen_monk")


class ChatResponse(BaseModel):
    text: str = Field(..., description="AI回答文字")
    emotion: str = Field("正常", description="表情标签")
    audio_url: str = Field("", description="TTS语音文件URL")
    session_id: str = Field("", description="会话ID")
    language: str = Field("zh", description="检测到的语言 zh/en/ja/ko")
    spots_mentioned: List[str] = Field(default_factory=list, description="回答中提到的景点")


# ── 拍照识景 ─────────────────────────────
class VisionRequest(BaseModel):
    """图片以base64传入"""
    image_base64: str = Field(..., description="图片的base64编码")
    session_id: Optional[str] = None


class VisionResponse(BaseModel):
    spot_name: str = Field("", description="识别出的景点名")
    description: str = Field("", description="景点讲解内容")
    confidence: str = Field("", description="识别置信度 高/中/低")


# ── 数字人配置 ───────────────────────────
class AppearanceConfig(BaseModel):
    model: str = Field("haru", description="Live2D模型名")
    clothing: str = Field("default", description="服装风格")
    skin: str = Field("default", description="肤色/外观主题")


class VoiceConfig(BaseModel):
    tts_preset: str = Field("young_monk", description="音色预设 young_monk")
    speed: float = Field(1.0, ge=0.5, le=2.0, description="语速倍率(备用)")
    pitch: float = Field(0.0, ge=-20, le=20, description="音调偏移Hz(备用)")


class PersonaConfig(BaseModel):
    name: str = Field("小景", description="数字人名称")
    role: str = Field("导游", description="角色")
    greeting: str = Field("欢迎来到景区！请问有什么可以帮您？", description="欢迎语")
    personality: str = Field("热情、专业、耐心", description="性格描述")


class DigitalHumanConfigOut(BaseModel):
    appearance: AppearanceConfig
    voice: VoiceConfig
    persona: PersonaConfig
    emotions: List[str] = Field(default_factory=list)


class DigitalHumanConfigUpdate(BaseModel):
    appearance: Optional[AppearanceConfig] = None
    voice: Optional[VoiceConfig] = None
    persona: Optional[PersonaConfig] = None


# ── 景点 ─────────────────────────────────
class ScenicSpotIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str = ""
    category: str = "自然风光"
    tags: List[str] = Field(default_factory=list)
    recommended_duration: int = 30
    difficulty: str = "easy"


class ScenicSpotOut(BaseModel):
    id: int
    name: str
    description: str
    category: str
    tags: List[str]
    recommended_duration: int
    difficulty: str


# ── 路线推荐 ─────────────────────────────
class RecommendRequest(BaseModel):
    preferences: List[str] = Field(default_factory=list, description="偏好标签，如['历史','美食']")
    duration: int = Field(120, description="计划游玩时长(分钟)")
    difficulty: str = Field("easy", description="体力要求 easy/medium/hard")


class RecommendRoute(BaseModel):
    route_name: str
    spots: List[ScenicSpotOut]
    total_duration: int
    description: str


# ── 报告相关 ─────────────────────────────
class SentimentReport(BaseModel):
    period: str = Field(..., description="day/week/month")
    total_interactions: int
    positive_ratio: float
    neutral_ratio: float
    negative_ratio: float
    emotion_distribution: dict  # {"微笑": 10, "热情": 8, ...}
    trend_data: List[dict]      # [{"date":"2026-06-01","positive":20,"negative":3}, ...]


class AttentionReport(BaseModel):
    period: str
    top_categories: List[dict]   # [{"category":"历史遗迹","count":30}, ...]
    top_questions: List[dict]    # [{"question":"...","count":15}, ...]
    suggested_topics: List[str]  # 建议补充/更新的知识库内容


class ServiceSuggestion(BaseModel):
    suggestions: List[dict]      # [{"type":"知识库","content":"...","priority":"高"}, ...]
    generated_at: datetime


# ── 数据大屏 ─────────────────────────────
class DashboardOverview(BaseModel):
    today_visitors: int
    today_interactions: int
    week_interactions: int
    avg_response_time_ms: int
    avg_satisfaction: float       # 0-100
    positive_ratio: float


class DashboardTrend(BaseModel):
    dates: List[str]
    satisfaction_scores: List[float]
    interaction_counts: List[int]


class DashboardHourly(BaseModel):
    hours: List[str]              # ["08:00","09:00",...]
    counts: List[int]


class DashboardPopular(BaseModel):
    questions: List[dict]         # [{"question":"...","count":25}, ...]


# ── 知识库管理 ───────────────────────────
class KnowledgeDocIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="文档标题")
    content: str = Field(..., min_length=1, description="文档内容")
    category: Optional[str] = Field("其他", description="分类：讲解词/文史资料/常见问答/其他")
    tags: List[str] = Field(default_factory=list, description="标签")
    source: Optional[str] = Field(None, description="来源")


class KnowledgeDocOut(BaseModel):
    id: int
    title: str
    content: str
    category: str
    tags: List[str]
    source: Optional[str] = None
    word_count: int = 0
    anythingllm_doc_id: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


# ── 景区广播 ─────────────────────────────
class BroadcastIn(BaseModel):
    content: str = Field(..., min_length=1, max_length=500, description="广播内容")
    repeat_count: int = Field(3, ge=1, le=10, description="重复播报次数")
    speed: int = Field(60, ge=10, le=300, description="滚动速度(秒)，越小越快")


class BroadcastOut(BaseModel):
    id: int
    content: str
    repeat_count: int
    speed: int
    is_active: bool
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
