<script setup>
import { usePage } from '../usePage.js'
import { figures, TITLE } from '../games.js'

usePage('about', `About · ${TITLE}`, 'What Minecraft Mod Music measures, what it does not, and who made it.')
</script>
<template>
  <section class="trackhead"><p class="eyebrow">About</p><h1>What this is, and how sure</h1><p class="lede">A library of music for three Minecraft mods, with a player, the scores behind every track, and a mod that plays them. The Minecraft sibling of the Terraria Music library.</p></section>
  <section class="prose"><h2>Measured</h2><p>From the rendered audio, computed by <code>tools/build.py</code> and re-derived by <code>tools/check_site.py</code>.</p>
    <div class="tablewrap"><table><thead><tr><th>Figure</th><th>Value</th><th>How</th></tr></thead>
      <tbody><tr v-for="f in figures" :key="f.label"><th scope="row">{{ f.label }}</th><td>{{ f.value }}</td><td>{{ f.how }}</td></tr></tbody></table></div>
    <h2>Not verified</h2>
    <ul><li><b>How it sounds.</b> Nobody has listened to these as music critics; the loudness and seam numbers show clean loops, not good music.</li>
      <li><b>In the game.</b> The Java compiles against Minecraft 1.21.4; it has not been run in a client. Cue distances, heights and fades are first guesses.</li>
      <li><b>Taste.</b> The tracks come from small rule-based instruments (flute, harp, bowed strings, music box), not recordings. The Egyptian, Greek and Norse flavour is in the modes and instruments, not in historical instruments.</li></ul>
    <h2>Credit</h2><p>Scores and code by SolutionsAsService. Built with <code>gdmusic</code>.</p></section>
</template>
