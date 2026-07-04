<template>
  <div class="scenic-container">
    <div v-if="!isMapViewActive" class="main-home-view">
      <img :src="bgImage" class="background-img" alt="Lingshan Background" />

      <NavHeader
        :items="navItems"
        :current-tab="currentTab"
        @nav-click="handleNavClick"
      />

      <div class="monk-digital-human">
        <div class="monk-3d-wrapper">
          <Live2DView :talking="isPlayingAudio" :volume="audioVolume" />
        </div>
      </div>

      <div class="map-scroll-container">
        <div class="map-toggle-btn" @click="enterMapView">
          {{ t('home.mapToggle') }}
        </div>
        <img src="/images/scroll-map.png" class="perfect-scroll-img" alt="Map Scroll" @click="enterMapView" />
      </div>
    </div>

    <div v-else class="map-full-wrapper" :style="{ backgroundImage: `url(${bgImage})` }">
      <div class="map-side-guide animate-fade-in">
        <div class="side-name-tag">🧘 {{ t('map.guideName') }}</div>
        <div class="guide-speech-bubble">
          <p v-if="gpsStatus === 'success'">{{ gpsSuccessMsg }}</p>
          <p v-else-if="gpsStatus === 'locating'">{{ t('map.gpsLocating') }}</p>
          <p v-else>{{ t('map.gpsError') }}</p>
        </div>
        <button class="back-home-btn-map" @click="exitMapView">
          {{ t('map.backBtn') }}
        </button>
      </div>

      <div class="hand-map-canvas-wrapper">
        <div class="hand-map-image-container">
          <img ref="mapImgRef" src="/images/地图.png" class="static-map-img" alt="手绘地图" @load="calcMapBounds" />
          <!-- 景点点击热区 -->
          <div v-for="spot in mapSpots" :key="spot.id"
            class="spot-hotzone" :style="spotStyle(spot)"
            @click.stop="selectedSpot = spot" :title="spot.name"></div>
          <!-- 景点弹出框 -->
          <div v-if="selectedSpot" class="spot-popup"
            :style="{ left: selectedSpot.popupX + '%', top: selectedSpot.popupY + '%' }" @click.stop>
            <div class="popup-close" @click="selectedSpot = null">✕</div>
            <h4>{{ selectedSpot.name }}</h4>
            <p>{{ selectedSpot.description }}</p>
          </div>
          <!-- GPS 游客定位 -->
          <div
            v-if="gpsStatus === 'success'"
            class="visitor-map-redmarker"
            :style="{ left: visitorX + '%', top: visitorY + '%' }"
          >
            <div class="marker-core"></div>
            <div class="marker-pulse"></div>
          </div>
        </div>
        <div class="location-status-card">
          <div class="card-title">📌 {{ t('map.gpsTitle') }}</div>
          <p class="coords-txt" v-if="gpsStatus === 'success'">
            纬度: {{ realLat.toFixed(5) }}<br>经度: {{ realLng.toFixed(5) }}
          </p>
          <p class="coords-txt" v-else-if="gpsStatus === 'locating'">{{ t('map.gpsScanning') }}</p>
          <p class="coords-txt" v-else>{{ t('map.gpsNoPerm') }}</p>
          <button class="refresh-gps-btn" @click="startTrack">
            🔄 {{ gpsStatus === 'locating' ? t('map.retrying') : t('map.refreshBtn') }}
          </button>
        </div>
      </div>
    </div>


    <ChatWindow
      :visible="!isMapViewActive && isChatOpen"
      :messages="messages"
      :is-recording="isRecording"
      :placeholder="t('chat.placeholder')"
      @close="isChatOpen = false"
      @send="onChatSend"
      @toggle-recording="toggleRecording"
      ref="chatRef"
      @replay-audio="(url) => playAudio(url)"
      @take-photo="onTakePhoto"
      @select-option="onSelectOption"
    />

    <audio ref="globalAudio" @ended="onAudioEnded" style="display:none;" />
    <router-link to="/admin" class="admin-entry" title="管理后台">⚙</router-link>
    <div class="card-entry" @click="openTourCard" title="游览纪念卡">🎫</div>

    <TourCard ref="tourCardRef" />

    <div v-if="broadcasts.length" class="broadcast-bar">
      <div class="broadcast-track" :style="{ animationDuration: broadcastSpeed + 's' }">
        <span class="broadcast-icon">📢</span>
        <template v-for="b in broadcasts" :key="b.id">
          <span v-for="r in b.repeat_count" :key="`${b.id}-${r}`" class="broadcast-item">{{ b.content }}</span>
          <span class="broadcast-gap">｜</span>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted, onUnmounted, computed } from 'vue'
