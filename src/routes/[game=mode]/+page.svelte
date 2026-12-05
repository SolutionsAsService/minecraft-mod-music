<script>
  import { page } from '$app/state'
  import Banner from '$lib/Banner.svelte'
  import TrackRow from '$lib/TrackRow.svelte'
  import Seo from '$lib/Seo.svelte'
  import { GAMES, byGame, totalOf, mmss, TITLE } from '$lib/games.js'

  const game = $derived(page.params.game)
  const g = $derived(GAMES[game])
  const ts = $derived(byGame(game))
</script>
<Seo slug={game} title="{g.name} · {TITLE}" description="The {ts.length} {g.name} tracks for Minecraft: day, night, shrine, underground and boss, with scores and loops." />
<section class="modehero modehero-{game}"><Banner {game} uid="h" /><span class="shade" aria-hidden="true"></span>
  <div class="mh-text"><p class="eyebrow">{g.line}</p><h1>{g.name}</h1><p class="lede">{g.blurb}</p>
    <p class="small">{ts.length} tracks, {mmss(totalOf(ts))}. Mod: <a href="https://github.com/SolutionsAsService/{g.repo}"><code>{g.repo}</code></a>, namespace <code>{g.modid}</code>.</p></div></section>
<section class="cards">
  {#each ts as t (t.id)}
    <article class="card"><TrackRow tag="div" {t} list={ts} />
      <p>{t.blurb}</p><p class="when"><b>{t.cue}</b> {t.trigger} <a href="/t-{t.id}">Score and notes →</a></p></article>
  {/each}
</section>
