# A5-景区导览服务AI数字人 — 中国软件杯第十五届

## 启动方式

### 前端
```bash
cd digital-human-frontend
npm run dev
# http://localhost:5173/       游客端
# http://localhost:5173/admin  管理后台
```

### 后端
```bash
cd server/backend
pip install -r requirements.txt
python main.py
# http://localhost:8000
# API文档: http://localhost:8000/docs
```

### 外部服务
- AnythingLLM: localhost:3001
- Ollama: localhost:11434

---

## 管理后台登录
- 用户名: `admin`
- 密码: `lingshan2026`
- 配置在 `server/backend/config.py`

---

## 项目结构

```
digital-human-frontend/
├── index.html
├── vite.config.js              # /api → :8000, /static → :8000
├── package.json
├── public/
│   ├── models/monk.glb         # 3D数字人 (Meshy AI生成, 9.5MB)
│   ├── *.webp                  # 6张时段背景
│   ├── images/
│   │   ├── 地图.png            # 手绘地图 (386KB)
│   │   ├── scroll-map.png      # 卷轴地图
│   │   └── 聊天框.png          # 聊天窗口背景
├── src/
│   ├── main.js
│   ├── App.vue                 # <router-view> + :root CSS变量
│   ├── router/index.js         # / → TouristView, /admin → AdminLayout
│   ├── views/
│   │   ├── TouristView.vue     # 游客端主页
│   │   └── admin/
│   │       ├── AdminLayout.vue       # 后台母版
│   │       ├── DashboardView.vue     # 数据大屏
│   │       ├── DigitalHumanView.vue  # 数字人形象配置
│   │       ├── ReportsView.vue       # 游客报告
│   │       ├── SpotsView.vue         # 景点管理
│   │       ├── KnowledgeView.vue     # 知识库管理
│   │       ├── BroadcastView.vue     # 景区广播
│   │       ├── SpotVisitorsView.vue  # 景点实时人数
│   │       └── LoginView.vue         # 管理员登录
│   ├── components/
│   │   ├── DigitalHuman3D.vue  # 3D数字人 (Three.js)
│   │   ├── DigitalHuman2D.vue  # 2D数字人 (PixiJS, 备用)
│   │   ├── NavHeader.vue       # 导航栏
│   │   ├── ChatWindow.vue      # 聊天窗口
│   │   └── TourCard.vue        # AI游览纪念卡
│   ├── composables/
│   │   ├── useAvatar.js        # Three.js场景 (模型缓存)
│   │   ├── useBlink.js         # 眨眼 (GSAP)
│   │   ├── useLipSync.js       # 口型同步
│   │   ├── useGPS.js           # GPS定位
│   │   ├── useI18n.js          # 中英文
│   │   ├── useTimeOfDay.js     # 时段背景
│   │   └── useAuth.js          # 登录鉴权
│   └── services/
│       └── ApiService.js       # 全部API (30+方法)
├── server/
│   ├── CLAUDE.md               # 本文件
│   └── backend/
│       ├── main.py             # FastAPI (30+路由)
│       ├── config.py           # 配置中心
│       ├── database.py         # SQLite
│       ├── models.py           # 6张表
│       ├── schemas.py
│       └── services/           # llm, tts, vision, knowledge等
└── images/                     # 旧图片备份
```

---

## 全部API (30+)

### 游客端
- POST /api/chat — 核心对话 (文字+表情+语音)
- POST /api/chat/stream — 流式SSE对话
- POST /api/vision — 拍照识景
- GET /api/spots — 景点列表
- GET /api/recommend — 路线推荐
- GET /api/broadcasts — 广播列表
- POST /api/visitor/ping — GPS心跳上报

### 管理后台
- POST /api/admin/login / POST /api/admin/logout
- GET/PUT /api/admin/digital-human/config
- GET /api/admin/digital-human/profiles
- GET /api/admin/reports/sentiment, /attention, /suggestions
- GET /api/admin/dashboard/overview, /summary, /satisfaction-trend, /hourly-traffic, /popular-questions
- GET /api/admin/spot-visitors — 实时人数
- CRUD /api/admin/broadcasts + toggle
- CRUD /api/admin/knowledge + sync + stats
- CRUD /api/admin/spots

---

## 已实现功能

### 游客端
- 3D数字人 (Three.js + GLB, MorphTarget嘴部动画)
- 流式AI对话 (SSE逐字显示+逐句TTS)
- 语音输入 (Web Speech API)
- 拍照识景 (📷→base64→视觉模型)
- 手绘地图 + GPS实时定位
- 6时段背景自动切换 (WebP)
- 中英文切换
- 底部广播滚动条
- AI游览纪念卡生成
- 路线推荐 (历史/自然风光)
- 热门问题 (可点击)
- 地图11个景点点击热区+介绍弹窗
- API降级Mock模式

### 管理后台
- 数据大屏 (Canvas图表: 卡片+趋势+流量+热门)
- 数字人形象配置
- 游客报告 (情感/关注点/建议 3Tab)
- 景点管理 (增删)
- 知识库管理 (CRUD+同步AnythingLLM)
- 景区广播 (发布/暂停/速度/重复次数)
- 景点实时人数 (GPS心跳)
- 登录鉴权 (token + 路由守卫)

---

## 当前问题

1. **3D模型**: `public/models/monk.glb` 是 Meshy AI 生成的有骨骼模型, 不确定有没有BlendShape。刷新后F12 Console看是否有 "Morph Targets: [...]" 输出。如果有 mouthOpen → 嘴巴能动。如果没有 → 需要用骨骼旋转驱动。

2. **模型Scale**: 在 `src/components/DigitalHuman3D.vue` 第23行 `const SCALE = 15` 调整大小。

3. **数据库**: 如果后端500报错 column not found → 停后端 → 删 `server/backend/data.db` → 重启后端。

---

## 配置密钥

`server/backend/config.py`:
- ANYTHING_LLM_BASE_URL = localhost:3001
- OLLAMA_BASE_URL = localhost:11434
- CLOUD_API_KEY = DeepSeek备份
- VISION_CLOUD_API_KEY = 通义千问VL
- ADMIN_USERNAME = admin
- ADMIN_PASSWORD = lingshan2026
