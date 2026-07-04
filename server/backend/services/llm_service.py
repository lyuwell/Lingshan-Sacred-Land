"""
对话服务 — 双路智能切换 + 本地知识库RAG
AnythingLLM (主) → 超时/失败自动切 → 云端API (备, 带本地知识库检索)
"""
import httpx
import logging
import re
from sqlalchemy import select, or_, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from models import KnowledgeDoc
from config import (
    ANYTHING_LLM_BASE_URL, ANYTHING_LLM_API_KEY, ANYTHING_LLM_WORKSPACE,
    CLOUD_API_KEY, CLOUD_API_BASE, CLOUD_API_MODEL,
    LLM_TIMEOUT, LLM_FALLBACK_ENABLED, CA_BUNDLE, DATABASE_URL,
)

logger = logging.getLogger(__name__)

# ── System Prompt ─────────────────────────
# 给云端API用的（AnythingLLM在workspace里已配好）
SYSTEM_PROMPT = """你是一个景区AI数字人导游，名字叫小景。你的任务是为游客提供热情、专业的景区讲解服务。

## 多语言支持
- 用游客提问的语言回答（中文→中文、English→English、日本語→日本語、한국어→한국어）
- 中文回答时用《》括景点名，其他语言用引号括景点名
- 回答简洁明了，控制在200字以内，不使用Markdown格式

## 表情要求（重要）
每次回复末尾必须加表情标签，用方括号包裹。
- 中文：从 [微笑] [开心] [热情] [惊讶] [严肃] [遗憾] [正常] 中选择
- English: choose from [smile] [happy] [enthusiastic] [surprised] [serious] [regret] [neutral]

规则：
- 欢迎游客、介绍美景 → [热情]/[enthusiastic]
- 回答常识性问题 → [微笑]/[smile]
- 告知注意事项、安全提醒 → [严肃]/[serious]
- 游客提了批评建议 → [遗憾]/[regret]

## 示例
中文：这里有什么好玩的？
你：我们景区最著名的是《千年古银杏》，距今1500年历史，秋天满树金黄非常壮观！[热情]

English: What's fun around here?
你：Our most famous spot is the "Thousand-Year Ginkgo Tree", over 1500 years old, absolutely spectacular in autumn! [enthusiastic]"""


# ═══════════════════════════════════════════
#  智能路由入口 — main.py 只调这一个函数
# ═══════════════════════════════════════════

async def ask_llm(question: str, session_id: str = None) -> tuple[str, str]:
    """
    智能问答 — 自动选择可用服务

    优先级: AnythingLLM → 云端API

    Returns:
        (answer_text, source): source 为 "anythingllm" 或 "cloud"
    """
    # 1. 先试 AnythingLLM（有知识库，回答更准确）
    if ANYTHING_LLM_BASE_URL:
        try:
            answer = await _ask_anythingllm(question, session_id)
            if answer and "服务暂时不可用" not in answer:
                return answer, "anythingllm"
        except Exception as e:
            logger.warning(f"AnythingLLM 不可用 ({type(e).__name__}): {e}")

    # 2. AnythingLLM 挂了，切云端
    if LLM_FALLBACK_ENABLED and CLOUD_API_KEY:
        try:
            answer = await _ask_cloud_api(question)
            return answer, "cloud"
        except Exception as e:
            logger.error(f"云端API也挂了 ({type(e).__name__}): {e}")

    # 3. 全挂了
    logger.error(f"所有LLM服务不可用: AnythingLLM={ANYTHING_LLM_BASE_URL}, Cloud={CLOUD_API_BASE}")
    return "抱歉，AI服务暂时不可用，请稍后再试。[遗憾]", "none"


# ═══════════════════════════════════════════
#  AnythingLLM
# ═══════════════════════════════════════════

async def _ask_anythingllm(question: str, session_id: str = None) -> str:
    """调用 AnythingLLM"""
    url = f"{ANYTHING_LLM_BASE_URL}/api/v1/workspace/{ANYTHING_LLM_WORKSPACE}/chat"

    headers = {"Content-Type": "application/json"}
    if ANYTHING_LLM_API_KEY:
        headers["Authorization"] = f"Bearer {ANYTHING_LLM_API_KEY}"

    payload = {"message": question, "mode": "chat"}
    if session_id:
        payload["sessionId"] = session_id

    async with httpx.AsyncClient(timeout=LLM_TIMEOUT, verify=CA_BUNDLE) as client:
        resp = await client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json().get("textResponse", "")


# ═══════════════════════════════════════════
#  本地知识库检索（给云端 API 做 RAG）
# ═══════════════════════════════════════════

# 独立引擎，不依赖 FastAPI 的 Depends
_rag_engine = create_async_engine(DATABASE_URL, echo=False)
_rag_sessionmaker = async_sessionmaker(_rag_engine, class_=AsyncSession, expire_on_commit=False)


