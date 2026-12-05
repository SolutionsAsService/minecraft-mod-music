<script setup>
import { usePlayer } from '../usePlayer.js'
import { mmss } from '../games.js'

const props = defineProps({ t: Object, list: Array, tag: { type: String, default: 'li' } })
const P = usePlayer()
const frac = (el, e) => { const b = el.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - b.left) / b.width)) }
const head = () => (P.isCurrent(props.t) ? P.fraction.value * 100 : 0) + '%'
function key(e) {
  if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); P.toggle(props.t, props.list); return }
  const step = { ArrowRight: 5, ArrowLeft: -5 }[e.key]
  if (step) {
    e.preventDefault()
    const base = P.isCurrent(props.t) ? P.state.time : 0
    P.seek(props.t, Math.max(0, Math.min(1, (base + step) / props.t.duration_s)), props.list)
  }
}
</script>
<template>
  <component :is="tag" :class="['row', 'row-' + t.game, { on: P.isPlaying(t) }]" :data-id="t.id">
    <button class="pl" type="button" :aria-label="'Play ' + t.title" :aria-pressed="P.isPlaying(t)" @click="P.toggle(t, list)"><span class="ico" aria-hidden="true"></span></button>
    <div class="meta">
      <router-link class="ti" :to="'/t-' + t.id">{{ t.title }}</router-link>
      <span class="sub"><b :class="['chip', 'chip-' + t.game]">{{ t.cue }}</b>{{ mmss(t.duration_s) }} · {{ t.tempo }} bpm · {{ t.tonic }} {{ t.mode.replace('_', ' ') }}</span>
    </div>
    <div class="strip" role="slider" tabindex="0" :aria-label="'Position in ' + t.title" aria-valuemin="0" :aria-valuemax="Math.round(t.duration_s)"
         :aria-valuenow="P.isCurrent(t) ? Math.round(P.state.time) : 0" :style="{ backgroundImage: `url(/spec/${t.id}.png)` }"
         @click="P.seek(t, frac($event.currentTarget, $event), list)" @keydown="key"><i class="head" :style="{ left: head() }"></i></div>
  </component>
</template>
