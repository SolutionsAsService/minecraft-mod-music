<script>
  import khemet from './banners/khemet.svg?raw'
  import olympia from './banners/olympia.svg?raw'
  import asgard from './banners/asgard.svg?raw'

  // The three banners are flat shapes and gradients (see tools/build.py art()). Each use gets its own gradient ids,
  // because the same banner can sit on the home card and on the mode page.
  let { game, uid = 'a' } = $props()
  const src = { khemet, olympia, asgard }
  const svg = $derived(src[game]
    .replace(/^<svg[^>]*>/, `<svg class="art art-${game}" viewBox="0 0 1200 420" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">`)
    .split(`${game}a`).join(`${game}${uid}`))
</script>
<span class="banner">{@html svg}</span>
