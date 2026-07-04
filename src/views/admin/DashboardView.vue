<template>
  <div class="dashboard">
    <div class="stat-cards">
      <div class="stat-card">
        <div class="stat-icon">👥</div>
        <div class="stat-body">
          <div class="stat-value">{{ overview.today_visitors || 0 }}</div>
          <div class="stat-label">{{ t('admin.dashboard.todayVisitors') }}</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">💬</div>
        <div class="stat-body">
          <div class="stat-value">{{ overview.week_interactions || 0 }}</div>
          <div class="stat-label">{{ t('admin.dashboard.weekInteractions') }}</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">⚡</div>
        <div class="stat-body">
          <div class="stat-value">{{ overview.avg_response_time_ms || 0 }}ms</div>
          <div class="stat-label">{{ t('admin.dashboard.avgResponse') }}</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">😊</div>
        <div class="stat-body">
          <div class="stat-value">{{ (overview.positive_ratio * 100 || 0).toFixed(0) }}%</div>
          <div class="stat-label">{{ t('admin.dashboard.satisfaction') }}</div>
        </div>
      </div>
    </div>
    <div class="chart-row">
      <div class="chart-box">
        <h3>{{ t('admin.dashboard.trendTitle') }}</h3>
        <canvas ref="trendCanvas" width="540" height="260"></canvas>
      </div>
      <div class="chart-box">
        <h3>{{ t('admin.dashboard.hourlyTitle') }}</h3>
        <canvas ref="hourlyCanvas" width="540" height="260"></canvas>
      </div>
    </div>
    <div class="popular-box">
      <h3>{{ t('admin.dashboard.popularTitle') }}</h3>
      <table v-if="popularQuestions.length">
        <thead><tr><th>#</th><th>Question</th><th>Count</th></tr></thead>
        <tbody>
          <tr v-for="(q, i) in popularQuestions" :key="i">
            <td class="rank">{{ i + 1 }}</td>
            <td>{{ q.question }}</td>
            <td class="count">{{ q.count }}</td>
          </tr>
        </tbody>
      </table>
      <p v-else class="empty-tip">{{ t('admin.dashboard.noData') }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { apiService } from '../../services/ApiService.js'
import { useI18n } from '../../composables/useI18n.js'

const { t } = useI18n()
const overview = ref({})
const popularQuestions = ref([])
const trendCanvas = ref(null)
const hourlyCanvas = ref(null)

onMounted(async () => {
  const [ov, summary, trend, hourly, popular] = await Promise.all([
    apiService.getDashboardOverview(), apiService.getDashboardSummary(),
    apiService.getDashboardTrend(7), apiService.getDashboardHourly(), apiService.getDashboardPopular(10),
  ])
  overview.value = { ...ov, ...summary }
  popularQuestions.value = popular.questions || []
  await nextTick()
  drawTrendChart(trend)
  drawHourlyChart(hourly)
})

function drawTrendChart(data) {
  const canvas = trendCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext('2d'), w = canvas.width, h = canvas.height
  const pad = { top: 20, right: 20, bottom: 30, left: 40 }
  const pw = w - pad.left - pad.right, ph = h - pad.top - pad.bottom
  ctx.clearRect(0, 0, w, h)
  const dates = data.dates || [], scores = data.satisfaction_scores || []
  if (!dates.length) { ctx.fillStyle = '#999'; ctx.font = '14px Microsoft YaHei'; ctx.textAlign = 'center'; ctx.fillText(t('admin.dashboard.noTrend'), w / 2, h / 2); return }
  const maxS = Math.max(...scores, 1) * 1.1, minS = Math.min(...scores, 0) * 0.9
  ctx.strokeStyle = '#e0d5c5'; ctx.lineWidth = 1
  ctx.beginPath(); ctx.moveTo(pad.left, pad.top); ctx.lineTo(pad.left, h - pad.bottom); ctx.lineTo(w - pad.right, h - pad.bottom); ctx.stroke()
  ctx.fillStyle = '#999'; ctx.font = '11px Microsoft YaHei'; ctx.textAlign = 'right'
  for (let i = 0; i <= 4; i++) {
    const y = pad.top + ph * (1 - i / 4), val = (minS + (maxS - minS) * i / 4).toFixed(1)
    ctx.fillText(val, pad.left - 6, y + 4)
  }
  ctx.beginPath(); ctx.strokeStyle = '#bc8338'; ctx.lineWidth = 2.5
  const stepX = pw / Math.max(dates.length - 1, 1)
  scores.forEach((v, i) => { const x = pad.left + stepX * i, y = pad.top + ph * (1 - (v - minS) / (maxS - minS)); i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y) })
  ctx.stroke()
  scores.forEach((v, i) => { const x = pad.left + stepX * i, y = pad.top + ph * (1 - (v - minS) / (maxS - minS)); ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2); ctx.fillStyle = '#bc8338'; ctx.fill() })
  ctx.fillStyle = '#999'; ctx.textAlign = 'center'
  dates.forEach((d, i) => { if (dates.length > 7 && i % Math.ceil(dates.length / 7) !== 0) return; ctx.fillText(d.slice(5), pad.left + stepX * i, h - pad.bottom + 16) })
}

