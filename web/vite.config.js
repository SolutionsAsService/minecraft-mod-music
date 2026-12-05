import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath } from 'node:url'
import tracks from '../site/tracks.json' with { type: 'json' }

// The Python build (tools/build.py) writes audio, strips, scores, tracks.json and meta.json into site/ and this app
// renders the pages into the same folder: one static HTML file per route, so the deploy still serves the committed site/.
export default defineConfig({
  root: fileURLToPath(new URL('.', import.meta.url)),
  publicDir: false,
  plugins: [vue()],
  build: { outDir: '../site', emptyOutDir: false, assetsDir: 'assets', cssCodeSplit: false },
  ssgOptions: {
    dirStyle: 'flat',
    formatting: 'none',
    includedRoutes: () => ['/', '/khemet', '/olympia', '/asgard', '/mod', '/scores', '/about', ...tracks.map((t) => `/t-${t.id}`)],
  },
})
