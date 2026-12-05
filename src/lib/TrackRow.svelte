<script>
  import { player, isCurrent, isPlaying, fraction, toggle, seek } from '$lib/player.svelte.js'
  import { mmss } from '$lib/games.js'

  let { t, list, tag = 'li' } = $props()
  const frac = (el, e) => { const b = el.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - b.left) / b.width)) }
  function key(e) {
    if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); toggle(t, list); return }
    const step = { ArrowRight: 5, ArrowLeft: -5 }[e.key]
    if (step) {
      e.preventDefault()
      const base = isCurrent(t) ? player.time : 0
      seek(t, Math.max(0, Math.min(1, (base + step) / t.duration_s)), list)
    }
  }
</script>
<svelte:element this={tag} class="row row-{t.game}" class:on={isPlaying(t)} data-id={t.id}>
  <button class="pl" type="button" aria-label="Play {t.title}" aria-pressed={isPlaying(t)} onclick={() => toggle(t, list)}><span class="ico" aria-hidden="true"></span></button>
  <div class="meta">
    <a class="ti" href="/t-{t.id}">{t.title}</a>
    <span class="sub"><b class="chip chip-{t.game}">{t.cue}</b>{mmss(t.duration_s)} · {t.tempo} bpm · {t.tonic} {t.mode.replace('_', ' ')}</span>
  </div>
  <!-- svelte-ignore a11y_click_events_have_key_events -->
  <div class="strip" role="slider" tabindex="0" aria-label="Position in {t.title}" aria-valuemin="0" aria-valuemax={Math.round(t.duration_s)}
       aria-valuenow={isCurrent(t) ? Math.round(player.time) : 0} style="background-image:url(/spec/{t.id}.png)"
       onclick={(e) => seek(t, frac(e.currentTarget, e), list)} onkeydown={key}><i class="head" style="left:{isCurrent(t) ? fraction() * 100 : 0}%"></i></div>
</svelte:element>
