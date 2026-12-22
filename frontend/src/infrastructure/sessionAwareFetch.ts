export function createSessionAwareFetch(
  getToken: () => string | null,
  onUnauthorized: () => void,
  fetchImpl: typeof fetch = globalThis.fetch.bind(globalThis),
): typeof fetch {
  return async (input, init) => {
    const requestToken = new Headers(init?.headers).get('X-Session-Token')
    const response = await fetchImpl(input, init)
    // Compare tokens so a late 401 from an old session does not sign out a new one.
    if (response.status === 401 && requestToken === getToken()) {
      onUnauthorized()
    }
    return response
  }
}
