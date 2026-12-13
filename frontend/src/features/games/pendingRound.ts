export function clearPendingRound(storageKey: string, completedKey: string) {
  const saved = sessionStorage.getItem(storageKey)
  if (saved && JSON.parse(saved)?.key === completedKey) {
    sessionStorage.removeItem(storageKey)
  }
}
