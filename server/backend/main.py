"""
FastAPI 主入口 — 景区导览AI数字人后端
所有路由统一注册，调度各服务模块
"""
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime

import asyncio
import json
from fastapi import FastAPI, Depends, Query
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession

from config import APP_HOST, APP_PORT, TTS_OUTPUT_DIR, ADMIN_USERNAME, ADMIN_PASSWORD
from database import init_db, get_db
from models import Interaction, FAQStats, ScenicSpot, Broadcast
from schemas import (
    ChatRequest, ChatResponse, VisionRequest, VisionResponse,
    DigitalHumanConfigOut, DigitalHumanConfigUpdate,
    ScenicSpotIn, ScenicSpotOut, RecommendRequest,
)
from services.llm_service import ask_llm, ask_llm_stream
from services.tts_service import text_to_speech, detect_language
from services.vision_service import recognize_spot
from services.emotion_parser import parse_emotion, get_sentiment
from services.digital_human_service import get_config, update_config, get_available_profiles
from services.report_service import get_sentiment_report, get_attention_report, get_service_suggestions
from services.dashboard_service import (
    get_overview, get_satisfaction_trend, get_hourly_traffic, get_popular_questions,
    get_service_summary
)
from services.recommendation_service import recommend_route


# ── 应用生命周期 ──────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时：建表 + 写入默认数据
    await init_db()
    # 可以通过 DI 获取 db 来写种子数据，但这里用简单方式
    import os
    os.makedirs(TTS_OUTPUT_DIR, exist_ok=True)
    yield


app = FastAPI(
    title="景区导览AI数字人 API",
    description="中国软件杯第十五届 A5 赛题后端服务",
    version="1.0.0",
    lifespan=lifespan,
)

# ── 中间件 ──────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 简易 Token 鉴权 ──────────────────────
import secrets
admin_tokens = set()

def verify_admin_token(token: str) -> bool:
    return token in admin_tokens

from fastapi import Header, HTTPException

async def admin_auth(x_admin_token: str = Header(None)):
    if not x_admin_token or not verify_admin_token(x_admin_token):
        raise HTTPException(status_code=401, detail="未登录或登录已过期")
    return True

# ── Admin 鉴权中间件 ──────────────────────
from fastapi import Request
from fastapi.responses import JSONResponse

@app.middleware("http")
async def admin_auth_middleware(request: Request, call_next):
    # 鉴权已关闭，所有操作免登录
    return await call_next(request)


# ── 管理员登录 ──────────────────────────
from pydantic import BaseModel as PydanticBase

class LoginRequest(PydanticBase):
    username: str
    password: str

@app.post("/api/admin/login", tags=["系统"])
async def admin_login(req: LoginRequest):
    """管理员登录，返回 token"""
    if req.username == ADMIN_USERNAME and req.password == ADMIN_PASSWORD:
        token = secrets.token_hex(32)
        admin_tokens.add(token)
        return {"ok": True, "token": token}
    return {"ok": False, "error": "用户名或密码错误"}

@app.post("/api/admin/logout", tags=["系统"])
async def admin_logout(x_admin_token: str = Header("")):
    """退出登录"""
    admin_tokens.discard(x_admin_token)
    return {"ok": True}


