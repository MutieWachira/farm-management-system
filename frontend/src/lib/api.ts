import { clearTokens } from "@/src/lib/auth_storage";

export const API_BASE_URL = "/backend-api";

interface ApiError {
  detail?: unknown;
}

export function redirectToLogin(): void {
  if (typeof window === "undefined") {
    return;
  }

  clearTokens();
  if (window.location.pathname !== "/login") {
    const returnPath =
      `${window.location.pathname}${window.location.search}${window.location.hash}`;
    window.location.replace(
      `/login?next=${encodeURIComponent(returnPath)}`,
    );
  }
}

export function redirectToLoginOnUnauthorized(
  response: Response,
): void {
  if (response.status === 401) {
    redirectToLogin();
  }
}

function getErrorMessage(detail: unknown): string | null {
  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    const messages = detail.flatMap((issue: unknown) => {
      if (!issue || typeof issue !== "object") {
        return [];
      }

      const validationIssue = issue as {
        loc?: unknown;
        msg?: unknown;
      };

      if (typeof validationIssue.msg !== "string") {
        return [];
      }

      const location = Array.isArray(validationIssue.loc)
        ? validationIssue.loc
            .filter(
              (part): part is string =>
                typeof part === "string" && part !== "body",
            )
            .join(".")
        : "";

      return [
        location
          ? `${location}: ${validationIssue.msg}`
          : validationIssue.msg,
      ];
    });

    if (messages.length > 0) {
      return messages.join("; ");
    }
  }

  return null;
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  let response: Response;

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    });
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(
        "Unable to reach the API. Check that the backend is running and API_PROXY_TARGET points to a backend reachable from the Next.js server.",
        { cause: error },
      );
    }

    throw error;
  }

  if (response.status === 401) {
    redirectToLoginOnUnauthorized(response);
    throw new Error("Your session has expired. Please log in again.");
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const contentType = response.headers.get("content-type") ?? "";
  let payload: unknown;

  if (contentType.includes("application/json")) {
    try {
      payload = await response.json();
    } catch {
      throw new Error("The server returned an invalid JSON response.");
    }
  } else {
    payload = await response.text();
  }

  if (!response.ok) {
    const detail =
      payload && typeof payload === "object"
        ? (payload as ApiError).detail
        : payload;

    const message = getErrorMessage(detail);

    throw new Error(
      message ??
        `Request failed with status ${response.status} ${response.statusText}.`,
    );
  }

  return payload as T;
}
