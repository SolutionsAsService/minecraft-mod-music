<script setup>
import Banner from '../components/Banner.vue'
import TrackRow from '../components/TrackRow.vue'
import { usePage } from '../usePage.js'
import { GAMES, byGame, totalOf, mmss, TITLE } from '../games.js'

const props = defineProps({ game: String })
const g = GAMES[props.game]
const ts = byGame(props.game)
usePage(props.game, `${g.name} · ${TITLE}`, `The ${ts.length} ${g.name} tracks for Minecraft: day, night, shrine, underground and boss, with scores and loops.`)
</script>
<template>
  <section :class="['modehero', 'modehero-' + game]"><Banner :game="game" uid="h" /><span class="shade" aria-hidden="true"></span>
    <div class="mh-text"><p class="eyebrow">{{ g.line }}</p><h1>{{ g.name }}</h1><p class="lede">{{ g.blurb }}</p>
      <p class="small">{{ ts.length }} tracks, {{ mmss(totalOf(ts)) }}. Mod: <a :href="'https://github.com/SolutionsAsService/' + g.repo"><code>{{ g.repo }}</code></a>, namespace <code>{{ g.modid }}</code>.</p></div></section>
  <section class="cards">
    <article v-for="t in ts" :key="t.id" class="card"><TrackRow tag="div" :t="t" :list="ts" />
      <p>{{ t.blurb }}</p><p class="when"><b>{{ t.cue }}</b> {{ t.trigger }} <router-link :to="'/t-' + t.id">Score and notes →</router-link></p></article>
  </section>
</template>