# ── 静态文件服务（TTS语音文件）────────────
import os
os.makedirs(TTS_OUTPUT_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


# ═══════════════════════════════════════════
#  游客端 API
# ═══════════════════════════════════════════

@app.post("/api/chat", response_model=ChatResponse, tags=["游客端"])
async def chat(req: ChatRequest, db: AsyncSession = Depends(get_db)):
    """
    核心对话接口

    流程：文字 → AnythingLLM → 提取表情 → TTS语音 → 返回
    每次对话自动记录到数据库，支撑报告和大屏
    """
    session_id = req.session_id or uuid.uuid4().hex[:16]
    start_time = time.time()

    # 0. 检测语言
    lang = req.lang if req.lang and req.lang != "auto" else detect_language(req.text)

    # 1. 调 LLM 获取回答
    raw_answer, llm_source = await ask_llm(req.text, session_id)

    # 2. 提取表情标签 + 纯净文字
    emotion, clean_text = parse_emotion(raw_answer, output_lang="zh")

    # 3. 文字转语音（自动匹配音色）
    voice_preset = req.voice_preset or None
    audio_url = await text_to_speech(clean_text, preset=voice_preset, lang=lang)

    # 4. 计算响应耗时
    response_time = int((time.time() - start_time) * 1000)

    # 5. 记录交互到数据库
    sentiment = get_sentiment(emotion)
    interaction = Interaction(
        session_id=session_id,
        question=req.text,
        answer=clean_text,
        emotion=emotion,
        sentiment=sentiment,
        response_time_ms=response_time,
        language=lang,
        conversation_type="chat",
    )
    db.add(interaction)

    # 6. 更新 FAQ 统计
    from sqlalchemy import select as sql_select
    from sqlalchemy import func
    # 查找是否有相似问题
    stmt = sql_select(FAQStats).where(FAQStats.normalized_question == req.text.strip())
    result = await db.execute(stmt)
    faq = result.scalar_one_or_none()

    if faq:
        faq.count += 1
        faq.last_asked = datetime.now()
    else:
        faq = FAQStats(
            question=req.text,
            normalized_question=req.text.strip(),
            count=1,
            category=_guess_category(req.text),
        )
        db.add(faq)

    await db.commit()

    return ChatResponse(
        text=clean_text,
        emotion=emotion,
        audio_url=audio_url,
        session_id=session_id,
        language=lang,
    )


@app.post("/api/chat/stream", tags=["游客端"])
async def chat_stream(req: ChatRequest):
    """
    流式对话 — LLM边生成、TTS边合成、前端边播放
    大幅降低等待延迟，3秒内出声音
    """
    session_id = req.session_id or uuid.uuid4().hex[:16]
    lang = req.lang if req.lang and req.lang != "auto" else detect_language(req.text)
    voice_preset = req.voice_preset or None

    async def event_stream():
        full_text = ""
        sentence_buffer = ""
        # 句子结束符（中英文）
        SENTENCE_END = {"。", "！", "？", ".", "!", "?", "\n"}

        try:
            # 流式调 LLM
            async for chunk in ask_llm_stream(req.text, session_id):
                full_text += chunk
                sentence_buffer += chunk

                # 先发送文字块
                yield f"data: {json.dumps({'type': 'text', 'content': chunk}, ensure_ascii=False)}\n\n"

                # 检测到一个完整句子 → 立即生成语音
                if chunk and chunk[-1] in SENTENCE_END and len(sentence_buffer.strip()) > 5:
                    try:
                        audio_url = await text_to_speech(sentence_buffer.strip(), preset=voice_preset, lang=lang)
                        yield f"data: {json.dumps({'type': 'audio', 'url': audio_url}, ensure_ascii=False)}\n\n"
                    except Exception:
                        pass  # TTS失败不影响文字流
                    sentence_buffer = ""

            # 处理最后剩余文字
            if sentence_buffer.strip():
                try:
                    audio_url = await text_to_speech(sentence_buffer.strip(), lang=lang)
                    yield f"data: {json.dumps({'type': 'audio', 'url': audio_url}, ensure_ascii=False)}\n\n"
                except Exception:
                    pass

            # 提取表情 + 发结束信号
            from services.emotion_parser import parse_emotion
            emotion, clean_full = parse_emotion(full_text)
            yield f"data: {json.dumps({'type': 'done', 'emotion': emotion, 'session_id': session_id, 'language': lang}, ensure_ascii=False)}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)[:200]}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )


@app.post("/api/vision", response_model=VisionResponse, tags=["游客端"])
async def vision(req: VisionRequest, db: AsyncSession = Depends(get_db)):
    """
    拍照识景接口

    流程：图片base64 → Ollama qwen2.5-vl → 识别景点 → 返回讲解
    """
    session_id = req.session_id or uuid.uuid4().hex[:16]
    start_time = time.time()

    # 调视觉模型识别
    result = await recognize_spot(req.image_base64)

    # 记录交互
    response_time = int((time.time() - start_time) * 1000)
    interaction = Interaction(
        session_id=session_id,
        question="[拍照识景]",
        answer=result.get("description", ""),
        emotion="正常" if result.get("is_scenic") else "遗憾",
        sentiment="neutral" if result.get("is_scenic") else "negative",
        response_time_ms=response_time,
        conversation_type="vision",
    )
    db.add(interaction)
    await db.commit()

    return VisionResponse(
        spot_name=result.get("spot_name", ""),
        description=result.get("description", ""),
        confidence=result.get("confidence", "低"),
    )


@app.get("/api/spots", tags=["游客端"])
async def list_spots(db: AsyncSession = Depends(get_db)):
    """获取所有景点列表"""
    from sqlalchemy import select as sql_select
    result = await db.execute(sql_select(ScenicSpot).order_by(ScenicSpot.route_order))
    spots = result.scalars().all()
    return [
        ScenicSpotOut(
            id=s.id, name=s.name, description=s.description,
            category=s.category, tags=s.tags or [],
            recommended_duration=s.recommended_duration, difficulty=s.difficulty
        )
        for s in spots
    ]


@app.get("/api/recommend", tags=["游客端"])
async def recommend(
    preferences: str = Query("", description="偏好标签，逗号分隔，如 历史,美食"),
    duration: int = Query(120, description="计划游玩时长(分钟)"),
    difficulty: str = Query("easy", description="体力等级 easy/medium/hard"),
    db: AsyncSession = Depends(get_db),
):
    """个性化路线推荐"""
    pref_list = [p.strip() for p in preferences.split(",") if p.strip()] if preferences else []
    return await recommend_route(db, pref_list, duration, difficulty)


# ═══════════════════════════════════════════
#  管理后台 — 数字人形象管理
# ═══════════════════════════════════════════

@app.get("/api/admin/digital-human/config", response_model=DigitalHumanConfigOut, tags=["数字人管理"])
async def get_digital_human_config(db: AsyncSession = Depends(get_db)):
    """获取数字人当前配置（外观/声音/人设）"""
    return await get_config(db)


@app.put("/api/admin/digital-human/config", response_model=DigitalHumanConfigOut, tags=["数字人管理"])
async def update_digital_human_config(update: DigitalHumanConfigUpdate, db: AsyncSession = Depends(get_db)):
    """更新数字人配置"""
    return await update_config(db, update)


@app.get("/api/admin/digital-human/profiles", tags=["数字人管理"])
async def get_profiles():
    """获取可用外观/声音/表情列表（供前端下拉框用）"""
    return get_available_profiles()


# ═══════════════════════════════════════════
#  管理后台 — 游客感受度报告
# ═══════════════════════════════════════════

@app.get("/api/admin/reports/sentiment", tags=["游客报告"])
async def sentiment_report(
    period: str = Query("week", description="day/week/month"),
    db: AsyncSession = Depends(get_db),
):
    """游客情感趋势报告"""
    return await get_sentiment_report(db, period)


@app.get("/api/admin/reports/attention", tags=["游客报告"])
async def attention_report(
    period: str = Query("week"),
    db: AsyncSession = Depends(get_db),
):
    """游客关注点分析报告"""
    return await get_attention_report(db, period)


@app.get("/api/admin/reports/suggestions", tags=["游客报告"])
async def service_suggestions(db: AsyncSession = Depends(get_db)):
    """AI服务改进建议（基于交互数据分析）"""
    return await get_service_suggestions(db)


# ═══════════════════════════════════════════
#  管理后台 — 数据大屏
# ═══════════════════════════════════════════

@app.get("/api/admin/dashboard/overview", tags=["数据大屏"])
async def dashboard_overview(db: AsyncSession = Depends(get_db)):
    """核心运营数据概览（今日/本周服务人次、满意度等）"""
    return await get_overview(db)


@app.get("/api/admin/dashboard/summary", tags=["数据大屏"])
async def dashboard_summary(db: AsyncSession = Depends(get_db)):
    """服务总结：累计服务游客数、回答数、一句话总结"""
    return await get_service_summary(db)


@app.get("/api/admin/dashboard/satisfaction-trend", tags=["数据大屏"])
async def dashboard_satisfaction(
    days: int = Query(7, description="统计天数"),
    db: AsyncSession = Depends(get_db),
):
    """满意度趋势图数据"""
    return await get_satisfaction_trend(db, days)


@app.get("/api/admin/dashboard/hourly-traffic", tags=["数据大屏"])
async def dashboard_hourly(db: AsyncSession = Depends(get_db)):
    """今日各时段人流量分布"""
    return await get_hourly_traffic(db)


@app.get("/api/admin/dashboard/popular-questions", tags=["数据大屏"])
async def dashboard_popular(
    limit: int = Query(10, description="返回条数"),
    db: AsyncSession = Depends(get_db),
):
    """热门问答 TOP N"""
    return await get_popular_questions(db, limit)


# ═══════════════════════════════════════════
#  管理后台 — 景点管理
# ═══════════════════════════════════════════

@app.post("/api/admin/spots", tags=["景点管理"])
async def add_spot(spot: ScenicSpotIn, db: AsyncSession = Depends(get_db)):
    """添加景点"""
    new_spot = ScenicSpot(
        name=spot.name,
        description=spot.description,
        category=spot.category,
        tags=spot.tags,
        recommended_duration=spot.recommended_duration,
        difficulty=spot.difficulty,
    )
    db.add(new_spot)
    await db.commit()
    await db.refresh(new_spot)
    return {"id": new_spot.id, "message": "景点已添加"}


@app.delete("/api/admin/spots/{spot_id}", tags=["景点管理"])
async def delete_spot(spot_id: int, db: AsyncSession = Depends(get_db)):
    """删除景点"""
    from sqlalchemy import select as sql_select
    result = await db.execute(sql_select(ScenicSpot).where(ScenicSpot.id == spot_id))
    spot = result.scalar_one_or_none()
    if not spot:
        return {"error": "景点不存在"}
    await db.delete(spot)
    await db.commit()
    return {"message": "景点已删除"}


# ═══════════════════════════════════════════
#  管理后台 — 知识库管理
# ═══════════════════════════════════════════

from services.knowledge_service import (
    list_docs, create_doc, update_doc as update_knowledge_doc,
    delete_doc as delete_knowledge_doc, get_doc_detail,
    sync_to_anythingllm, get_stats as get_knowledge_stats,
)
from schemas import KnowledgeDocIn, KnowledgeDocOut, BroadcastIn, BroadcastOut


@app.get("/api/admin/knowledge", tags=["知识库管理"])
async def api_list_knowledge(
    category: str = Query(None, description="按分类筛选"),
    keyword: str = Query(None, description="关键词搜索"),
    db: AsyncSession = Depends(get_db),
):
    """获取知识库文档列表（支持分类筛选+关键词搜索）"""
    return await list_docs(db, category, keyword)


@app.get("/api/admin/knowledge/stats", tags=["知识库管理"])
async def api_knowledge_stats(db: AsyncSession = Depends(get_db)):
    """知识库统计（文档总数、总字数）"""
    return await get_knowledge_stats(db)


@app.get("/api/admin/knowledge/{doc_id}", response_model=KnowledgeDocOut, tags=["知识库管理"])
async def api_get_knowledge_doc(doc_id: int, db: AsyncSession = Depends(get_db)):
    """获取单个文档详情"""
    doc = await get_doc_detail(db, doc_id)
    if not doc:
        return {"error": "文档不存在"}
    return doc


@app.post("/api/admin/knowledge", tags=["知识库管理"])
async def api_create_knowledge(doc: KnowledgeDocIn, db: AsyncSession = Depends(get_db)):
    """新建知识库文档（讲解词/文史资料/常见问答等）"""
    return await create_doc(db, doc)


@app.put("/api/admin/knowledge/{doc_id}", tags=["知识库管理"])
async def api_update_knowledge(doc_id: int, doc: KnowledgeDocIn, db: AsyncSession = Depends(get_db)):
    """更新知识库文档"""
    result = await update_knowledge_doc(db, doc_id, doc)
    if not result:
        return {"error": "文档不存在"}
    return result


@app.delete("/api/admin/knowledge/{doc_id}", tags=["知识库管理"])
async def api_delete_knowledge(doc_id: int, db: AsyncSession = Depends(get_db)):
    """删除知识库文档"""
    success = await delete_knowledge_doc(db, doc_id)
    if not success:
        return {"error": "文档不存在"}
    return {"ok": True, "message": "文档已删除"}


@app.post("/api/admin/knowledge/{doc_id}/sync", tags=["知识库管理"])
async def api_sync_knowledge(doc_id: int, db: AsyncSession = Depends(get_db)):
    """同步文档到 AnythingLLM（嵌入知识库）"""
    return await sync_to_anythingllm(db, doc_id)


# ═══════════════════════════════════════════
#  景点实时人数
# ═══════════════════════════════════════════
import time as time_module

# 内存计数器: { spot_name: { count, last_ping } }
spot_visitor_counts = {}
SPOT_COORDS = {
    "灵山大佛": (120.1000, 31.4280),
    "灵山梵宫": (120.0970, 31.4260),
    "九龙灌浴": (120.1010, 31.4240),
    "降魔浮雕": (120.0960, 31.4270),
    "阿育王柱": (120.0985, 31.4230),
    "慈恩塔": (120.0990, 31.4290),
    "天下第一掌": (120.1015, 31.4255),
    "曼龙飞塔": (120.1030, 31.4220),
    "五智门": (120.0980, 31.4280),
    "百子戏弥勒": (120.0955, 31.4245),
    "祥符禅寺": (120.0995, 31.4255),
}
VISITOR_TIMEOUT = 1800  # 30分钟无心跳视为离开

def _find_nearest_spot(lng, lat):
    best, best_dist = "景区大门", float("inf")
    for name, (slng, slat) in SPOT_COORDS.items():
        d = (lng - slng) ** 2 + (lat - slat) ** 2
        if d < best_dist:
            best, best_dist = name, d
    return best

@app.post("/api/visitor/ping", tags=["景点人数"])
async def visitor_ping(lat: float = 0, lng: float = 0):
    """游客 GPS 心跳上报"""
    spot = _find_nearest_spot(lng, lat)
    now = time_module.time()
    if spot not in spot_visitor_counts:
        spot_visitor_counts[spot] = {"count": 0, "last_ping": now}
    spot_visitor_counts[spot]["count"] += 1
    spot_visitor_counts[spot]["last_ping"] = now
    # 清理过期游客
    for s in list(spot_visitor_counts.keys()):
        if now - spot_visitor_counts[s]["last_ping"] > VISITOR_TIMEOUT:
            spot_visitor_counts[s]["count"] = max(0, spot_visitor_counts[s]["count"] - 1)
    return {"ok": True, "spot": spot}


@app.get("/api/admin/spot-visitors", tags=["景点人数"])
async def get_spot_visitors():
    """获取各景点实时人数"""
    now = time_module.time()
    result = {}
    for name in SPOT_COORDS:
        entry = spot_visitor_counts.get(name, {"count": 0, "last_ping": 0})
        if now - entry["last_ping"] > VISITOR_TIMEOUT:
            entry["count"] = 0
        result[name] = entry["count"]
    # 确保所有已知景点都在
    for name in SPOT_COORDS:
        if name not in result:
            result[name] = 0
    return result


# ═══════════════════════════════════════════
#  景区广播（游客端 + 管理端）
# ═══════════════════════════════════════════

@app.get("/api/broadcasts", tags=["景区广播"])
async def api_get_broadcasts(db: AsyncSession = Depends(get_db)):
    """获取当前生效的广播列表（游客端用）"""
    from sqlalchemy import select as sql_select
    result = await db.execute(
        sql_select(Broadcast).where(Broadcast.is_active == True).order_by(Broadcast.updated_at.desc())
    )
    broadcasts = result.scalars().all()
    return [b.to_dict() for b in broadcasts]


@app.get("/api/admin/broadcasts", tags=["景区广播"])
async def api_admin_list_broadcasts(db: AsyncSession = Depends(get_db)):
    """管理端：获取全部广播列表"""
    from sqlalchemy import select as sql_select
    result = await db.execute(sql_select(Broadcast).order_by(Broadcast.updated_at.desc()))
    return [b.to_dict() for b in result.scalars().all()]


@app.post("/api/admin/broadcasts", tags=["景区广播"])
async def api_create_broadcast(req: BroadcastIn, db: AsyncSession = Depends(get_db)):
    """管理端：新建广播"""
    bc = Broadcast(content=req.content, repeat_count=req.repeat_count, speed=req.speed)
    db.add(bc)
    await db.commit()
    await db.refresh(bc)
    return bc.to_dict()


@app.put("/api/admin/broadcasts/{bc_id}", tags=["景区广播"])
async def api_update_broadcast(bc_id: int, req: BroadcastIn, db: AsyncSession = Depends(get_db)):
    """管理端：更新广播"""
    from sqlalchemy import select as sql_select
    result = await db.execute(sql_select(Broadcast).where(Broadcast.id == bc_id))
    bc = result.scalar_one_or_none()
    if not bc:
        return {"error": "广播不存在"}
    bc.content = req.content
    bc.repeat_count = req.repeat_count
    bc.speed = req.speed
    await db.commit()
    return bc.to_dict()


@app.delete("/api/admin/broadcasts/{bc_id}", tags=["景区广播"])
async def api_delete_broadcast(bc_id: int, db: AsyncSession = Depends(get_db)):
    """管理端：删除广播"""
    from sqlalchemy import select as sql_select
    result = await db.execute(sql_select(Broadcast).where(Broadcast.id == bc_id))
    bc = result.scalar_one_or_none()
    if not bc:
        return {"error": "广播不存在"}
    await db.delete(bc)
    await db.commit()
    return {"ok": True}


@app.put("/api/admin/broadcasts/{bc_id}/toggle", tags=["景区广播"])
async def api_toggle_broadcast(bc_id: int, db: AsyncSession = Depends(get_db)):
    """管理端：启用/禁用广播"""
    from sqlalchemy import select as sql_select
    result = await db.execute(sql_select(Broadcast).where(Broadcast.id == bc_id))
    bc = result.scalar_one_or_none()
    if not bc:
        return {"error": "广播不存在"}
    bc.is_active = not bc.is_active
    await db.commit()
    return bc.to_dict()


# ═══════════════════════════════════════════
#  健康检查
# ═══════════════════════════════════════════

@app.get("/api/health", tags=["系统"])
async def health():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


# ── OpenAI 兼容接口（供 Live2D 数字人平台接入）──
from pydantic import BaseModel as PydanticBase2

class OpenAIMessage(PydanticBase2):
    role: str
    content: str

class OpenAIRequest(PydanticBase2):
    model: str = "lingshan"
    messages: list[OpenAIMessage]

@app.post("/v1/chat/completions", tags=["AI接口"])
async def openai_chat(req: OpenAIRequest):
    """OpenAI 兼容接口 — light4ai Live2D 数字人通过此接口对话"""
    user_msg = req.messages[-1].content if req.messages else ""
    raw_answer, source = await ask_llm(user_msg, "live2d")
    emotion, clean_text = parse_emotion(raw_answer)
    return {
        "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
        "object": "chat.completion",
        "created": int(datetime.now().timestamp()),
        "model": req.model,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": clean_text}, "finish_reason": "stop"}],
    }

@app.get("/v1/models", tags=["AI接口"])
async def openai_models():
    """模型列表"""
    return {"object": "list", "data": [{"id": "lingshan", "object": "model"}]}


# ── 辅助函数 ──────────────────────────────
def _guess_category(question: str) -> str:
    """根据问题关键词猜测类别"""
    category_keywords = {
        "历史": ["历史", "年代", "古代", "朝代", "什么时候建的"],
        "文化": ["文化", "传说", "故事", "民俗", "典故"],
        "路线": ["路线", "怎么走", "多远", "多久", "怎么去"],
        "票务": ["票价", "门票", "多少钱", "开放时间", "预约", "几点开门"],
        "餐饮": ["吃的", "餐厅", "美食", "小吃", "有什么好吃的"],
        "住宿": ["住宿", "酒店", "民宿", "住哪里", "住"],
        "交通": ["停车", "公交", "地铁", "自驾", "打车"],
        "景点": ["景点", "好玩", "好看", "有什么", "推荐"],
    }
    for cat, keywords in category_keywords.items():
        if any(kw in question for kw in keywords):
            return cat
    return "其他"


# ── 启动入口 ──────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=APP_HOST, port=APP_PORT, reload=True)
