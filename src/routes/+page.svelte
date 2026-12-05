<script>
  import Banner from '$lib/Banner.svelte'
  import TrackRow from '$lib/TrackRow.svelte'
  import Seo from '$lib/Seo.svelte'
  import { toggle } from '$lib/player.svelte.js'
  import { GAMES, tracks, meta, byGame, totalOf, mmss, TITLE } from '$lib/games.js'

  const cues = [
    ['Day and night', "Inside each mod's own biomes the track follows the sun."],
    ['Shrines', 'Near an altar, a temple or a rune circle, the shrine piece takes over.'],
    ['Underground', 'Below the surface with no sky overhead: the slow, sparse pieces.'],
    ['Bosses', 'A boss close by starts its own theme at once and loops until it is gone.'],
    ['Heights', 'Olympus plays on high ground, from y 130 up.'],
  ]
</script>
<Seo slug="" title="{TITLE} · music for the Khemet, Olympia and Asgard mods"
  description="{tracks.length} tracks for the Khemet, Olympia and Asgard Minecraft mods, played by cue: day, night, shrine, underground and boss. Listen, read the scores, get the mod." />
<section class="hero" aria-labelledby="h1">
  <p class="eyebrow">Fabric · Minecraft 1.21.4</p>
  <h1 id="h1">Music for Khemet, Olympia and&nbsp;Asgard.</h1>
  <p class="lede"><strong>{tracks.length} tracks, {mmss(totalOf(tracks))}.</strong> Written as data, rendered by code, and played by cue inside the mods: by day and by night, at the altar, underground, in the boss fight.</p>
  <p class="actions">
    <button class="btn btn-primary" type="button" id="play-first" onclick={() => toggle(tracks[0], tracks)}>▶ Play something</button>
    {#if meta.jar}<a class="btn btn-line" href="/downloads/{meta.jar.name}" download>Download the mod · {(meta.jar.size / 1048576).toFixed(1)} MB</a>{/if}
    <a class="btn" href="/mod">How the mod works</a>
  </p>
</section>
<section class="panels" aria-label="The three worlds">
  {#each Object.values(GAMES) as g}
    <a class="panel panel-{g.id}" href="/{g.id}">
      <Banner game={g.id} uid="p" /><span class="shade" aria-hidden="true"></span>
      <span class="pn"><small>{g.line}</small><strong>{g.name}</strong><em>{byGame(g.id).length} tracks · {mmss(totalOf(byGame(g.id)))}</em></span>
    </a>
  {/each}
</section>
{#each Object.values(GAMES) as g}
  <section class="mode mode-{g.id}" aria-labelledby="h-{g.id}">
    <div class="mode-head"><h2 id="h-{g.id}">{g.name}</h2><p>{g.blurb}</p><a class="more" href="/{g.id}">All {g.name} tracks →</a></div>
    <ul class="list">{#each byGame(g.id) as t (t.id)}<TrackRow {t} list={tracks} />{/each}</ul>
  </section>
{/each}
<section class="cues" aria-labelledby="h-cues"><h2 id="h-cues">What plays when</h2>
  <ul>{#each cues as [c, d]}<li><b>{c}</b><span>{d}</span></li>{/each}</ul>
  <p><a class="more" href="/mod">Cues, commands and install →</a></p></section>