import { apiService } from '../services/ApiService.js'
import NavHeader from '../components/NavHeader.vue'


import ChatWindow from '../components/ChatWindow.vue'
import Live2DView from '../components/Live2DView.vue'
import TourCard from '../components/TourCard.vue'
import { useI18n } from '../composables/useI18n.js'

import { useGPS } from '../composables/useGPS.js'
import { useTimeOfDay } from '../composables/useTimeOfDay.js'
import { useAudioAnalyzer } from '../composables/useAudioAnalyzer.js'

// ---- i18n ----
const { lang, t, setLang, getNavItems } = useI18n()

// ---- 时段背景 ----
const { bgImage } = useTimeOfDay()

// ---- 地图景点 ----
const selectedSpot = ref(null)
const mapImgRef = ref(null)
const mapBounds = ref({ left: 0, top: 0, w: 1, h: 1 })

function calcMapBounds() {
  const img = mapImgRef.value
  const container = img?.parentElement
  if (!img || !container) return
  const cw = container.clientWidth, ch = container.clientHeight
  if (!cw || !ch) { setTimeout(calcMapBounds, 200); return }
  const iw = img.naturalWidth, ih = img.naturalHeight
  if (!iw || !ih) return
  const scale = Math.min(cw / iw, ch / ih)
  const dw = iw * scale, dh = ih * scale
  mapBounds.value = {
    left: (cw - dw) / 2 / cw,
    top: (ch - dh) / 2 / ch,
    w: dw / cw,
    h: dh / ch,
  }
}
window.addEventListener('resize', calcMapBounds)

function spotStyle(spot) {
  const b = mapBounds.value
  return {
    left: (b.left * 100 + spot.x / 100 * b.w * 100) + '%',
    top: (b.top * 100 + spot.y / 100 * b.h * 100) + '%',
  }
}

const mapSpots = ref([
  {
    "id": 1,
    "name": "灵山大佛",
    "description": "灵山大佛高88米，是中国最高的青铜立佛，位于祥符禅寺后。登218级台阶可达佛座，俯瞰全景区。",
    "x": 64,
    "y": 12,
    "popupX": 78,
    "popupY": 16
  },
  {
    "id": 2,
    "name": "灵山梵宫",
    "description": "华藏世界主题殿堂，建筑气势恢宏，内部装饰金碧辉煌，集艺术与佛教文化于一体。",
    "x": 85,
    "y": 28,
    "popupX": 71,
    "popupY": 27
  },
  {
    "id": 3,
    "name": "九龙灌浴",
    "description": "九龙灌浴是国内最大的动态音乐喷泉群，九条金龙环绕沐浴太子佛像，每天定时表演，场面壮观。",
    "x": 37,
    "y": 64,
    "popupX": 51,
    "popupY": 64
  },
  {
    "id": 4,
    "name": "三圣殿",
    "description": "供奉西方三圣，殿宇古朴庄重，是重要的礼佛场所。",
    "x": 38,
    "y": 35,
    "popupX": 52,
    "popupY": 35
  },
  {
    "id": 13,
    "name": "灵山飞瀑",
    "description": "九龙灌浴源头，山水相映，营造出清幽禅意氛围。",
    "x": 20,
    "y": 40,
    "popupX": 34,
    "popupY": 40
  },
  {
    "id": 5,
    "name": "曼飞龙塔",
    "description": "唐风仿古宝塔，建筑造型典雅，是观赏湖景与园区风光的好地方。",
    "x": 11,
    "y": 52,
    "popupX": 25,
    "popupY": 50
  },
  {
    "id": 6,
    "name": "七里堤",
    "description": "湖畔漫步景观带，可沿湖欣赏太湖风光，享受宁静惬意的氛围。",
    "x": 21,
    "y": 80,
    "popupX": 35,
    "popupY": 81
  },
  {
    "id": 7,
    "name": "天下第一掌",
    "description": "佛祖拈花造型，寓意慈悲众生，是热门打卡点。",
    "x": 52,
    "y": 70,
    "popupX": 66,
    "popupY": 68
  },
  {
    "id": 8,
    "name": "祥符禅钟",
    "description": "108声平安钟，敲响寓意去除烦恼，祈求平安。",
    "x": 67,
    "y": 60,
    "popupX": 81,
    "popupY": 58
  },
  {
    "id": 9,
    "name": "灵山大照壁",
    "description": "中国最大铜雕壁画，雕刻精美，展现佛教文化故事。",
    "x": 89,
    "y": 43,
    "popupX": 75,
    "popupY": 40
  },
  {
    "id": 10,
    "name": "灵山吉祥颂",
    "description": "大型动态音乐群雕，以光影与表演讲述佛教故事，极具震撼力。",
    "x": 92,
    "y": 63,
    "popupX": 78,
    "popupY": 62
  },
  {
    "id": 11,
    "name": "五印坛城",
    "description": "密宗文化体验区，藏式风格建筑，可体验藏传佛教文化与建筑艺术。",
    "x": 90,
    "y": 80,
    "popupX": 75,
    "popupY": 79
  },
  {
    "id": 12,
    "name": "入口/游客中心",
    "description": "游客服务咨询、票务、休闲中心，提供景区导览与配套服务。",
    "x": 51,
    "y": 94,
    "popupX": 66,
    "popupY": 80
  }
])

