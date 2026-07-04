<template>
  <div v-if="show" class="card-overlay" @click.self="show = false">
    <div class="card-modal">
      <canvas ref="canvas" width="420" height="600"></canvas>
      <div class="card-actions">
        <button class="btn-download" @click="download">📥 保存纪念卡</button>
        <button class="btn-close" @click="show = false">关闭</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'

const show = ref(false)
const canvas = ref(null)
let lang = 'zh'

const texts = {
  zh: { title: '灵山胜境', subtitle: '游览纪念', spot: '游览景点', time: '游览时间', guide: '小弥敬上' },
  en: { title: 'Lingshan', subtitle: 'Travel Memory', spot: 'Visited', time: 'Time', guide: 'Xiao Mi' },
}

function open(langVal, spots) {
  lang = langVal
  show.value = true
  nextTick(() => drawCard(spots))
}

async function drawCard(spots) {
  const cvs = canvas.value
  if (!cvs) return
  const ctx = cvs.getContext('2d')
  const t = texts[lang] || texts.zh
  const w = cvs.width, h = cvs.height

  // 先画背景，显示加载中
  ctx.fillStyle = '#fdf9f0'
  ctx.fillRect(0, 0, w, h)
  ctx.fillStyle = '#999'
  ctx.font = '16px "Microsoft YaHei", serif'
  ctx.textAlign = 'center'
  ctx.fillText('正在生成纪念诗...', w / 2, h / 2)

  // 异步获取诗句
  const poem = await generatePoem(spots)

  // 清空重画
  ctx.fillStyle = '#fdf9f0'
  ctx.fillRect(0, 0, w, h)

  // 古典边框
  ctx.strokeStyle = '#cfa86b'
  ctx.lineWidth = 3
  ctx.strokeRect(15, 15, w - 30, h - 30)
  ctx.strokeStyle = '#e6b868'
  ctx.lineWidth = 1
  ctx.strokeRect(22, 22, w - 44, h - 44)

  // 顶部装饰线
  ctx.strokeStyle = '#cfa86b'
  ctx.lineWidth = 1
  ctx.beginPath(); ctx.moveTo(80, 70); ctx.lineTo(w - 80, 70); ctx.stroke()

  // 标题
  ctx.fillStyle = '#834920'
  ctx.font = 'bold 28px "KaiTi", "STKaiti", "Microsoft YaHei", serif'
  ctx.textAlign = 'center'
  ctx.fillText(t.title, w / 2, 120)
  ctx.font = '18px "KaiTi", "STKaiti", "Microsoft YaHei", serif'
  ctx.fillStyle = '#b8860b'
  ctx.fillText(t.subtitle, w / 2, 152)

  ctx.beginPath(); ctx.moveTo(80, 172); ctx.lineTo(w - 80, 172); ctx.stroke()

  // AI 诗句
  ctx.fillStyle = '#5c3e2b'
  ctx.font = '16px "KaiTi", "STKaiti", "Microsoft YaHei", serif'
  ctx.textAlign = 'center'
  const poemLines = wrapText(ctx, poem, w - 100)
  let poemY = 210
  poemLines.forEach(line => { ctx.fillText(line, w / 2, poemY); poemY += 28 })

  // 景点列表
  poemY += 20
  ctx.fillStyle = '#834920'
  ctx.font = 'bold 15px "Microsoft YaHei", serif'
  ctx.textAlign = 'left'
  ctx.fillText('📍 ' + t.spot, 60, poemY)
  poemY += 28

  ctx.fillStyle = '#5c3e2b'
  ctx.font = '14px "Microsoft YaHei", serif'
  spots.forEach(s => {
    ctx.fillText('· ' + s, 75, poemY)
    poemY += 24
  })

  // 时间
  poemY += 12
  const now = new Date().toLocaleString('zh-CN')
  ctx.fillStyle = '#694c34'
  ctx.font = '13px "Microsoft YaHei", serif'
  ctx.fillText('🕐 ' + t.time + '：' + now, 60, poemY)
  poemY += 30

  // 署名
  ctx.fillStyle = '#b8860b'
  ctx.font = 'italic 15px "KaiTi", "STKaiti", serif'
  ctx.textAlign = 'right'
  ctx.fillText('—— ' + t.guide, w - 70, poemY)

  // 底部印章效果
  ctx.fillStyle = '#c0392b'
  ctx.font = 'bold 18px "KaiTi", "STKaiti", serif'
  ctx.textAlign = 'center'
  ctx.fillText('灵 山', w / 2, h - 40)
}

async function generatePoem(spots) {
  try {
    const spotNames = spots.slice(0, 4).join('、')
    const prompt = lang === 'zh'
      ? `请用一句古诗风格的话（20-40字）概括灵山之旅，包含${spotNames}，只要诗句不要其他内容。`
      : `Write one short poetic line about Lingshan trip mentioning ${spotNames}. Only the poem, no extra text.`

    // 用 fetch 直接调 /api/chat，不走流式，设短超时
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 8000)

    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: prompt, lang }),
      signal: controller.signal,
    })
    clearTimeout(timeout)

    const data = await resp.json()
    let text = data.text || ''
    // 去掉表情标签
    text = text.replace(/\[[一-龥\w]+\]/g, '').trim()
    if (text.length < 4) return fallbackPoem(spots)
    return text
  } catch {
    return fallbackPoem(spots)
  }
}

function fallbackPoem(spots) {
  if (lang === 'zh') {
    return `灵山胜境一日游，${spots.slice(0, 3).join('、')}皆胜景，佛光普照心自静，此间山水最关情。`
  }
  return `A day at Lingshan, where ancient temples meet nature's beauty.`
}

function wrapText(ctx, text, maxWidth) {
  const lines = []
  let current = ''
  for (const char of text) {
    const test = current + char
    if (ctx.measureText(test).width > maxWidth && current.length > 0) {
      lines.push(current)
      current = char
    } else {
      current = test
    }
  }
  if (current) lines.push(current)
  return lines.length ? lines : [text]
}

function download() {
  const cvs = canvas.value
  if (!cvs) return
  const link = document.createElement('a')
  link.download = '灵山游览纪念卡.png'
  link.href = cvs.toDataURL('image/png')
  link.click()
}

defineExpose({ open })
</script>

<style scoped>
.card-overlay {
  position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
  background: rgba(0,0,0,0.5); display: flex; align-items: center;
  justify-content: center; z-index: 200;
}
.card-modal {
  background: #fffdf8; border-radius: 16px; padding: 24px;
  box-shadow: 0 16px 48px rgba(0,0,0,0.3);
}
.card-modal canvas { display: block; border-radius: 8px; }
.card-actions { display: flex; gap: 12px; margin-top: 16px; justify-content: center; }
.btn-download {
  padding: 10px 24px; background: linear-gradient(135deg, #bc8338, #834920);
  color: #fff; border: none; border-radius: 8px; font-size: 14px; font-weight: bold; cursor: pointer;
}
.btn-download:hover { opacity: 0.9; }
.btn-close {
  padding: 10px 24px; border: 1px solid #ddd; background: #fff;
  border-radius: 8px; font-size: 14px; cursor: pointer;
}
</style>
