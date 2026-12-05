import Home from './pages/Home.vue'
import Mode from './pages/Mode.vue'
import Track from './pages/Track.vue'
import Mod from './pages/Mod.vue'
import Scores from './pages/Scores.vue'
import About from './pages/About.vue'

export const routes = [
  { path: '/', component: Home, meta: { nav: 'index' } },
  ...['khemet', 'olympia', 'asgard'].map((g) => ({ path: `/${g}`, component: Mode, props: { game: g }, meta: { nav: g, mode: g } })),
  { path: '/t-:id', component: Track, props: true, meta: { nav: 'track' } },
  { path: '/mod', component: Mod, meta: { nav: 'mod' } },
  { path: '/scores', component: Scores, meta: { nav: 'scores' } },
  { path: '/about', component: About, meta: { nav: 'about' } },
]
