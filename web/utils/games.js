import tracks from '../../site/tracks.json'
import figures from '../../site/figures.json'
import meta from '../../site/meta.json'

export const DOMAIN = 'https://minecraft-mod-music.shadw.app'
export const TITLE = 'Minecraft Mod Music'
export { tracks, figures, meta }

export const GAMES = {
  khemet: { id: 'khemet', name: 'Khemet', repo: 'minecraft-khemet', modid: 'khemet', line: 'Egypt in Minecraft',
    blurb: 'Sand, lapis and gold: the desert by day and by stars, the shrines, the Duat under the sand, two pharaohs.' },
  olympia: { id: 'olympia', name: 'Olympia', repo: 'minecraft-olympia', modid: 'olympia', line: 'Greece in Minecraft',
    blurb: 'Marble, terracotta and Aegean blue: the agora, the olive groves, the temples, the Labyrinth, Olympus.' },
  asgard: { id: 'asgard', name: 'Asgard', repo: 'minecraft-asgard', modid: 'asgard', line: 'The Norse world in Minecraft',
    blurb: 'Iron, ice and rune red: the fjord, the ravens, Yggdrasil, the barrows, Fenrir and the frost giant.' },
}

export const byGame = (g) => tracks.filter((t) => t.game === g)
export const byId = (id) => tracks.find((t) => t.id === id)
export const totalOf = (ts) => ts.reduce((a, t) => a + t.duration_s, 0)

export function mmss(s) {
  s = Math.round(s)
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}
