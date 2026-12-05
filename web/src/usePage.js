import { useHead } from '@unhead/vue'
import { DOMAIN } from './games.js'

// Title, description, canonical and the social tags for one page; slug '' is the home page.
export function usePage(slug, title, description) {
  const url = slug ? `${DOMAIN}/${slug}` : `${DOMAIN}/`
  useHead({
    title,
    meta: [
      { name: 'description', content: description },
      { property: 'og:type', content: 'website' },
      { property: 'og:title', content: title },
      { property: 'og:description', content: description },
      { property: 'og:url', content: url },
      { property: 'og:image', content: `${DOMAIN}/og.png` },
    ],
    link: [{ rel: 'canonical', href: url }],
  })
}
