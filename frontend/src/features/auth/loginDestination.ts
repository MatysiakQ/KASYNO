export function loginDestination(from: unknown): string {
  if (typeof from !== 'string') return '/account'
  const [path, query] = from.split('?')
  if (!['/account', '/roulette', '/slots', '/wallet', '/history'].includes(path)) return '/account'
  const round = new URLSearchParams(query).get('round')
  return round && (path === '/wallet' || path === '/history')
    ? path + '?' + new URLSearchParams({ round })
    : path
}
