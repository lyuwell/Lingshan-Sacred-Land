<template>
  <div ref="wrapRef" class="live2d-stage"></div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { loadOml2d } from 'oh-my-live2d'

const props = defineProps({
  talking: { type: Boolean, default: false },
  volume: { type: Number, default: 0 },
})

const wrapRef = ref(null)
let oml2d = null
let coreModel = null
let tickerFn = null
let phase = 0

const MODELS = {
  '/models/haru/Haru.model3.json':               { s: 0.16, r: 0, p: [0, 0] },
  '/models/ren/Ren.model3.json':                { s: 0.14, r: 0, p: [0, 0] },
  '/models/hiyori/Hiyori.model3.json':          { s: 0.14, r: 0, p: [0, 0] },
  '/models/haruto/haruto.model.json':           { s: 0.12, r: 0, p: [0, 10] },
  '/models/Senko_Normals/senko.model3.json':    { s: 0.18, r: 5, p: [0, -5] },
  '/models/Pio/model.json':                     { s: 0.16, r: 0, p: [0, 10] },
  '/models/shizuku/shizuku.model.json':         { s: 0.14, r: 0, p: [0, 12] },
}

onMounted(() => {
  if (!wrapRef.value) return
  const path = localStorage.getItem('live2d_model') || '/models/haruto/haruto.model.json'
  const cfg = MODELS[path] || { s: 0.16, r: 0, p: [0, 0] }

  oml2d = loadOml2d({
    parentElement: wrapRef.value,
    models: [{ path, scale: cfg.s, position: cfg.p, rotation: cfg.r }],
    stageStyle: { position: 'absolute', top: '0', left: '0', width: '100%', height: '100%', pointerEvents: 'none' },
    menus: { disable: true }, tips: { disable: true }, statusBar: { disable: true },
    mobileDisplay: true,
  })

  let attempts = 0
  const waiter = setInterval(() => {
    const core = oml2d?.models?.model?.internalModel?.coreModel
    const ticker = oml2d?.pixiApp?.app?.ticker
    if (core && ticker) {
      clearInterval(waiter)
      coreModel = core
      console.log('✅ 嘴巴就绪 PIXI ticker (第' + (attempts + 1) + '次)')

      // 测试张嘴
      core.setParameterValueById('ParamMouthOpenY', 0.7)
      setTimeout(() => core.setParameterValueById('ParamMouthOpenY', 0), 800)

      // requestAnimationFrame + setInterval 双重覆盖，确保不被动画抢走
      const setMouth = () => {
        if (props.talking) {
          phase += 0.06
          const v = 0.2 + Math.abs(Math.sin(phase)) * 0.3
          core.setParameterValueById('ParamMouthOpenY', v)
        } else {
          core.setParameterValueById('ParamMouthOpenY', 0)
        }
      }
      const rafId = requestAnimationFrame(function loop() {
        setMouth()
        coreModel._rafId = requestAnimationFrame(loop)
      })
      const intId = setInterval(setMouth, 5)
      coreModel._rafId = rafId
      coreModel._intId = intId
    }
    if (++attempts >= 60) clearInterval(waiter)
  }, 200)
})

watch(() => props.talking, (t) => {
  console.log('🔊 talking:', t)
  if (coreModel) coreModel.setParameterValueById('ParamMouthOpenY', t ? 0.5 : 0)
})

onUnmounted(() => {
  if (coreModel?._rafId) cancelAnimationFrame(coreModel._rafId)
  if (coreModel?._intId) clearInterval(coreModel._intId)
  const ticker = oml2d?.pixiApp?.app?.ticker
  if (ticker && tickerFn) ticker.remove(tickerFn)
  tickerFn = null; coreModel = null
  try { oml2d?.destroy?.() } catch {}
  oml2d = null
})
</script>

<style scoped>
.live2d-stage { width: 100%; height: 100%; position: relative; overflow: hidden; min-height: 300px; }
</style>
