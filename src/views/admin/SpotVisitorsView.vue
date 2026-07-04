<template>
  <div class="spot-visitors">
    <div class="header-row">
      <h3>{{ t('admin.spotVisitors.title') }}</h3>
      <span class="refresh-hint">{{ t('admin.spotVisitors.hint') }}</span>
    </div>
    <div class="spot-grid">
      <div v-for="(count, name) in counts" :key="name" class="spot-card" :class="crowdLevel(count)">
        <div class="spot-rank">{{ rankEmoji(count) }}</div>
        <div class="spot-info"><h4>{{ name }}</h4><div class="count-bar"><div class="count-fill" :style="{ width: barWidth(count) }"></div></div></div>
        <div class="spot-count">{{ count }}<span class="unit">{{ t('admin.spotVisitors.unit') }}</span></div>
      </div>
    </div>
    <div class="total-row">{{ t('admin.spotVisitors.total') }}：<strong>{{ totalVisitors }}</strong> {{ t('admin.spotVisitors.unit') }}</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { apiService } from '../../services/ApiService.js'
import { useI18n } from '../../composables/useI18n.js'

const { t } = useI18n()
const counts = ref({})
let timer = null
onMounted(() => { fetchData(); timer = setInterval(fetchData, 5000) })
onUnmounted(() => clearInterval(timer))
async function fetchData() { try { counts.value = await apiService.getSpotVisitors() } catch {} }
const totalVisitors = computed(() => Object.values(counts.value).reduce((a, b) => a + b, 0))
const maxCount = computed(() => Math.max(...Object.values(counts.value), 1))
function barWidth(c) { return maxCount.value ? (c / maxCount.value * 100) + '%' : '0%' }
function crowdLevel(c) { if (c >= 30) return 'crowded'; if (c >= 10) return 'normal'; return 'quiet' }
function rankEmoji(c) { if (c >= 30) return '🔴'; if (c >= 10) return '🟡'; return '🟢' }
</script>

<style scoped>
.spot-visitors { max-width: 800px; }
.header-row { display: flex; align-items: baseline; gap: 12px; margin-bottom: 16px; }
.header-row h3 { color: var(--color-brown); font-size: 17px; }
.refresh-hint { color: #bbb; font-size: 12px; }
.spot-grid { display: flex; flex-direction: column; gap: 8px; }
.spot-card { display: flex; align-items: center; gap: 12px; background: #fff; border-radius: 10px; padding: 14px 18px; border: 1px solid #ede3d0; transition: all 0.3s; }
.spot-card.crowded { border-left: 4px solid #ff4d4f; background: #fff2f0; }
.spot-card.normal  { border-left: 4px solid #faad14; background: #fffbe6; }
.spot-card.quiet   { border-left: 4px solid #52c41a; }
.spot-rank { font-size: 22px; width: 32px; text-align: center; }
.spot-info { flex: 1; }
.spot-info h4 { font-size: 14px; color: var(--color-brown); margin-bottom: 4px; }
.count-bar { height: 6px; background: #f0e8d8; border-radius: 3px; overflow: hidden; }
.count-fill { height: 100%; background: var(--color-gold); border-radius: 3px; transition: width 0.5s ease; }
.spot-count { font-size: 20px; font-weight: bold; color: var(--color-brown); min-width: 48px; text-align: right; }
.spot-count .unit { font-size: 13px; font-weight: normal; color: #999; margin-left: 2px; }
.total-row { margin-top: 16px; text-align: right; font-size: 14px; color: #999; }
.total-row strong { color: var(--color-brown); font-size: 18px; }
</style>
