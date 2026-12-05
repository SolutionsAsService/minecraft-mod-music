<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Mark from './components/Mark.vue'
import PlayerBar from './components/PlayerBar.vue'
import { usePlayer } from './usePlayer.js'
import { byId } from './games.js'

const route = useRoute()
const P = usePlayer()
const items = [['/', 'Listen', 'index'], ['/khemet', 'Khemet', 'khemet'], ['/olympia', 'Olympia', 'olympia'], ['/asgard', 'Asgard', 'asgard'], ['/mod', 'The mod', 'mod'], ['/scores', 'Scores', 'scores'], ['/about', 'About', 'about']]
const mode = computed(() => {
  if (route.meta.mode) return route.meta.mode
  const t = route.params.id && byId(route.params.id)
  return t ? t.game : 'all'
})
function onKey(e) {
  if (e.key === ' ' && !e.target.closest('button, a, input, [role=slider], textarea')) { e.preventDefault(); P.toggleCurrent() }
}
</script>
<template>
  <div :class="['shell', 'm-' + mode, { 'has-bar': P.state.track }]" @keydown="onKey">
    <a class="skip" href="#main">Skip to content</a>
    <header class="top">
      <router-link class="brand" to="/"><Mark />Minecraft <b>Mod Music</b></router-link>
      <nav aria-label="Main"><router-link v-for="[to, label, key] in items" :key="to" :to="to" :aria-current="route.meta.nav === key ? 'page' : null">{{ label }}</router-link></nav>
    </header>
    <main id="main"><router-view /></main>
    <footer class="foot">
      <div><p>Scores by SolutionsAsService, rendered by <code>gdmusic</code>: the same score is always the same audio. Not affiliated with Mojang or Microsoft; Minecraft is a trademark of its owner.</p>
        <p class="small">Every figure here is computed from the scores and the rendered audio. How a track sounds, and how it plays in the game, is unverified until a person has heard it there.</p></div>
      <p class="foot-links"><a href="https://github.com/SolutionsAsService/minecraft-mod-music">Source on GitHub</a> · <router-link to="/mod">The mod</router-link> · <router-link to="/about">About</router-link></p>
    </footer>
    <PlayerBar />
  </div>
</template>
