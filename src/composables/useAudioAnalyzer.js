import { ref, onUnmounted } from 'vue'

export function useAudioAnalyzer() {
  const volume = ref(0)
  let audioCtx = null
  let analyser = null
  let source = null
  let interval = null
  let connected = false

  function connect(audioEl) {
    if (connected || !audioEl) return
    try {
      audioCtx = new (window.AudioContext || window.webkitAudioContext)()
      analyser = audioCtx.createAnalyser()
      analyser.fftSize = 256
      source = audioCtx.createMediaElementSource(audioEl)
      source.connect(analyser)
      analyser.connect(audioCtx.destination)
      connected = true

      const data = new Uint8Array(analyser.frequencyBinCount)
      interval = setInterval(() => {
        if (!analyser) return
        analyser.getByteFrequencyData(data)
        const avg = data.reduce((a, b) => a + b, 0) / data.length
        volume.value = Math.min(1, avg / 128)
      }, 50)
    } catch (e) {
      console.warn('AudioAnalyzer init failed:', e)
    }
  }

  function disconnect() {
    clearInterval(interval)
    interval = null
    try { source?.disconnect() } catch {}
    try { analyser?.disconnect() } catch {}
    try { audioCtx?.close() } catch {}
    audioCtx = null
    analyser = null
    source = null
    connected = false
    volume.value = 0
  }

  onUnmounted(() => disconnect())

  return { volume, connect, disconnect }
}
