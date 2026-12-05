<script setup>
import { usePage } from '../usePage.js'
import { GAMES, tracks, meta, TITLE } from '../games.js'

const jar = meta.jar
usePage('mod', `The mod · ${TITLE}`, `Minecraft Mod Music: a Fabric mod with ${tracks.length} tracks for the Khemet, Olympia and Asgard mods, played by cue. Download, install, controls, every cue.`)
</script>
<template>
  <section class="hero hero-mod" aria-labelledby="h1"><p class="eyebrow">Fabric mod · client side · version 1.0.0</p><h1 id="h1">Minecraft Mod Music</h1>
    <p class="lede">All {{ tracks.length }} tracks in one jar, played by cue. It gives the soundtrack to installs of Khemet, Olympia and Asgard, and stands aside for any of them that already carries it.</p>
    <p class="actions"><a v-if="jar" class="btn btn-primary" :href="'/downloads/' + jar.name" download>Download {{ jar.name }} · {{ (jar.size / 1048576).toFixed(1) }} MB</a>
      <a class="btn" href="https://github.com/SolutionsAsService/minecraft-mod-music/tree/main/mod">Source</a></p>
    <p v-if="jar" class="small">SHA-256 <code>{{ jar.sha }}</code></p></section>
  <section class="two"><article><h2>Install</h2><ol class="steps"><li>Fabric Loader 0.16 or newer, Fabric API, Minecraft 1.21.4, Java 21.</li>
      <li>Put <code>{{ jar && jar.name }}</code> in <code>mods/</code> next to the mods you play: Khemet, Olympia, Asgard.</li>
      <li>Play. Volume follows Minecraft's <em>Music</em> slider; vanilla music waits while a track plays.</li></ol>
      <p class="small">Client side only: nothing to install on a server, and nothing changes in the world.</p></article>
    <article><h2>Controls</h2><p>One command per mod, in chat:</p><pre><code>/modmusic            what is playing
/modmusic skip       fade out, pick the next
/modmusic off | on   silence the mod</code></pre>
      <p class="small">Each mod that carries its own music has the same command under its own name: <code>/khemetmusic</code>, <code>/olympiamusic</code>, <code>/asgardmusic</code>.</p></article></section>
  <section class="three">
    <article><h2>How it decides</h2><p>Once a second a client tick looks at the player: a boss within 48 to 64 blocks, an altar within 8, the height, whether the sky is open, the time of day, and the mod's own biome tags. The strongest cue wins: boss, shrine, high ground, underground, then day or night.</p></article>
    <article><h2>How it moves</h2><p>A new track fades in over two seconds and out over three. A boss takes over at once and loops until it is gone. Anything else waits six seconds to be sure you have really moved on, and tracks are spaced by a pause of 25 to 75 seconds, like vanilla.</p></article>
    <article><h2>It is data</h2><p>What plays where is a small JSON file per mod (<code>music_cues.json</code>): biome tags, boss ids, altar block suffixes, track lists. Change it in a resource pack and the music changes.</p></article></section>
  <section class="builtin"><h2>Already inside the three mods</h2><p>Each mod also carries its own six tracks and the same engine, so it plays without this jar. A mod with its own music marks itself in <code>fabric.mod.json</code> and this mod skips it.</p>
    <ul class="bi"><li v-for="g in GAMES" :key="g.id" :class="'bi-' + g.id"><a :href="'https://github.com/SolutionsAsService/' + g.repo"><b>{{ g.name }}</b><span>{{ g.repo }} · 6 tracks</span></a></li></ul></section>
  <section class="prose wide"><h2>Every cue</h2>
    <div class="tablewrap"><table><thead><tr><th>Track</th><th>Mod</th><th>Cue</th><th>Plays when</th></tr></thead>
      <tbody><tr v-for="t in tracks" :key="t.id"><th scope="row">{{ t.title }}</th><td>{{ GAMES[t.game].name }}</td><td>{{ t.cue }}</td><td>{{ t.trigger }}</td></tr></tbody></table></div>
    <h2>What is checked, and what is not</h2>
    <ul><li><b>Checked.</b> The mod and the three wired mods compile against 1.21.4 with the Mojang mappings; the jar holds {{ tracks.length }} Ogg files and every sound event in its <code>sounds.json</code> resolves to one; the three mods pass their own validation and lint.</li>
      <li><b>Not checked.</b> Nobody has run a Minecraft client with this yet. The cue distances and heights are first guesses, the fades are untested by ear, and how the tracks sound under play is unknown.</li></ul></section>
</template>