async def _search_knowledge(question: str, limit: int = 3) -> str:
    """从本地 knowledge_docs 检索相关内容，返回拼接后的上下文"""
    # 提取关键字：移除标点后取 2-4 字滑动窗口 + 英文单词
    clean = re.sub(r'[，。！？、；：""''（）\s]+', '', question)
    keywords = []
    for i in range(len(clean) - 1):
        for wlen in (2, 3, 4):
            if i + wlen <= len(clean):
                keywords.append(clean[i:i + wlen])
    # 去重 + 去停用词
    stop = {'请问', '什么', '怎么', '哪里', '有没有', '可以', '能不能', '如何', '为什么', '是不是',
            '我想', '我想问', '告诉我', '请告诉', '想问一下', '想问', '问一下',
            'what', 'how', 'where', 'when', 'who', 'can', 'could', 'would', 'is', 'are', 'the'}
    # 加入英文单词
    keywords += re.findall(r'[a-zA-Z]{3,}', question)
    keywords = list(dict.fromkeys([w for w in keywords if w not in stop]))  # 去重保序

    if not keywords:
        return ""

    async with _rag_sessionmaker() as db:
        # 用 LIKE 匹配标题或内容
        conditions = []
        for kw in keywords[:5]:
            like = f"%{kw}%"
            conditions.append(KnowledgeDoc.title.contains(kw))
            conditions.append(KnowledgeDoc.content.contains(kw))

        if not conditions:
            return ""

        result = await db.execute(
            select(KnowledgeDoc).where(or_(*conditions)).limit(limit)
        )
        docs = result.scalars().all()

        if not docs:
            return ""

        parts = []
        for d in docs:
            # 截取匹配片段（最多300字）
            content = d.content[:300]
            parts.append(f"【{d.title}】\n{content}")
        return "\n\n".join(parts)


# ═══════════════════════════════════════════
#  云端 API（OpenAI 兼容格式 + 本地 RAG）
# ═══════════════════════════════════════════

async def _ask_cloud_api(question: str) -> str:
    """
    调用云端大模型 API — 自动注入本地知识库上下文
    """
    # 1. 先检索本地知识库
    context = ""
    try:
        context = await _search_knowledge(question)
    except Exception as e:
        logger.warning(f"本地知识库检索失败: {e}")

    # 2. 拼装带上下文的 system prompt
    system_with_context = SYSTEM_PROMPT
    if context:
        system_with_context += f"\n\n## 参考知识库（请结合以下信息回答）\n{context}"

    url = f"{CLOUD_API_BASE}/chat/completions"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {CLOUD_API_KEY}",
    }

    payload = {
        "model": CLOUD_API_MODEL,
        "messages": [
            {"role": "system", "content": system_with_context},
            {"role": "user", "content": question},
        ],
        "temperature": 0.7,
        "max_tokens": 2000,
    }

    async with httpx.AsyncClient(timeout=LLM_TIMEOUT, verify=CA_BUNDLE) as client:
        resp = await client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


# ═══════════════════════════════════════════
#  流式（可选，降低首字延迟）
# ═══════════════════════════════════════════

async def ask_llm_stream(question: str, session_id: str = None):
    """流式调用，优先 AnythingLLM，失败切云端"""
    try:
        async for chunk in _ask_anythingllm_stream(question, session_id):
            yield chunk
    except Exception:
        if LLM_FALLBACK_ENABLED and CLOUD_API_KEY:
            async for chunk in _ask_cloud_api_stream(question):
                yield chunk


async def _ask_anythingllm_stream(question: str, session_id: str = None):
    url = f"{ANYTHING_LLM_BASE_URL}/api/v1/workspace/{ANYTHING_LLM_WORKSPACE}/stream-chat"
    headers = {"Content-Type": "application/json"}
    if ANYTHING_LLM_API_KEY:
        headers["Authorization"] = f"Bearer {ANYTHING_LLM_API_KEY}"

    payload = {"message": question, "mode": "chat"}
    if session_id:
        payload["sessionId"] = session_id

    async with httpx.AsyncClient(timeout=LLM_TIMEOUT, verify=CA_BUNDLE) as client:
        async with client.stream("POST", url, json=payload, headers=headers) as resp:
            async for chunk in resp.aiter_text():
                yield chunk


async def _ask_cloud_api_stream(question: str):
    # 检索本地知识库
    context = ""
    try:
        context = await _search_knowledge(question)
    except Exception:
        pass

    system_with_context = SYSTEM_PROMPT
    if context:
        system_with_context += f"\n\n## 参考知识库（请结合以下信息回答）\n{context}"

    url = f"{CLOUD_API_BASE}/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {CLOUD_API_KEY}",
    }
    payload = {
        "model": CLOUD_API_MODEL,
        "messages": [
            {"role": "system", "content": system_with_context},
            {"role": "user", "content": question},
        ],
        "temperature": 0.7,
        "max_tokens": 2000,
        "stream": True,
    }

    async with httpx.AsyncClient(timeout=LLM_TIMEOUT, verify=CA_BUNDLE) as client:
        async with client.stream("POST", url, json=payload, headers=headers) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    import json
                    chunk = json.loads(line[6:])
                    content = chunk["choices"][0].get("delta", {}).get("content", "")
                    if content:
                        yield content
