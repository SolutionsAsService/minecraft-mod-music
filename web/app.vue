<script setup>
const route = useRoute()

const P = usePlayer()
const items = [['/', 'Listen', 'index'], ['/khemet', 'Khemet', 'khemet'], ['/olympia', 'Olympia', 'olympia'], ['/asgard', 'Asgard', 'asgard'], ['/mod', 'The mod', 'mod'], ['/scores', 'Scores', 'scores'], ['/about', 'About', 'about']]
const section = computed(() => {
  const p = route.path.replace(/^\//, '')
  if (p === '') return 'index'
  if (p.startsWith('t-')) return 'track'
  return p
})
const mode = computed(() => {
  if (GAMES[section.value]) return section.value
  const t = section.value === 'track' && byId(String(route.params.id))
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
      <NuxtLink class="brand" to="/"><Mark />Minecraft <b>Mod Music</b></NuxtLink>
      <nav aria-label="Main"><NuxtLink v-for="[to, label, key] in items" :key="to" :to="to" :aria-current="section === key ? 'page' : null">{{ label }}</NuxtLink></nav>
    </header>
    <main id="main"><NuxtPage /></main>
    <footer class="foot">
      <div><p>Scores by SolutionsAsService, rendered by <code>gdmusic</code>: the same score is always the same audio. Not affiliated with Mojang or Microsoft; Minecraft is a trademark of its owner.</p>
        <p class="small">Every figure here is computed from the scores and the rendered audio. How a track sounds, and how it plays in the game, is unverified until a person has heard it there.</p></div>
      <p class="foot-links"><a href="https://github.com/SolutionsAsService/minecraft-mod-music">Source on GitHub</a> · <NuxtLink to="/mod">The mod</NuxtLink> · <NuxtLink to="/about">About</NuxtLink></p>
    </footer>
    <PlayerBar />
  </div>
</template>
