<script setup>
import { computed } from 'vue'
import TrackRow from '~/components/TrackRow.vue'
import { GAMES, byId, byGame, mmss, TITLE } from '~/utils/games'

const t = byId(String(useRoute().params.id))
if (!t) throw createError({ statusCode: 404, statusMessage: 'No such track', fatal: true })
const g = GAMES[t.game]
const meter = t.meter !== 6 ? `${t.meter}/4` : '6/8'
const bars = (s) => `bars ${s.start_bar}–${s.start_bar + s.bars - 1}`
const form = t.sections.map((s) => `${s.name} (${bars(s)}, ${mmss(s.start_s)})`).join('; ')
const sounds = JSON.stringify({ [`music.${t.id}`]: { sounds: [{ name: `${g.modid}:music/${t.id}`, stream: true }] } }, null, 2)
usePage(`t-${t.id}`, `${t.title} · ${g.name} · ${TITLE}`, `${t.title}: ${t.blurb}`)
</script>
<template>
  <section :class="['trackhead', 'trackhead-' + t.game]"><p class="eyebrow"><NuxtLink :to="'/' + t.game">{{ g.name }}</NuxtLink> · {{ t.role }}</p><h1>{{ t.title }}</h1><p class="lede">{{ t.blurb }}</p></section>
  <section class="stage"><ul class="list list-solo"><TrackRow :t="t" :list="byGame(t.game)" /></ul>
    <ol class="form" aria-label="Form of the piece"><li v-for="s in t.sections" :key="s.name + s.start_bar" :style="{ flex: (s.end_s - s.start_s).toFixed(2) }"
        :title="`${s.name}: ${bars(s)}, ${mmss(s.start_s)}–${mmss(s.end_s)}`"><span>{{ s.name }}</span><em>{{ mmss(s.start_s) }}</em></li></ol></section>
  <section class="facts"><dl>
    <div><dt>Key</dt><dd>{{ t.tonic }} {{ t.mode.replace('_', ' ') }}</dd></div><div><dt>Tempo</dt><dd>{{ t.tempo }} bpm</dd></div><div><dt>Meter</dt><dd>{{ meter }}</dd></div>
    <div><dt>Loop</dt><dd>{{ mmss(t.duration_s) }} · {{ t.bars }} bars</dd></div><div><dt>Loudness</dt><dd>{{ t.lufs }} LUFS</dd></div>
    <div><dt>Loop seam</dt><dd>{{ t.seam_ratio }} <small>under 1.5 is clean</small></dd></div></dl>
    <p><b>Instruments</b> {{ t.instruments.join(', ') }}.</p><p><b>Form</b> {{ form }}.</p>
    <p class="dl"><a class="btn" :href="`/audio/${t.id}.ogg`" download>Download OGG · {{ Math.floor(t.ogg_bytes / 1024) }} KB</a> <a class="btn" :href="`/scores/${t.id}.json`" download>Download score · JSON</a></p></section>
  <section class="use"><h2>In the game</h2>
    <p><b>{{ t.cue }}.</b> {{ t.trigger }}. The sound event is <code>{{ g.modid }}:music.{{ t.id }}</code>; the cue rules are in <code>assets/{{ g.modid }}/music_cues.json</code> in the mod.</p>
    <pre><code>{{ sounds }}</code></pre></section>
</template>
