# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

中国软件杯第十五届 A5 赛题 — 灵山胜境景区导览 AI 数字人系统，全栈项目。

## 启动命令

```bash
# 前端 (Vite dev server, 端口 5173)
npm run dev

# 后端 (FastAPI, 端口 8000)
cd server/backend
pip install -r requirements.txt
python main.py
```

- 游客端: `http://localhost:5173/`
- 管理后台: `http://localhost:5173/admin` (admin / lingshan2026)
- API 文档: `http://localhost:8000/docs`

## 系统架构

```text
Browser (Vue 3 + Vite)
  ├─ /api/*  →  Vite proxy  →  FastAPI (:8000)
  ├─ /static/*  →  Vite proxy  →  StaticFiles (:8000/static)
  └─ /models/*  →  Vite public/ directory

Backend (:8000)
  ├─ main.py        FastAPI 路由 (30+ endpoints)
  ├─ config.py      所有配置和 API Key
  ├─ database.py    SQLite + SQLAlchemy async
  ├─ models.py      Interaction, FAQStats, ScenicSpot, KnowledgeDoc, Broadcast
  └─ services/
       ├─ llm_service.py     AnythingLLM(主) → 云端API(备)
       ├─ tts_service.py     Edge-TTS 语音合成
       ├─ vision_service.py  通义千问VL(主) → Ollama(备)
       └─ knowledge_service.py  CRUD + 同步到 AnythingLLM
```

### LLM 对话链路

```
用户消息 → POST /api/chat
  → ask_llm()
    → AnythingLLM (localhost:3001)     [失败时]
    → 云端 API (config.CLOUD_API_*)    [DeepSeek, OpenAI 兼容格式]
    → Edge-TTS 生成语音文件
    → 返回 ChatResponse (text, emotion, audio_url)
```

### 2D 数字人

- 库: `oh-my-live2d` v0.19.3 (自带 PIXI 和 Cubism Core)
- 模型: `public/models/haru/` (从 GitHub 下载的 haru 模型)
- 位置: `Live2DView.vue` 在 `onLoad` 后通过 `findLive2DModel()` 找到内部模型对象，动态设置 `x/y` 属性
- 嘴巴: `useAudioAnalyzer.js` 通过 Web Audio API AnalyserNode 实时分析 `<audio>` 音量 → `ParamMouthOpenY`
- oh-my-live2d 创建全屏 canvas，`stage`/`stageModel` 是私有属性，需通过递归遍历对象找模型引用

### 3D 数字人（已废弃，文件保留但未使用）

- `DigitalHuman3D.vue` + `useAvatar.js` + `useBlink.js` + `useLipSync.js`
- 依赖 Three.js (`monk.glb` 模型文件已删除)
- 当前页面使用 `Live2DView`，不引用这些 3D 文件

## Windows 注意事项

1. **Python httpx SSL 问题**: 必须使用 `certifi` 证书包，所有 httpx 调用加 `verify=CA_BUNDLE` (config.py 中 `CA_BUNDLE = certifi.where()`)
2. **数据库错误**: 如遇 `column not found` → 停后端 → 删 `server/backend/data.db` → 重启
3. **Edge-TTS**: 可能生成 0 字节文件，tts_service.py 中有自动重试逻辑

## 页面结构 (Vue Router)

```text
/                     → TouristView.vue  游客端主页
/admin/login          → LoginView.vue    管理员登录
/admin                → AdminLayout.vue  后台母版 (需登录)
  /admin/dashboard    → DashboardView    数据大屏
  /admin/digital-human → DigitalHumanView 数字人配置
  /admin/reports      → ReportsView      游客报告
  /admin/spots        → SpotsView        景点管理
  /admin/knowledge    → KnowledgeView    知识库
  /admin/broadcasts   → BroadcastView    景区广播
  /admin/spot-visitors → SpotVisitorsView 实时人数
```

路由守卫: 未登录跳转 `/admin/login`，已登录跳转 `/admin/dashboard`

## 关键配置 (config.py)

| 配置项 | 默认值 |
|---|---|
| `ANYTHING_LLM_BASE_URL` | `http://localhost:3001` |
| `CLOUD_API_*` | DeepSeek API (`https://api.deepseek.com/v1`) |
| `LLM_TIMEOUT` | 30s |
| `VISION_CLOUD_API_*` | 通义千问 VL |
| `TTS_VOICE_PRESETS.young_monk` | `zh-CN-YunxiaNeural`, rate: -22%, pitch: +14Hz |

## API 降级

前端 `ApiService.js` 有 Mock 模式 (`USE_MOCK = false`)，API 失败时自动降级到 Mock 数据，不会报错给用户。后端 LLM 双路切换：AnythingLLM → 云端 API → 兜底文案。
