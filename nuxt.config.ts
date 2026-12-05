import tracks from './site/tracks.json' with { type: 'json' }

// Nuxt 3, static: `nuxt generate` prerenders every route. tools/build.py writes the audio, spectrogram strips, scores and
// tracks.json into site/; they are served in dev and copied into the generated output as public assets. `npm run build`
// then copies only the rendered pages and _nuxt/ into the committed site/ (web/scripts/publish.mjs).
export default defineNuxtConfig({
  srcDir: 'web/',
  compatibilityDate: '2025-07-15',
  devtools: { enabled: false },
  telemetry: false,
  ssr: true,
  css: ['~/assets/css/main.css'],
  alias: { '@site': '../site' },
  app: {
    head: {
      htmlAttrs: { lang: 'en' },
      meta: [{ charset: 'utf-8' }, { name: 'viewport', content: 'width=device-width, initial-scale=1' }, { name: 'theme-color', content: '#0b0d10' }],
      link: [{ rel: 'icon', href: '/favicon.svg', type: 'image/svg+xml' }],
    },
  },
  nitro: {
    preset: 'static',
    publicAssets: ['audio', 'spec', 'scores', 'downloads'].map((d) => ({ dir: `../../site/${d}`, baseURL: `/${d}`, maxAge: 3600 })),
    prerender: {
      crawlLinks: false,
      failOnError: true,
      routes: ['/', '/khemet', '/olympia', '/asgard', '/mod', '/scores', '/about', ...tracks.map((t: { id: string }) => `/t-${t.id}`)],
    },
  },
  features: { inlineStyles: false },
  experimental: { payloadExtraction: false },
})
