// One Audio element for the whole app, shared by every track row and the fixed player bar.
// Created on first use in the browser, never during static rendering.
import { reactive, computed } from 'vue'

const state = reactive({ track: null, list: [], playing: false, time: 0, duration: 0, loop: true, volume: 1 })
let audio = null
let raf = 0

function fmtDur() { return (audio && isFinite(audio.duration) && audio.duration) || (state.track && state.track.duration_s) || 1 }
function tick() { state.time = audio.currentTime; state.duration = fmtDur(); raf = requestAnimationFrame(tick) }

function ensure() {
  if (audio) return audio
  audio = new Audio()
  audio.preload = 'none'
  audio.loop = state.loop
  audio.addEventListener('play', () => { state.playing = true; cancelAnimationFrame(raf); tick() })
  audio.addEventListener('pause', () => { state.playing = false; cancelAnimationFrame(raf); state.time = audio.currentTime })
  audio.addEventListener('loadedmetadata', () => { state.duration = fmtDur() })
  audio.addEventListener('ended', () => {          // only fires when looping is off: play on down the same list
    const i = state.list.findIndex((t) => t.id === state.track.id)
    const next = state.list[(i + 1) % state.list.length]
    if (next && next.id !== state.track.id) { load(next, state.list); audio.play() }
  })
  return audio
}

function load(t, list) {
  const a = ensure()
  state.list = list && list.length ? list : state.list
  if (state.track && state.track.id === t.id) return
  state.track = t
  state.time = 0
  state.duration = t.duration_s
  a.src = `/audio/${t.id}.ogg`
  if ('mediaSession' in navigator) navigator.mediaSession.metadata = new MediaMetadata({ title: t.title, artist: 'Minecraft Mod Music', album: t.game })
}

export function usePlayer() {
  return {
    state,
    fraction: computed(() => (state.track ? Math.min(1, state.time / (state.duration || state.track.duration_s)) : 0)),
    isCurrent: (t) => !!state.track && state.track.id === t.id,
    isPlaying: (t) => !!state.track && state.track.id === t.id && state.playing,
    toggle(t, list) {
      const a = ensure()
      if (state.track && state.track.id === t.id && !a.paused) { a.pause(); return }
      load(t, list); a.play()
    },
    toggleCurrent() { if (!audio || !state.track) return; audio.paused ? audio.play() : audio.pause() },
    seek(t, f, list) {
      const a = ensure()
      load(t, list)
      const go = () => { a.currentTime = f * fmtDur(); state.time = a.currentTime; a.play() }
      if (a.readyState > 0) go(); else { a.addEventListener('loadedmetadata', go, { once: true }); a.load() }
    },
    seekCurrent(f) { if (audio && state.track) { audio.currentTime = f * fmtDur(); state.time = audio.currentTime } },
    setLoop(on) { state.loop = on; if (audio) audio.loop = on },
    setVolume(v) { state.volume = v; if (audio) audio.volume = v },
  }
}
