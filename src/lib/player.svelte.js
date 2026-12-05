// One Audio element for the whole app, shared by every track row and the fixed player bar.
// Created on first use in the browser, never while prerendering.
export const player = $state({ track: null, list: [], playing: false, time: 0, duration: 0, loop: true, volume: 1 })

let audio = null
let raf = 0

const length = () => (audio && isFinite(audio.duration) && audio.duration) || (player.track && player.track.duration_s) || 1
function tick() { player.time = audio.currentTime; player.duration = length(); raf = requestAnimationFrame(tick) }

function ensure() {
  if (audio) return audio
  audio = new Audio()
  audio.preload = 'none'
  audio.loop = player.loop
  audio.addEventListener('play', () => { player.playing = true; cancelAnimationFrame(raf); tick() })
  audio.addEventListener('pause', () => { player.playing = false; cancelAnimationFrame(raf); player.time = audio.currentTime })
  audio.addEventListener('loadedmetadata', () => { player.duration = length() })
  audio.addEventListener('ended', () => {          // only fires when looping is off: play on down the same list
    const i = player.list.findIndex((t) => t.id === player.track.id)
    const next = player.list[(i + 1) % player.list.length]
    if (next && next.id !== player.track.id) { load(next, player.list); audio.play() }
  })
  return audio
}

function load(t, list) {
  const a = ensure()
  if (list && list.length) player.list = list
  if (player.track && player.track.id === t.id) return
  player.track = t
  player.time = 0
  player.duration = t.duration_s
  a.src = `/audio/${t.id}.ogg`
  if ('mediaSession' in navigator) navigator.mediaSession.metadata = new MediaMetadata({ title: t.title, artist: 'Minecraft Mod Music', album: t.game })
}

export const isCurrent = (t) => !!player.track && player.track.id === t.id
export const isPlaying = (t) => isCurrent(t) && player.playing
export const fraction = () => (player.track ? Math.min(1, player.time / (player.duration || player.track.duration_s)) : 0)

export function toggle(t, list) {
  const a = ensure()
  if (isCurrent(t) && !a.paused) { a.pause(); return }
  load(t, list); a.play()
}
export function toggleCurrent() { if (audio && player.track) (audio.paused ? audio.play() : audio.pause()) }
export function seek(t, f, list) {
  const a = ensure()
  load(t, list)
  const go = () => { a.currentTime = f * length(); player.time = a.currentTime; a.play() }
  if (a.readyState > 0) go(); else { a.addEventListener('loadedmetadata', go, { once: true }); a.load() }
}
export function seekCurrent(f) { if (audio && player.track) { audio.currentTime = f * length(); player.time = audio.currentTime } }
export function setLoop(on) { player.loop = on; if (audio) audio.loop = on }
export function setVolume(v) { player.volume = v; if (audio) audio.volume = v }
