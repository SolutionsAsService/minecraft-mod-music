<script setup>
import { usePage } from '../usePage.js'
import { byId, TITLE } from '../games.js'
import labyrinth from '../../../site/scores/olympia_labyrinth.json'

const example = JSON.stringify(labyrinth, null, 1)
usePage('scores', `Scores · ${TITLE}`, 'How a Minecraft Mod Music score is written: key, mode, layers, phrases, sections.')
</script>
<template>
  <section class="trackhead"><p class="eyebrow">The format</p><h1>Scores</h1><p class="lede">A score is one JSON file. The same score always renders the same audio, so the file is the music.</p></section>
  <section class="prose">
    <h2>What is in one</h2>
    <ul><li><code>tempo</code>, <code>meter</code> (beats per bar: 3, 4, 5 or 6 here), <code>key</code>, <code>mode</code> (major, dorian, phrygian, lydian, mixolydian, aeolian, harmonic_minor …), and a <code>seed</code> for the small human wobbles.</li>
      <li><code>layers</code>: a role (<code>lead</code>, <code>double</code>, <code>pad</code>, <code>bass</code>, <code>arp</code>, <code>comp</code>, <code>perc</code>, <code>sparkle</code>) and an instrument (<code>bowed</code>, <code>wflute</code>, <code>harp</code>, <code>kalimba</code>, <code>glass</code> …).</li>
      <li><code>phrases</code>: a melody in scale degrees, <code>5,:1 1:1.5</code> meaning degree 5 an octave down for one beat, then degree 1 for a beat and a half. Every bar adds up to the meter.</li>
      <li><code>progs</code> and <code>sections</code>: chords per bar and which layers play how loudly in each part. A section can change <code>mode</code>: The Sun Pharaoh turns from D harmonic minor to D major. The last section is a quiet chord pair that leads back into the first, so the loop closes.</li></ul>
    <h2>Render</h2><pre><code>pip install numpy pillow soundfile
PYTHONPATH=tools python3 tools/build.py</code></pre>
    <h2>A whole score: {{ byId('olympia_labyrinth').title }}</h2><p>In 5/4, so every phrase has five beats a bar.</p>
    <pre><code>{{ example }}</code></pre><p class="small">The renderer is <code>gdmusic</code>, vendored in <code>tools/gdmusic</code> from the gdada repository.</p></section>
</template>