// ---- 景区广播 ----
const broadcasts = ref([])
const broadcastSpeed = computed(() => broadcasts.value[0]?.speed || 60)
async function loadBroadcasts() {
  broadcasts.value = await apiService.getBroadcasts()
}
onMounted(() => { loadBroadcasts(); setInterval(loadBroadcasts, 30000) })

// ---- 地图景点标记 ----
// ---- 全局状态 ----
const currentTab = ref('')
const isChatOpen = ref(true)
const isRecording = ref(false)
const isPlayingAudio = ref(false)
const isMapViewActive = ref(false)
const messages = ref([
  { type: 'ai', text: '灵山胜境全景导览，欢迎您的到来。' },
  { type: 'ai', text: '请问有什么我可以帮您的？' }
])

const navItems = ref(getNavItems())

// ---- GPS ----
const {
  gpsStatus, realLat, realLng, visitorX, visitorY,
  currentScenicSpotName, startTrack, stopTrack
} = useGPS()

const gpsSuccessMsg = computed(() => {
  return lang.value === 'zh'
    ? `施主，感应到您当前位于【${currentScenicSpotName.value}】附近。`
    : 'Welcome to Lingshan!'
})

const homeStatusText = computed(() =>
  isPlayingAudio.value ? t('home.statusPlaying') : (isRecording.value ? t('home.statusListening') : '')
)
const mapStatusText = computed(() =>
  isPlayingAudio.value ? t('map.statusPlaying') : ''
)

// ---- 子组件引用 ----
const chatRef = ref(null)
const tourCardRef = ref(null)

// ---- 游览纪念卡 ----
const visitedSpots = ref(['灵山大佛'])
function openTourCard() {
  tourCardRef.value?.open(lang.value, visitedSpots.value)
}

// ---- 会话 ----
let sessionId = null

// ---- 导航 ----
function handleNavClick(id) {
  unlockAudio()  // 任何用户交互都解锁音频
  currentTab.value = id
  if (id === 'qa') {
    isChatOpen.value = !isChatOpen.value
  } else if (id === 'photo') {
    isChatOpen.value = true
    nextTick(() => { chatRef.value?.triggerCamera() })
  } else if (id === 'recommend') {
    isChatOpen.value = true
    const label = lang.value === 'zh'
      ? '您对哪种类型更感兴趣呢？'
      : 'Which type are you more interested in?'
    messages.value.push({
      type: 'ai',
      text: label,
      options: [
        { label: lang.value === 'zh' ? '📜 历史感兴趣' : '📜 History', value: ['历史'], action: 'recommend' },
        { label: lang.value === 'zh' ? '🏔️ 喜欢自然风光' : '🏔️ Nature', value: ['自然风光'], action: 'recommend' },
      ],
    })
  } else if (id === 'hot') {
    isChatOpen.value = true
    fetchHotQuestions()
  } else if (id === 'language') {
    setLang(lang.value === 'zh' ? 'en' : 'zh')
    navItems.value = getNavItems()
  }
}

