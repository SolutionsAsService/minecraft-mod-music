// Copy what SvelteKit prerendered (one <route>.html per page and _app/) from build/ into site/, the folder the deploy serves.
// The audio, strips, scores, downloads, og.png, tracks.json, sitemap and robots are written there by tools/build.py and stay untouched.
import { cpSync, existsSync, readdirSync, rmSync } from 'node:fs'
import { join } from 'node:path'

const out = 'build'
const site = 'site'
if (!existsSync(out)) throw new Error('run `vite build` first')
for (const f of readdirSync(site)) if (f.endsWith('.html')) rmSync(join(site, f), { force: true })
for (const d of ['_nuxt', '_app', 'assets']) rmSync(join(site, d), { recursive: true, force: true })
let n = 0
for (const f of readdirSync(out)) {
  if (f.endsWith('.html')) { cpSync(join(out, f), join(site, f)); n++ }
  else if (f === '_app') cpSync(join(out, f), join(site, f), { recursive: true })
}
console.log(`published to site/: ${n} pages`)
