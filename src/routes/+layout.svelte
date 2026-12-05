<script>
  import '../app.css'
  import { page } from '$app/state'
  import Mark from '$lib/Mark.svelte'
  import PlayerBar from '$lib/PlayerBar.svelte'
  import { player, toggleCurrent } from '$lib/player.svelte.js'
  import { GAMES, byId } from '$lib/games.js'

  let { children } = $props()
  const items = [['/', 'Listen', 'index'], ['/khemet', 'Khemet', 'khemet'], ['/olympia', 'Olympia', 'olympia'], ['/asgard', 'Asgard', 'asgard'], ['/mod', 'The mod', 'mod'], ['/scores', 'Scores', 'scores'], ['/about', 'About', 'about']]
  const section = $derived.by(() => {
    const p = page.url.pathname.replace(/^\//, '')
    return p === '' ? 'index' : p.startsWith('t-') ? 'track' : p
  })
  const mode = $derived.by(() => {
    if (GAMES[section]) return section
    const t = section === 'track' && byId(page.params.id)
    return t ? t.game : 'all'
  })
  function onKey(e) {
    if (e.key === ' ' && !e.target.closest('button, a, input, [role=slider], textarea')) { e.preventDefault(); toggleCurrent() }
  }
</script>
<svelte:window onkeydown={onKey} />
<div class="shell m-{mode}" class:has-bar={player.track}>
  <a class="skip" href="#main">Skip to content</a>
  <header class="top">
    <a class="brand" href="/"><Mark />Minecraft <b>Mod Music</b></a>
    <nav aria-label="Main">{#each items as [to, label, key]}<a href={to} aria-current={section === key ? 'page' : undefined}>{label}</a>{/each}</nav>
  </header>
  <main id="main">{@render children()}</main>
  <footer class="foot">
    <div><p>Scores by SolutionsAsService, rendered by <code>gdmusic</code>: the same score is always the same audio. Not affiliated with Mojang or Microsoft; Minecraft is a trademark of its owner.</p>
      <p class="small">Every figure here is computed from the scores and the rendered audio. How a track sounds, and how it plays in the game, is unverified until a person has heard it there.</p></div>
    <p class="foot-links"><a href="https://github.com/SolutionsAsService/minecraft-mod-music">Source on GitHub</a> · <a href="/mod">The mod</a> · <a href="/about">About</a></p>
  </footer>
  <PlayerBar />
</div>