// ---- 聊天：发送文字 → API ----
async function onChatSend(text) {
  if (!text.trim()) return
  messages.value.push({ type: 'user', text })
  unlockAudio()  // 在 await 前解锁音频，确保浏览器允许播放

  try {
    const voicePreset = localStorage.getItem('voice_preset') || 'natori'
    const res = await apiService.chat(text, sessionId, lang.value, voicePreset)
    sessionId = res.session_id
    messages.value.push({ type: 'ai', text: res.text, audioUrl: res.audio_url || undefined })
    if (res.audio_url) playAudio(res.audio_url)
  } catch {
    messages.value.push({ type: 'ai', text: '抱歉，服务暂时不可用。' })
  }
}

// ---- 语音输入 → Web Speech API → 文字 → API ----
function toggleRecording() {
  unlockAudio()  // 用户点击录音按钮时解锁音频
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!SpeechRecognition) {
    // 浏览器不支持语音，降级 mock
    messages.value.push({ type: 'user', text: t('chat.voiceInput') })
    onChatSend(t('chat.voiceInput'))
    return
  }

  const rec = new SpeechRecognition()
  rec.lang = lang.value === 'zh' ? 'zh-CN' : 'en-US'
  rec.interimResults = false

  isRecording.value = true
  rec.start()

  rec.onresult = (e) => {
    const text = e.results[0][0].transcript
    messages.value.push({ type: 'user', text: `🎙️ ${text}` })
    onChatSend(text)
  }

  rec.onerror = () => { isRecording.value = false }
  rec.onend = () => { isRecording.value = false }
}

// ---- 纯文本输出（非对话场景：系统提示等）----
function handleAIOutput(text) {
  messages.value.push({ type: 'ai', text })
}

// ---- 选项按钮选中 ----
async function onSelectOption(opt) {
  if (opt.action === 'recommend') {
    // 路线推荐
    messages.value.push({ type: 'user', text: opt.label })
    const res = await apiService.getRecommend(opt.value, 120, 'easy')
    const spots = res.spots || []
    const routeText = spots.length
      ? `📍 **${res.route_name || '推荐路线'}**\n${spots.map((s, i) => `${i + 1}. ${s.name}（约${s.recommended_duration}分钟）`).join('\n')}\n\n总时长约 ${res.total_duration} 分钟\n${res.description || ''}`
      : res.description || '暂无推荐路线'
    messages.value.push({ type: 'ai', text: routeText })
  } else if (opt.action === 'chat') {
    // 直接发文字当对话
    onChatSend(opt.value)
  }
}

// ---- 拍照识景 ----
async function onTakePhoto(file) {
  messages.value.push({ type: 'user', text: '📷 正在识别景点...' })

  // File → base64
  const base64 = await new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result.split(',')[1])
    reader.onerror = reject
    reader.readAsDataURL(file)
  })

  const res = await apiService.vision(base64, sessionId)
  messages.value.pop() // 移除 "正在识别..."

  if (res.spot_name) {
    messages.value.push({ type: 'user', text: `📷 已拍摄照片` })
    messages.value.push({
      type: 'ai',
      text: `📍 **${res.spot_name}**\n${res.description}${res.confidence ? `\n\n识别置信度：${res.confidence}` : ''}`,
    })
  } else {
    messages.value.push({ type: 'ai', text: '抱歉，未能识别出景点，请换个角度再试一次。' })
  }
}

// ---- 音频 ----
const globalAudio = ref(null)
const { volume: audioVolume, connect: connectAnalyzer, disconnect: disconnectAnalyzer } = useAudioAnalyzer()
let audioStartTime = 0
let audioUnlocked = false

