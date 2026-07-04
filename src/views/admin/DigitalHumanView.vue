<template>
  <div class="dh-config">
    <div class="config-section">
      <h3>{{ t('admin.digitalHuman.appearance') }}</h3>
      <div class="form-row"><label>🎭 人物模型</label>
        <select v-model="selectedModel" @change="switchModel">
          <option v-for="m in modelList" :key="m.path" :value="m.path">{{ m.name }}</option>
        </select>
        <button class="apply-btn" @click="switchModel">应用</button>
      </div>
      <p v-if="modelMsg" class="model-toast">{{ modelMsg }}</p>
    </div>
    <div class="config-section">
      <h3>{{ t('admin.digitalHuman.voice') }}</h3>
      <div class="form-row"><label>{{ t('admin.digitalHuman.voicePreset') }}</label><select v-model="form.voice_preset" @change="onVoiceChange"><option v-for="v in (profiles.voice_presets || [])" :key="v.id" :value="v.id">{{ v.name || v.id }}</option></select></div>
      <div class="form-row"><label>{{ t('admin.digitalHuman.speed') }}</label><input type="range" min="0.5" max="2.0" step="0.1" v-model.number="form.voice_speed" /><span class="range-val">{{ form.voice_speed }}x</span></div>
      <div class="form-row"><label>{{ t('admin.digitalHuman.pitch') }}</label><input type="range" min="-20" max="20" step="1" v-model.number="form.voice_pitch" /><span class="range-val">{{ form.voice_pitch }}Hz</span></div>
    </div>
    <div class="config-section">
      <h3>{{ t('admin.digitalHuman.persona') }}</h3>
      <div class="form-row"><label>{{ t('admin.digitalHuman.name') }}</label><input type="text" v-model="form.persona_name" /></div>
      <div class="form-row"><label>{{ t('admin.digitalHuman.greeting') }}</label><input type="text" v-model="form.persona_greeting" /></div>
      <div class="form-row"><label>{{ t('admin.digitalHuman.personality') }}</label><input type="text" v-model="form.persona_personality" /></div>
    </div>
    <button class="save-btn" @click="save" :disabled="saving">{{ saving ? t('admin.digitalHuman.saving') : t('admin.digitalHuman.save') }}</button>
    <p v-if="msg" class="toast">{{ msg }}</p>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { apiService } from '../../services/ApiService.js'
import { useI18n } from '../../composables/useI18n.js'

const { t } = useI18n()

const modelList = [
  { name: '🐱 Haru (元气少女)', path: '/models/haru/Haru.model3.json' },
  { name: '🎸 Ren Foster', path: '/models/ren/Ren.model3.json' },
  { name: '🌸 Hiyori Momose', path: '/models/hiyori/Hiyori.model3.json' },
  { name: '👦 阳翔 Haruto', path: '/models/haruto/haruto.model.json' },
  { name: '🦊 千鹤 Senko (和风)', path: '/models/Senko_Normals/senko.model3.json' },
  { name: '🎀 Pio (偶像)', path: '/models/Pio/model.json' },
  { name: '💧 雫 Shizuku (文静)', path: '/models/shizuku/shizuku.model.json' },
]
const selectedModel = ref(localStorage.getItem('live2d_model') || modelList[0].path)
const modelMsg = ref('')

function switchModel() {
  localStorage.setItem('live2d_model', selectedModel.value)
  modelMsg.value = '模型已切换，刷新游客页面即可生效'
  setTimeout(() => modelMsg.value = '', 3000)
}
function onVoiceChange() {
  localStorage.setItem('voice_preset', form.voice_preset)
}
const profiles = ref({}), saving = ref(false), msg = ref('')
const form = reactive({ voice_preset: localStorage.getItem('voice_preset') || 'natori', voice_speed: 1.0, voice_pitch: 0, persona_name: '小景', persona_greeting: '欢迎来到景区！', persona_personality: '热情、专业、耐心' })
onMounted(async () => {
  const [config, profs] = await Promise.all([apiService.getDigitalHumanConfig(), apiService.getDigitalHumanProfiles()])
  profiles.value = profs
  if (config?.voice) {
    form.voice_preset = config.voice.tts_preset || form.voice_preset
    form.voice_speed = config.voice.speed || 1.0
    form.voice_pitch = config.voice.pitch || 0
  }
  if (config?.persona) {
    form.persona_name = config.persona.name || '小景'
    form.persona_greeting = config.persona.greeting || '欢迎来到景区！'
    form.persona_personality = config.persona.personality || '热情、专业、耐心'
  }
})
async function save() {
  saving.value = true; msg.value = ''
  try {
    await apiService.updateDigitalHumanConfig({
      appearance: { model: 'natori', clothing: 'default', skin: 'default' },
      voice: { tts_preset: form.voice_preset, speed: form.voice_speed, pitch: form.voice_pitch },
      persona: { name: form.persona_name, greeting: form.persona_greeting, personality: form.persona_personality, role: '导游' }
    })
    localStorage.setItem('voice_preset', form.voice_preset)
    msg.value = t('admin.digitalHuman.saveOk')
  } catch (e) { msg.value = t('admin.digitalHuman.saveFail') + ': ' + e.message }
  saving.value = false; setTimeout(() => msg.value = '', 3000)
}
</script>

<style scoped>
.dh-config { max-width: 680px; display: flex; flex-direction: column; gap: 24px; }
.config-section { background: #fff; border-radius: 12px; padding: 20px 24px; border: 1px solid #ede3d0; box-shadow: 0 2px 8px rgba(0,0,0,0.04); }
.config-section h3 { font-size: 16px; color: var(--color-brown); margin-bottom: 16px; }
.form-row { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.form-row label { width: 80px; font-size: 14px; color: #888; flex-shrink: 0; }
.form-row input[type="text"], .form-row select { flex: 1; padding: 8px 12px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; outline: none; font-family: inherit; }
.form-row input[type="text"]:focus, .form-row select:focus { border-color: var(--color-gold); }
.form-row input[type="range"] { flex: 1; accent-color: var(--color-gold); }
.range-val { width: 45px; font-size: 13px; color: var(--color-brown); font-weight: bold; }
.apply-btn { padding: 6px 16px; background: var(--color-gold); color: #fff; border: none; border-radius: 6px; font-size: 13px; cursor: pointer; }
.apply-btn:hover { opacity: 0.8; }
.save-btn { padding: 12px 32px; background: linear-gradient(135deg, #bc8338, var(--color-brown)); color: #fff; border: none; border-radius: 8px; font-size: 15px; font-weight: bold; cursor: pointer; align-self: flex-start; }
.save-btn:hover { opacity: 0.9; } .save-btn:disabled { opacity: 0.6; cursor: default; }
.toast { font-size: 14px; color: var(--color-brown); }
.model-toast { font-size: 13px; color: #e6b868; background: rgba(230,184,104,0.1); padding: 8px 12px; border-radius: 8px; margin-top: 8px; }
</style>