function drawHourlyChart(data) {
  const canvas = hourlyCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext('2d'), w = canvas.width, h = canvas.height
  const pad = { top: 20, right: 20, bottom: 30, left: 40 }
  const pw = w - pad.left - pad.right, ph = h - pad.top - pad.bottom
  ctx.clearRect(0, 0, w, h)
  const hours = data.hours || [], counts = data.counts || []
  if (!hours.length) { ctx.fillStyle = '#999'; ctx.font = '14px Microsoft YaHei'; ctx.textAlign = 'center'; ctx.fillText(t('admin.dashboard.noTraffic'), w / 2, h / 2); return }
  const maxC = Math.max(...counts, 1) * 1.2
  ctx.strokeStyle = '#e0d5c5'; ctx.beginPath(); ctx.moveTo(pad.left, pad.top); ctx.lineTo(pad.left, h - pad.bottom); ctx.lineTo(w - pad.right, h - pad.bottom); ctx.stroke()
  const barW = Math.min((pw / hours.length) * 0.7, 40), gapX = pw / hours.length
  counts.forEach((v, i) => {
    const x = pad.left + gapX * i + (gapX - barW) / 2, barH = (v / maxC) * ph, y = h - pad.bottom - barH
    const gradient = ctx.createLinearGradient(x, y, x, h - pad.bottom); gradient.addColorStop(0, '#e6b868'); gradient.addColorStop(1, '#bc8338')
    ctx.fillStyle = gradient; ctx.fillRect(x, y, barW, barH)
    ctx.fillStyle = '#999'; ctx.font = '10px Microsoft YaHei'; ctx.textAlign = 'center'
    if (parseInt(hours[i]) % 2 === 0) ctx.fillText(hours[i], pad.left + gapX * i + gapX / 2, h - pad.bottom + 14)
  })
}
</script>

<style scoped>
.dashboard { display: flex; flex-direction: column; gap: 24px; }
.stat-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }
.stat-card { background: #fff; border-radius: 12px; padding: 20px 24px; display: flex; align-items: center; gap: 16px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid #ede3d0; }
.stat-icon { font-size: 36px; }
.stat-value { font-size: 24px; font-weight: bold; color: var(--color-brown); }
.stat-label { font-size: 13px; color: #999; margin-top: 2px; }
.chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.chart-box { background: #fff; border-radius: 12px; padding: 20px 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid #ede3d0; }
.chart-box h3 { font-size: 15px; color: var(--color-brown); margin-bottom: 12px; }
.chart-box canvas { width: 100%; height: auto; }
.popular-box { background: #fff; border-radius: 12px; padding: 20px 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid #ede3d0; }
.popular-box h3 { font-size: 15px; color: var(--color-brown); margin-bottom: 12px; }
table { width: 100%; border-collapse: collapse; }
th { text-align: left; padding: 10px 12px; border-bottom: 2px solid #ede3d0; color: #999; font-size: 13px; }
td { padding: 10px 12px; border-bottom: 1px solid #f5f0e8; font-size: 14px; }
.rank { color: var(--color-gold); font-weight: bold; width: 40px; }
.count { color: var(--color-brown); font-weight: bold; width: 60px; }
.empty-tip { color: #999; text-align: center; padding: 20px; }
</style>
