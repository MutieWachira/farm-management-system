export function getSafeReturnPath(
  nextPath: string | null,
  fallbackPath: string,
): string {
  if (!nextPath?.startsWith("/")) return fallbackPath;

  try {
    const destination = new URL(nextPath, window.location.origin);
    if (destination.origin !== window.location.origin) return fallbackPath;
    return `${destination.pathname}${destination.search}${destination.hash}`;
  } catch {
    return fallbackPath;
  }
}
