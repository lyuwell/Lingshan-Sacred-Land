"""
知识库管理服务
文档 CRUD + 同步到 AnythingLLM
"""
import re
import httpx
import logging
from datetime import datetime
from sqlalchemy import select as sql_select, func
from sqlalchemy.ext.asyncio import AsyncSession
from models import KnowledgeDoc
from config import ANYTHING_LLM_BASE_URL, ANYTHING_LLM_API_KEY, ANYTHING_LLM_WORKSPACE, CA_BUNDLE
from schemas import KnowledgeDocIn, KnowledgeDocOut

logger = logging.getLogger(__name__)


# ── CRUD ──────────────────────────────

async def list_docs(db: AsyncSession, category: str = None, keyword: str = None) -> list[KnowledgeDocOut]:
    """获取文档列表，支持分类筛选和关键词搜索"""
    stmt = sql_select(KnowledgeDoc).order_by(KnowledgeDoc.updated_at.desc())
    if category:
        stmt = stmt.where(KnowledgeDoc.category == category)
    if keyword:
        stmt = stmt.where(KnowledgeDoc.title.contains(keyword) | KnowledgeDoc.content.contains(keyword))

    result = await db.execute(stmt)
    docs = result.scalars().all()
    return [KnowledgeDocOut(
        id=d.id, title=d.title, content=d.content,
        category=d.category, tags=d.tags or [],
        source=d.source, word_count=d.word_count,
        anythingllm_doc_id=d.anythingllm_doc_id,
        created_at=d.created_at.isoformat() if d.created_at else None,
        updated_at=d.updated_at.isoformat() if d.updated_at else None,
    ) for d in docs]


async def create_doc(db: AsyncSession, data: KnowledgeDocIn) -> KnowledgeDocOut:
    """新建文档"""
    doc = KnowledgeDoc(
        title=data.title,
        content=data.content,
        category=data.category or "其他",
        tags=data.tags or [],
        source=data.source,
        word_count=len(data.content),
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return KnowledgeDocOut(
        id=doc.id, title=doc.title, content=doc.content,
        category=doc.category, tags=doc.tags or [],
        source=doc.source, word_count=doc.word_count,
        anythingllm_doc_id=doc.anythingllm_doc_id,
        created_at=doc.created_at.isoformat() if doc.created_at else None,
        updated_at=doc.updated_at.isoformat() if doc.updated_at else None,
    )


async def update_doc(db: AsyncSession, doc_id: int, data: KnowledgeDocIn) -> KnowledgeDocOut:
    """更新文档"""
    result = await db.execute(sql_select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        return None

    doc.title = data.title
    doc.content = data.content
    doc.category = data.category or doc.category
    doc.tags = data.tags or doc.tags
    doc.source = data.source
    doc.word_count = len(data.content)
    doc.updated_at = datetime.now()
    # 内容变了，AnythingLLM 同步标记失效
    if doc.anythingllm_doc_id:
        doc.anythingllm_doc_id = None

    await db.commit()
    await db.refresh(doc)
    return KnowledgeDocOut(
        id=doc.id, title=doc.title, content=doc.content,
        category=doc.category, tags=doc.tags or [],
        source=doc.source, word_count=doc.word_count,
        anythingllm_doc_id=doc.anythingllm_doc_id,
        created_at=doc.created_at.isoformat() if doc.created_at else None,
        updated_at=doc.updated_at.isoformat() if doc.updated_at else None,
    )


async def delete_doc(db: AsyncSession, doc_id: int) -> bool:
    """删除文档"""
    result = await db.execute(sql_select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        return False

    # 如果已同步到 AnythingLLM，也删掉那边的
    if doc.anythingllm_doc_id and ANYTHING_LLM_BASE_URL:
        try:
            await _delete_from_anythingllm(doc.anythingllm_doc_id)
        except Exception as e:
            logger.warning(f"删除 AnythingLLM 文档失败: {e}")

    await db.delete(doc)
    await db.commit()
    return True


async def get_doc_detail(db: AsyncSession, doc_id: int) -> KnowledgeDocOut:
    """获取单个文档详情"""
    result = await db.execute(sql_select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        return None
    return KnowledgeDocOut(
        id=doc.id, title=doc.title, content=doc.content,
        category=doc.category, tags=doc.tags or [],
        source=doc.source, word_count=doc.word_count,
        anythingllm_doc_id=doc.anythingllm_doc_id,
        created_at=doc.created_at.isoformat() if doc.created_at else None,
        updated_at=doc.updated_at.isoformat() if doc.updated_at else None,
    )


# ── 同步到 AnythingLLM ──────────────────

async def sync_to_anythingllm(db: AsyncSession, doc_id: int) -> dict:
    """将文档推送到 AnythingLLM workspace"""
    result = await db.execute(sql_select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        return {"ok": False, "error": "文档不存在"}

    if not ANYTHING_LLM_BASE_URL:
        return {"ok": False, "error": "AnythingLLM 未配置"}

    try:
        # 如果之前同步过，先删旧的
        if doc.anythingllm_doc_id:
            await _delete_from_anythingllm(doc.anythingllm_doc_id)

        # 嵌入并上传文档
        embed_id = await _embed_to_anythingllm(doc.title, doc.content, doc.category)
        doc.anythingllm_doc_id = embed_id
        await db.commit()

        return {"ok": True, "anythingllm_doc_id": embed_id}
    except Exception as e:
        logger.error(f"同步到 AnythingLLM 失败: {e}")
        return {"ok": False, "error": str(e)[:200]}


async def _embed_to_anythingllm(title: str, content: str, category: str = None) -> str:
    """
    将文本上传到 AnythingLLM workspace（存入向量库）
    使用 /api/v1/document/raw-text 接口，直接存为文档
    """
    url = f"{ANYTHING_LLM_BASE_URL}/api/v1/document/raw-text"
    headers = {"Content-Type": "application/json"}
    if ANYTHING_LLM_API_KEY:
        headers["Authorization"] = f"Bearer {ANYTHING_LLM_API_KEY}"

    full_text = f"# {title}\n\n{content}"
    payload = {
        "textContent": full_text,
        "title": title,
    }

    async with httpx.AsyncClient(timeout=30, verify=CA_BUNDLE) as client:
        resp = await client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        result = resp.json()
        # 返回文档在 AnythingLLM 中的 location/ID
        doc_location = result.get("location") or result.get("id") or f"doc-{hash(title) & 0xFFFF}"
        return doc_location


async def _delete_from_anythingllm(doc_location: str):
    """从 AnythingLLM 删除文档"""
    # doc_location 格式通常是 "custom-documents/xxx.json"
    url = f"{ANYTHING_LLM_BASE_URL}/api/v1/document/{doc_location}"
    headers = {}
    if ANYTHING_LLM_API_KEY:
        headers["Authorization"] = f"Bearer {ANYTHING_LLM_API_KEY}"

    async with httpx.AsyncClient(timeout=10, verify=CA_BUNDLE) as client:
        resp = await client.delete(url, headers=headers)
        resp.raise_for_status()


async def get_stats(db: AsyncSession) -> dict:
    """知识库统计"""
    result = await db.execute(sql_select(
        func.count(KnowledgeDoc.id),
        func.sum(KnowledgeDoc.word_count),
    ))
    total, total_words = result.one()
    return {
        "total_docs": total or 0,
        "total_words": total_words or 0,
    }
