<script setup>
import Banner from '~/components/Banner.vue'
import TrackRow from '~/components/TrackRow.vue'
import { GAMES, byGame, totalOf, mmss, TITLE } from '~/utils/games'

const game = String(useRoute().params.game)
if (!GAMES[game]) throw createError({ statusCode: 404, statusMessage: 'No such mode', fatal: true })
const g = GAMES[game]
const ts = byGame(game)
usePage(game, `${g.name} · ${TITLE}`, `The ${ts.length} ${g.name} tracks for Minecraft: day, night, shrine, underground and boss, with scores and loops.`)
</script>
<template>
  <section :class="['modehero', 'modehero-' + game]"><Banner :game="game" uid="h" /><span class="shade" aria-hidden="true"></span>
    <div class="mh-text"><p class="eyebrow">{{ g.line }}</p><h1>{{ g.name }}</h1><p class="lede">{{ g.blurb }}</p>
      <p class="small">{{ ts.length }} tracks, {{ mmss(totalOf(ts)) }}. Mod: <a :href="'https://github.com/SolutionsAsService/' + g.repo"><code>{{ g.repo }}</code></a>, namespace <code>{{ g.modid }}</code>.</p></div></section>
  <section class="cards">
    <article v-for="t in ts" :key="t.id" class="card"><TrackRow tag="div" :t="t" :list="ts" />
      <p>{{ t.blurb }}</p><p class="when"><b>{{ t.cue }}</b> {{ t.trigger }} <NuxtLink :to="'/t-' + t.id">Score and notes →</NuxtLink></p></article>
  </section>
</template>
