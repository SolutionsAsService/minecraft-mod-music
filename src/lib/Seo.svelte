<script>
  import { DOMAIN } from '$lib/games.js'
  // Title, description, canonical and the social tags for one page; slug '' is the home page.
  let { slug, title, description } = $props()
  const url = $derived(slug ? `${DOMAIN}/${slug}` : `${DOMAIN}/`)
</script>
<svelte:head>
  <title>{title}</title>
  <meta name="description" content={description} />
  <meta property="og:type" content="website" />
  <meta property="og:title" content={title} />
  <meta property="og:description" content={description} />
  <meta property="og:url" content={url} />
  <meta property="og:image" content="{DOMAIN}/og.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="canonical" href={url} />
</svelte:head>