// 解锁 AudioContext（浏览器自动播放策略要求先有用户交互）
function unlockAudio() {
  if (audioUnlocked || !globalAudio.value) return
  // 连接音频分析器
  connectAnalyzer(globalAudio.value)
  // 先加载当前 src，触发用户手势上下文
  globalAudio.value.load()
  globalAudio.value.play().then(() => {
    globalAudio.value.pause()
    globalAudio.value.currentTime = 0
    audioUnlocked = true
    console.log('音频已解锁')
  }).catch(() => {
    audioUnlocked = true
  })
}

function playAudio(url) {
  if (!globalAudio.value || !url) return
  const fullUrl = url.startsWith('http') ? url : url.startsWith('/') ? url : `/static/audio/${url}`
  globalAudio.value.src = fullUrl
  globalAudio.value.load()
  setTimeout(() => {
    globalAudio.value.play().then(() => {
      isPlayingAudio.value = true
      console.log('音频开始播放:', fullUrl)
    }).catch(e => {
      console.warn('音频播放被阻止:', e.message)
      globalAudio.value.load()
      setTimeout(() => globalAudio.value.play().catch(() => {}), 100)
    })
  }, 50)
}

function onAudioEnded() {
  isPlayingAudio.value = false
}

// ---- 热门问题 ----
async function fetchHotQuestions() {
  messages.value.push({ type: 'user', text: t('chat.hotQuestion') })
  const res = await apiService.getPopularQuestions(5)
  const questions = res.questions || []
  if (questions.length) {
    messages.value.push({
      type: 'ai',
      text: lang.value === 'zh' ? '🔥 大家都在问，点击直接询问：' : '🔥 Trending, tap to ask:',
      options: questions.map((q, i) => ({
        label: `${i + 1}. ${q.question}`,
        value: q.question,
        action: 'chat',
      })),
    })
  } else {
    messages.value.push({ type: 'ai', text: t('chat.hotAnswer') })
  }
}

// ---- 视图切换 ----
function enterMapView() {
  isMapViewActive.value = true
  nextTick(() => { startTrack() })
}

function exitMapView() {
  isMapViewActive.value = false
  stopTrack()
}

// ---- 生命周期 ----
onMounted(() => {
  setTimeout(() => { fetchHotQuestions() }, 1000)
})

onUnmounted(() => {
  stopTrack()
  disconnectAnalyzer()
  if (gpsPingTimer) clearInterval(gpsPingTimer)
  window.removeEventListener('resize', calcMapBounds)
})
</script>

<style>
/* ---- CSS 变量 ----
   --color-cream-hover: #fffdf7; */
.scenic-container {
  position: relative; width: 100vw; height: 100vh; overflow: hidden;
  font-family: "Microsoft YaHei", sans-serif;
}

.admin-entry {
  position: absolute; bottom: 16px; right: 16px; z-index: 100;
  width: 36px; height: 36px; border-radius: 50%;
  background: rgba(255,255,255,0.7); color: var(--color-brown);
  display: flex; align-items: center; justify-content: center;
  text-decoration: none; font-size: 18px; opacity: 0.4;
  transition: opacity 0.2s;
}
.admin-entry:hover { opacity: 1; }

.card-entry {
  position: absolute; bottom: 60px; right: 16px; z-index: 100;
  width: 36px; height: 36px; border-radius: 50%;
  background: rgba(255,255,255,0.7); color: var(--color-brown);
  display: flex; align-items: center; justify-content: center;
  font-size: 18px; opacity: 0.4; transition: opacity 0.2s; cursor: pointer;
}
.card-entry:hover { opacity: 1; }

