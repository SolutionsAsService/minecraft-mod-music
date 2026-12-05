// Copy what Nuxt rendered (index.html, 404.html, one <route>/index.html per page, and _nuxt/) from .output/public into site/,
// the folder the deploy serves. The audio, strips, scores, downloads, og.png, tracks.json, sitemap and robots are written there
// by tools/build.py and stay untouched (site/scores/ holds both the score files and the Scores page).
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync, statSync } from 'node:fs'
import { join } from 'node:path'

const out = '.output/public'
const site = 'site'
const DATA = new Set(['audio', 'spec', 'downloads', '_nuxt'])
if (!existsSync(out)) throw new Error('run `nuxt generate` first')

const routes = (root) => readdirSync(root).filter((d) => !DATA.has(d) && statSync(join(root, d)).isDirectory() && existsSync(join(root, d, 'index.html')))
// remove the previous render
for (const f of readdirSync(site)) if (f.endsWith('.html')) rmSync(join(site, f), { force: true })
for (const d of routes(site)) rmSync(join(site, d, 'index.html'), { force: true })
rmSync(join(site, '_nuxt'), { recursive: true, force: true })
// publish the new one
for (const f of ['index.html', '404.html']) cpSync(join(out, f), join(site, f))
cpSync(join(out, '_nuxt'), join(site, '_nuxt'), { recursive: true })
const rs = routes(out)
for (const d of rs) { mkdirSync(join(site, d), { recursive: true }); cpSync(join(out, d, 'index.html'), join(site, d, 'index.html')) }
console.log(`published to site/: index, 404 and ${rs.length} routes`)
