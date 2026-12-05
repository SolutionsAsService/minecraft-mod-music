import { error } from '@sveltejs/kit'
import tracks from '$site/tracks.json'

export const entries = () => tracks.map((t) => ({ id: t.id }))
export const load = ({ params }) => {
  const t = tracks.find((x) => x.id === params.id)
  if (!t) error(404, 'No such track')
  return { t }
}