/* 底部广播条 */
.broadcast-bar {
  position: absolute; bottom: 0; left: 0; width: 100%; z-index: 20;
  background: linear-gradient(90deg, rgba(60,30,20,0.92), rgba(100,60,30,0.92));
  padding: 10px 0; overflow: hidden;
}
.broadcast-track {
  display: inline-flex; align-items: center; gap: 0;
  animation: scrollBroadcast 60s linear infinite;
  white-space: nowrap;
}
.broadcast-icon { font-size: 16px; margin-right: 12px; flex-shrink: 0; }
.broadcast-item {
  color: #e6b868; font-size: 14px; font-weight: bold;
  padding: 0 24px; white-space: nowrap;
}
.broadcast-gap { color: rgba(255,255,255,0.2); font-size: 18px; flex-shrink: 0; }
@keyframes scrollBroadcast {
  from { transform: translateX(0); }
  to { transform: translateX(-50%); }
}

/* ---- 全局背景图 ---- */
.main-home-view { width: 100%; height: 100%; position: relative; }
.background-img {
  position: absolute; top: 0; left: 0; width: 100%; height: 100%;
  object-fit: cover; z-index: 1;
}

/* ---- 数字人（左侧） ---- */
.monk-digital-human {
  position: absolute; top: 0; left: 0; bottom: 0; width: 36vw; z-index: 5;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  background: linear-gradient(90deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0.1) 80%, transparent 100%);
  backdrop-filter: blur(2px);
}
.monk-3d-wrapper {
  width: 100%; height: 80vh; display: flex;
  align-items: center; justify-content: center; overflow: hidden;
}

