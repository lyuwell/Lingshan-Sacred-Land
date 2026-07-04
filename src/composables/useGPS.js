import { ref } from 'vue'

const MAP_BOUNDS = {
  minLng: 120.09000, maxLng: 120.10500,
  minLat: 31.42000, maxLat: 31.43500
}

export function useGPS() {
  const gpsStatus = ref('idle')
  const realLat = ref(0)
  const realLng = ref(0)
  const visitorX = ref(50)
  const visitorY = ref(50)
  const currentScenicSpotName = ref('景区大门')
  let watchId = null

  function updateVisitorMapPercent(lng, lat) {
    let percentX = ((lng - MAP_BOUNDS.minLng) / (MAP_BOUNDS.maxLng - MAP_BOUNDS.minLng)) * 100
    let percentY = 100 - ((lat - MAP_BOUNDS.minLat) / (MAP_BOUNDS.maxLat - MAP_BOUNDS.minLat)) * 100
    visitorX.value = Math.max(5, Math.min(95, percentX))
    visitorY.value = Math.max(5, Math.min(95, percentY))

    if (visitorX.value > 25 && visitorX.value < 40) currentScenicSpotName.value = '梵宫'
    else if (visitorX.value > 40 && visitorX.value < 55) currentScenicSpotName.value = '灵山大佛'
    else if (visitorX.value > 55 && visitorX.value < 70) currentScenicSpotName.value = '九龙灌浴'
    else currentScenicSpotName.value = '灵山胜境风景区'
  }

  function simulateFallbackLocation() {
    gpsStatus.value = 'success'
    realLat.value = 31.42582 + (Math.random() - 0.5) * 0.001
    realLng.value = 120.09543 + (Math.random() - 0.5) * 0.001
    updateVisitorMapPercent(realLng.value, realLat.value)
  }

  function startTrack() {
    if (!navigator.geolocation) { gpsStatus.value = 'error'; return }
    gpsStatus.value = 'locating'
    watchId = navigator.geolocation.watchPosition(
      (position) => {
        realLat.value = position.coords.latitude
        realLng.value = position.coords.longitude
        gpsStatus.value = 'success'
        updateVisitorMapPercent(realLng.value, realLat.value)
      },
      () => { simulateFallbackLocation() },
      { enableHighAccuracy: true, timeout: 5000, maximumAge: 0 }
    )
  }

  function stopTrack() {
    if (watchId !== null) {
      navigator.geolocation.clearWatch(watchId)
      watchId = null
    }
  }

  return {
    gpsStatus, realLat, realLng, visitorX, visitorY,
    currentScenicSpotName, startTrack, stopTrack
  }
}
