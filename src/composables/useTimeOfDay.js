import { ref, onUnmounted } from 'vue'

const TIME_PERIODS = [
  { name: '日出', startHour: 5, endHour: 7 },
  { name: '上午', startHour: 7, endHour: 11 },
  { name: '正午', startHour: 11, endHour: 14 },
  { name: '下午', startHour: 14, endHour: 17 },
  { name: '日落', startHour: 17, endHour: 19 },
  { name: '夜景', startHour: 19, endHour: 29 } // 29 = 次日5点
]

function getTimePeriod(hour) {
  for (const p of TIME_PERIODS) {
    if (hour >= p.startHour && hour < p.endHour) return p.name
  }
  return '夜景' // 0:00-5:00
}

export function useTimeOfDay() {
  const bgImage = ref('/正午.webp')

  function update() {
    const hour = new Date().getHours()
    const period = getTimePeriod(hour)
    bgImage.value = `/${period}.webp`
  }

  update()

  // 每分钟检查一次时段变化
  const timer = setInterval(update, 60000)

  onUnmounted(() => clearInterval(timer))

  return { bgImage }
}