/* ---- 地图卷轴 ---- */
.map-scroll-container {
  position: absolute; bottom: 35px; left: 52%; transform: translateX(-50%);
  z-index: 8; display: flex; flex-direction: column; align-items: center;
}
.perfect-scroll-img {
  width: 660px; height: auto; cursor: pointer;
  transition: transform 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275), filter 0.3s;
}
.perfect-scroll-img:hover {
  transform: scale(1.03); filter: drop-shadow(0 20px 40px rgba(0,0,0,0.35));
}
.perfect-scroll-img:active {
  transform: scale(0.97) !important; transition: transform 0.1s ease !important;
}
.map-toggle-btn {
  background: #fff8e7; border: 2px solid var(--color-gold-light); color: var(--color-brown-light);
  padding: 8px 32px; border-radius: 30px; font-size: 1.1rem; font-weight: bold;
  margin-bottom: -20px; z-index: 9; cursor: pointer;
  box-shadow: 0 6px 12px rgba(0,0,0,0.2);
  transition: transform 0.2s cubic-bezier(0.175, 0.885, 0.32, 1.275), background 0.2s;
}
.map-toggle-btn:hover { transform: translateY(-5px) scale(1.05); background: #fffdf7; }
.map-toggle-btn:active { transform: translateY(0) scale(0.94); }

/* ---- 地图全屏视图 ---- */
.map-full-wrapper {
  position: absolute; top: 0; left: 0; width: 100vw; height: 100vh; z-index: 99;
  background: #f5f2e9 no-repeat center center; background-size: cover;
  display: flex; box-sizing: border-box; padding: 20px; gap: 20px;
}
.map-side-guide {
  width: 300px; height: calc(100vh - 40px); background: rgba(253,251,245,0.92);
  border: 3px double var(--color-gold-dark); border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.155);
  display: flex; flex-direction: column; align-items: center; padding: 20px; box-sizing: border-box;
}
.side-name-tag {
  background: linear-gradient(135deg, #b8860b, var(--color-brown)); color: #fff;
  padding: 6px 16px; border-radius: 20px; font-weight: bold; margin-bottom: 20px;
  border: 1px solid #ecc880;
}
.guide-speech-bubble {
  background: var(--color-cream-light); border: 1.5px solid var(--color-gold-border);
  border-radius: 12px; padding: 14px; margin-bottom: 20px; width: 100%;
  box-sizing: border-box; font-size: 14px; color: var(--color-brown-dark);
  line-height: 1.6; position: relative; flex: 1; overflow-y: auto;
}
.guide-speech-bubble::after {
  content: ''; position: absolute; bottom: -10px; left: 50%;
  transform: translateX(-50%); border-width: 10px 10px 0;
  border-style: solid; border-color: var(--color-cream-light) transparent; display: block;
}
.back-home-btn-map {
  width: 100%; background: linear-gradient(135deg, #bc8338, var(--color-brown));
  border: 1px solid #fff; color: white; padding: 12px 0;
  border-radius: 25px; font-size: 15px; font-weight: bold; cursor: pointer;
}
.hand-map-canvas-wrapper { flex: 1; height: calc(100vh - 40px); position: relative; }
.hand-map-image-container {
  width: 100%; height: 100%; border: 4px double var(--color-gold-border);
  border-radius: 20px; box-shadow: 0 12px 35px rgba(0,0,0,0.2);
  overflow: hidden; position: relative; background-color: #f5f2e9;
}
.static-map-img { width: 100%; height: 100%; object-fit: contain; display: block; }

/* 地图景点热区 */
.spot-hotzone {
  position: absolute; z-index: 12; transform: translate(-50%, -50%);
  width: 70px; height: 28px; cursor: pointer; border-radius: 4px;
}
.spot-hotzone:hover { background: rgba(230, 184, 104, 0.3); box-shadow: 0 0 0 2px rgba(230, 184, 104, 0.5); }

/* 景点弹出框 */
.spot-popup {
  position: absolute; z-index: 20; transform: translate(-50%, -50%);
  background: rgba(253, 251, 245, 0.97); border: 2px solid var(--color-gold);
  border-radius: 12px; padding: 16px 18px; min-width: 180px; max-width: 240px;
  box-shadow: 0 8px 28px rgba(0,0,0,0.2); animation: popIn 0.2s ease-out;
}
.popup-close { position: absolute; top: 4px; right: 10px; cursor: pointer; font-size: 16px; color: #999; }
.popup-close:hover { color: var(--color-brown); }
.spot-popup h4 { font-size: 15px; color: var(--color-brown); margin-bottom: 6px; padding-right: 16px; }
.spot-popup p { font-size: 12px; color: var(--color-dark-brown); line-height: 1.7; }
@keyframes popIn { from { opacity: 0; transform: translate(-50%, -50%) scale(0.8); } to { opacity: 1; transform: translate(-50%, -50%) scale(1); } }

/* ---- GPS 标记 ---- */
.visitor-map-redmarker {
  position: absolute; width: 20px; height: 20px; z-index: 15;
  transform: translate(-50%, -50%);
  transition: left 0.6s cubic-bezier(0.25, 0.46, 0.45, 0.94),
              top 0.6s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}
.marker-core {
  width: 100%; height: 100%;
  background: radial-gradient(circle, #ff4e4e 0%, #d60000 100%);
  border-radius: 50%; border: 2.5px solid #fff;
  box-shadow: 0 3px 8px rgba(0,0,0,0.45); position: relative; z-index: 2;
}
.marker-pulse {
  position: absolute; top: -10px; left: -10px; width: 40px; height: 40px;
  background-color: rgba(214,0,0,0.35); border-radius: 50%;
  z-index: 1; animation: mapPulseAnimate 1.8s infinite ease-out; pointer-events: none;
}
@keyframes mapPulseAnimate {
  0% { transform: scale(0.4); opacity: 1; }
  100% { transform: scale(1.5); opacity: 0; }
}
.location-status-card {
  position: absolute; bottom: 20px; right: 20px; z-index: 100;
  background: rgba(253,251,245,0.96); border-radius: 16px;
  border: 2px solid var(--color-gold-border); padding: 14px;
  box-shadow: 0 8px 25px rgba(0,0,0,0.15); width: 190px;
}
.card-title { font-weight: bold; color: var(--color-brown); font-size: 14px; margin-bottom: 5px; }
.coords-txt {
  font-size: 12px; color: var(--color-dark-brown); margin: 0 0 10px 0;
  font-family: monospace; line-height: 1.4;
}
.refresh-gps-btn {
  width: 100%; background: linear-gradient(180deg, var(--color-cream), #f4ecd8);
  border: 1.5px solid var(--color-gold-border); color: var(--color-brown);
  padding: 7px; border-radius: 8px; font-weight: bold; font-size: 13px; cursor: pointer;
}

.animate-fade-in { animation: fadeIn 0.4s ease-out; }
@keyframes fadeIn {
  from { opacity: 0; transform: translateX(-20px); }
  to { opacity: 1; transform: translateX(0); }
}
</style>
