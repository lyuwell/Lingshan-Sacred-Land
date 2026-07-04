<template>
  <div :class="['chat-window-wrapper', { 'is-hidden': !visible }]">
    <div class="chat-window">
      <div class="image-close-hotspot" @click="$emit('close')" title="关闭"></div>
      <div class="chat-messages" ref="messageBox">
        <div
          v-for="(msg, index) in messages"
          :key="index"
          :class="['message-item', msg.type === 'user' ? 'user-msg' : 'ai-msg']"
        >
          <div class="avatar">{{ msg.type === 'user' ? userAvatar : aiAvatar }}</div>
          <div class="msg-bubble">
            {{ msg.text }}
            <div v-if="msg.options" class="option-buttons">
              <button
                v-for="(opt, oi) in msg.options"
                :key="oi"
                class="option-btn"
                @click="$emit('select-option', opt)"
              >{{ opt.label }}</button>
            </div>
            <div v-if="msg.audioUrl" class="audio-badge" @click="$emit('replay-audio', msg.audioUrl)">🎵 点击重播</div>
          </div>
        </div>
      </div>
      <div class="chat-input-bar">
        <button
          :class="['icon-btn', 'voice-btn', { 'recording-active': isRecording }]"
          @click="$emit('toggle-recording')"
        >
          {{ isRecording ? '🟥' : '🎤' }}
        </button>
        <div class="input-wrapper">
          <input
            type="text"
            v-model="inputText"
            @keyup.enter="onSend"
            :placeholder="placeholder"
          />
        </div>
        <button class="icon-btn collect-btn">⭐</button>
        <button class="icon-btn cam-btn" @click="triggerCamera">📷</button>
        <input ref="fileInput" type="file" accept="image/*" capture="environment" hidden @change="onFilePicked" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'

const props = defineProps({
  visible: { type: Boolean, default: false },
  messages: { type: Array, default: () => [] },
  isRecording: { type: Boolean, default: false },
  placeholder: { type: String, default: '请输入...' },
  userAvatar: { type: String, default: '客' },
  aiAvatar: { type: String, default: '弥' }
})

const emit = defineEmits(['close', 'send', 'toggle-recording', 'replay-audio', 'take-photo', 'select-option'])

const inputText = ref('')
const messageBox = ref(null)
const fileInput = ref(null)

function triggerCamera() {
  fileInput.value?.click()
}

function onFilePicked(e) {
  const file = e.target.files[0]
  if (!file) return
  emit('take-photo', file)
  // 重置以便重复选同一文件也能触发
  e.target.value = ''
}

function onSend() {
  const text = inputText.value.trim()
  if (!text) return
  emit('send', text)
  inputText.value = ''
}

function scrollToBottom() {
  nextTick(() => {
    if (messageBox.value) messageBox.value.scrollTop = messageBox.value.scrollHeight
  })
}

watch(() => props.messages.length, scrollToBottom)
watch(() => props.visible, (v) => { if (v) scrollToBottom() })

defineExpose({ triggerCamera })
</script>

<style scoped>
.chat-window-wrapper {
  position: absolute; top: 10%; right: 2%; z-index: 10;
  display: flex; align-items: center; transition: transform 0.4s ease;
}
.chat-window-wrapper.is-hidden { transform: translateX(calc(min(440px, 90vw) + 2vw)); }
.chat-window {
  width: min(440px, 88vw); height: 75vh;
  background: url("/images/聊天框.png") no-repeat center center; background-size: 100% 100%;
  padding: 76px 28px 85px 28px; box-sizing: border-box;
  display: flex; flex-direction: column; position: relative;
}
.image-close-hotspot {
  position: absolute; top: 22px; right: 22px; width: 30px; height: 30px; cursor: pointer;
}
.chat-messages {
  flex: 1; overflow-y: auto; display: flex; flex-direction: column;
  gap: 16px; padding-right: 4px; white-space: pre-line;
}
.message-item { display: flex; align-items: flex-start; gap: 10px; max-width: 88%; }
.ai-msg { align-self: flex-start; }
.user-msg { align-self: flex-end; flex-direction: row-reverse; }
.avatar {
  width: 38px; height: 38px; border-radius: 50%; background: #ecdcb9;
  display: flex; align-items: center; justify-content: center;
  color: #694c34; font-weight: bold;
}
.user-msg .avatar { background: #8fa4b7; color: #fff; }
.msg-bubble {
  padding: 10px 14px; border-radius: 10px; font-size: 14.5px;
  line-height: 1.5; box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}
.ai-msg .msg-bubble { background: #fffdf9; border: 1px solid #e9dfcc; color: #5c3e2b; }
.user-msg .msg-bubble { background: #509cb9; color: #ffffff; }
.option-buttons { display: flex; gap: 8px; margin-top: 10px; flex-wrap: wrap; }
.option-btn {
  padding: 8px 16px; border-radius: 20px; border: 2px solid #bc8338;
  background: #fff9e8; color: #834920; font-size: 14px; font-weight: bold;
  cursor: pointer; transition: all 0.2s;
}
.option-btn:hover { background: #bc8338; color: #fff; }
.option-btn:active { transform: scale(0.95); }
.audio-badge { margin-top: 6px; color: #b8860b; cursor: pointer; font-size: 13px; }
.chat-input-bar { display: flex; align-items: center; gap: 8px; margin-top: 10px; }
.icon-btn {
  width: 38px; height: 38px; border-radius: 50%; border: 1px solid #c8a879;
  background: #fdf5e2; cursor: pointer; display: flex;
  align-items: center; justify-content: center;
}
.icon-btn.recording-active { background: #ff4e4e; color: #fff; }
.input-wrapper { flex: 1; }
.input-wrapper input {
  width: 100%; height: 38px; border-radius: 20px;
  border: 1px solid #ddc9a6; padding: 0 14px; outline: none;
}
</style>
