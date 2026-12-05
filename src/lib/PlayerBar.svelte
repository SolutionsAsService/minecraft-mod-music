<script>
  import { player, fraction, toggleCurrent, seekCurrent, setLoop, setVolume } from '$lib/player.svelte.js'
  import { GAMES, mmss } from '$lib/games.js'

  const t = $derived(player.track)
  const frac = (el, e) => { const b = el.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - b.left) / b.width)) }
  function key(e) {
    const step = { ArrowRight: 5, ArrowLeft: -5 }[e.key]
    if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); toggleCurrent() }
    else if (step) { e.preventDefault(); seekCurrent(Math.max(0, Math.min(1, (player.time + step) / (player.duration || 1)))) }
  }
</script>
{#if t}
  <div id="bar" class="bar" role="region" aria-label="Player">
    <button class="bar-play" type="button" aria-label="Play or pause" aria-pressed={player.playing} onclick={toggleCurrent}><span class="ico" aria-hidden="true"></span></button>
    <div class="bar-who"><b>{t.title}</b><span>{GAMES[t.game].name} · {t.cue}</span></div>
    <span class="time">{mmss(player.time)}</span>
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div class="bar-seek" role="slider" tabindex="0" aria-label="Position" aria-valuemin="0" aria-valuemax={Math.round(player.duration)} aria-valuenow={Math.round(player.time)}
         style="background-image:url(/spec/{t.id}.png)" onclick={(e) => seekCurrent(frac(e.currentTarget, e))} onkeydown={key}><i class="head" style="left:{fraction() * 100}%"></i></div>
    <span class="time">{mmss(player.duration)}</span>
    <button class="bar-btn" type="button" aria-pressed={player.loop} title="Loop this track, or play on down the list" onclick={() => setLoop(!player.loop)}>{player.loop ? 'Loop' : 'Play on'}</button>
    <label class="bar-vol"><span class="sr">Volume</span><input type="range" min="0" max="1" step="0.05" value={player.volume} oninput={(e) => setVolume(+e.currentTarget.value)}></label>
  </div>
{/if}
