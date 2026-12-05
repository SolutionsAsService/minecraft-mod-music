<script setup>
import Banner from '../components/Banner.vue'
import TrackRow from '../components/TrackRow.vue'
import { usePlayer } from '../usePlayer.js'
import { usePage } from '../usePage.js'
import { GAMES, tracks, meta, byGame, totalOf, mmss, TITLE } from '../games.js'

const P = usePlayer()
const cues = [
  ['Day and night', "Inside each mod's own biomes the track follows the sun."],
  ['Shrines', 'Near an altar, a temple or a rune circle, the shrine piece takes over.'],
  ['Underground', 'Below the surface with no sky overhead: the slow, sparse pieces.'],
  ['Bosses', 'A boss close by starts its own theme at once and loops until it is gone.'],
  ['Heights', 'Olympus plays on high ground, from y 130 up.'],
]
usePage('', `${TITLE} · music for the Khemet, Olympia and Asgard mods`,
  `${tracks.length} tracks for the Khemet, Olympia and Asgard Minecraft mods, played by cue: day, night, shrine, underground and boss. Listen, read the scores, get the mod.`)
</script>
<template>
  <section class="hero" aria-labelledby="h1">
    <p class="eyebrow">Fabric · Minecraft 1.21.4</p>
    <h1 id="h1">Music for Khemet, Olympia and&nbsp;Asgard.</h1>
    <p class="lede"><strong>{{ tracks.length }} tracks, {{ mmss(totalOf(tracks)) }}.</strong> Written as data, rendered by code, and played by cue inside the mods: by day and by night, at the altar, underground, in the boss fight.</p>
    <p class="actions">
      <button class="btn btn-primary" type="button" id="play-first" @click="P.toggle(tracks[0], tracks)">▶ Play something</button>
      <a v-if="meta.jar" class="btn btn-line" :href="'/downloads/' + meta.jar.name" download>Download the mod · {{ (meta.jar.size / 1048576).toFixed(1) }} MB</a>
      <router-link class="btn" to="/mod">How the mod works</router-link>
    </p>
  </section>
  <section class="panels" aria-label="The three worlds">
    <router-link v-for="g in GAMES" :key="g.id" :class="['panel', 'panel-' + g.id]" :to="'/' + g.id">
      <Banner :game="g.id" uid="p" /><span class="shade" aria-hidden="true"></span>
      <span class="pn"><small>{{ g.line }}</small><strong>{{ g.name }}</strong><em>{{ byGame(g.id).length }} tracks · {{ mmss(totalOf(byGame(g.id))) }}</em></span>
    </router-link>
  </section>
  <section v-for="g in GAMES" :key="g.id" :class="['mode', 'mode-' + g.id]" :aria-labelledby="'h-' + g.id">
    <div class="mode-head"><h2 :id="'h-' + g.id">{{ g.name }}</h2><p>{{ g.blurb }}</p><router-link class="more" :to="'/' + g.id">All {{ g.name }} tracks →</router-link></div>
    <ul class="list"><TrackRow v-for="t in byGame(g.id)" :key="t.id" :t="t" :list="tracks" /></ul>
  </section>
  <section class="cues" aria-labelledby="h-cues"><h2 id="h-cues">What plays when</h2>
    <ul><li v-for="[c, d] in cues" :key="c"><b>{{ c }}</b><span>{{ d }}</span></li></ul>
    <p><router-link class="more" to="/mod">Cues, commands and install →</router-link></p></section>
</template>
