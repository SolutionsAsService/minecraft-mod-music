import { sveltekit } from '@sveltejs/kit/vite'
import { defineConfig } from 'vite'
import { createReadStream, existsSync, statSync } from 'node:fs'
import { join } from 'node:path'

// In dev, serve the audio, strips, scores and downloads that tools/build.py writes into site/.
const siteAssets = {
  name: 'site-assets',
  configureServer(server) {
    server.middlewares.use((req, res, next) => {
      const m = /^\/(audio|spec|scores|downloads)\/([^?]+)/.exec(req.url || '')
      const f = m && join('site', m[1], decodeURIComponent(m[2]))
      if (f && existsSync(f) && statSync(f).isFile()) createReadStream(f).pipe(res)
      else next()
    })
  },
}

export default defineConfig({ plugins: [sveltekit(), siteAssets], server: { fs: { allow: ['site'] } } })
