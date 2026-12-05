import { DOMAIN } from '~/utils/games'

// Title, description, canonical and the social tags for one page; slug '' is the home page.
export function usePage(slug, title, description) {
  const url = slug ? `${DOMAIN}/${slug}` : `${DOMAIN}/`
  useSeoMeta({ title, description, ogType: 'website', ogTitle: title, ogDescription: description, ogUrl: url, ogImage: `${DOMAIN}/og.png`, twitterCard: 'summary_large_image' })
  useHead({ link: [{ rel: 'canonical', href: url }] })
}
