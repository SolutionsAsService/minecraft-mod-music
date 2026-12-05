<script setup>
import { computed } from 'vue'
import { usePlayer } from '../usePlayer.js'
import { GAMES, mmss } from '../games.js'

const P = usePlayer()
const t = computed(() => P.state.track)
const frac = (el, e) => { const b = el.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - b.left) / b.width)) }
function key(e) {
  const step = { ArrowRight: 5, ArrowLeft: -5 }[e.key]
  if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); P.toggleCurrent() }
  else if (step) { e.preventDefault(); P.seekCurrent(Math.max(0, Math.min(1, (P.state.time + step) / (P.state.duration || 1)))) }
}
</script>
<template>
  <div v-if="t" id="bar" class="bar" role="region" aria-label="Player">
    <button class="bar-play" type="button" aria-label="Play or pause" :aria-pressed="P.state.playing" @click="P.toggleCurrent()"><span class="ico" aria-hidden="true"></span></button>
    <div class="bar-who"><b>{{ t.title }}</b><span>{{ GAMES[t.game].name }} · {{ t.cue }}</span></div>
    <span class="time">{{ mmss(P.state.time) }}</span>
    <div class="bar-seek" role="slider" tabindex="0" aria-label="Position" aria-valuemin="0" :aria-valuemax="Math.round(P.state.duration)" :aria-valuenow="Math.round(P.state.time)"
         :style="{ backgroundImage: `url(/spec/${t.id}.png)` }" @click="P.seekCurrent(frac($event.currentTarget, $event))" @keydown="key"><i class="head" :style="{ left: P.fraction.value * 100 + '%' }"></i></div>
    <span class="time">{{ mmss(P.state.duration) }}</span>
    <button class="bar-btn" type="button" :aria-pressed="P.state.loop" title="Loop this track, or play on down the list" @click="P.setLoop(!P.state.loop)">{{ P.state.loop ? 'Loop' : 'Play on' }}</button>
    <label class="bar-vol"><span class="sr">Volume</span><input type="range" min="0" max="1" step="0.05" :value="P.state.volume" @input="P.setVolume(+$event.target.value)"></label>
  </div>
</template>
