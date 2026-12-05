import adapter from '@sveltejs/adapter-static'

// SvelteKit, static. tools/build.py writes the audio, spectrogram strips, scores and tracks.json into site/; `npm run build` prerenders
// every route (one <route>.html each) and scripts/publish.mjs copies the pages and _app/ into that same committed site/ folder.
export default {
  kit: {
    adapter: adapter({ pages: 'build', assets: 'build', fallback: undefined, strict: true }),
    alias: { $site: 'site' },
    prerender: {
      // links to the audio, strips, scores and the jar point at files tools/build.py wrote into site/, which are not routes
      handleHttpError: ({ path, message }) => {
        if (/^\/(audio|spec|scores|downloads)\//.test(path)) return
        throw new Error(message)
      },
      handleMissingId: 'fail',
    },
  },
}
