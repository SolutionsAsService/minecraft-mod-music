import { ViteSSG } from 'vite-ssg'
import App from './App.vue'
import { routes } from './routes.js'
import './style.css'

export const createApp = ViteSSG(App, { routes, scrollBehavior: (to, from, saved) => saved || (to.hash ? { el: to.hash } : { top: 0 }) })
