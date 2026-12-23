const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000").replace(/\/$/, "");
const ACCESS_KEY = "autoparts-pro:access-token";
const REFRESH_KEY = "autoparts-pro:refresh-token";
const AUTH_EXPIRED_EVENT = "spare:auth-expired";

export interface ApiError { detail?: string; [key: string]: unknown; }

export class ApiRequestError extends Error {
  status: number;
  payload: unknown;
  constructor(message: string, status: number, payload: unknown) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
    this.payload = payload;
  }
}

export const tokenStore = {
  getAccess: () => sessionStorage.getItem(ACCESS_KEY),
  getRefresh: () => sessionStorage.getItem(REFRESH_KEY),
  set: (access: string, refresh?: string) => {
    sessionStorage.setItem(ACCESS_KEY, access);
    if (refresh) sessionStorage.setItem(REFRESH_KEY, refresh);
  },
  clear: () => {
    sessionStorage.removeItem(ACCESS_KEY);
    sessionStorage.removeItem(REFRESH_KEY);
  }
};

function notifyAuthExpired() {
  if (typeof window !== "undefined") window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT));
}

// Simple JWT rotates refresh tokens. Concurrent 401s must share one refresh
// request or they can race and blacklist each other's rotated refresh token.
let refreshInFlight: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  if (refreshInFlight) return refreshInFlight;
  const refresh = tokenStore.getRefresh();
  if (!refresh) return null;

  refreshInFlight = (async () => {
    let response: Response;
    try {
      response = await fetch(`${API_BASE_URL}/api/v1/auth/token/refresh/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh })
      });
    } catch {
      // A network interruption is not an expired session; retain the tokens.
      throw new ApiRequestError("Connection interrupted while renewing your session. Check your connection and retry.", 0, null);
    }
    if (!response.ok) {
      tokenStore.clear();
      notifyAuthExpired();
      return null;
    }
    const data = (await response.json()) as { access: string; refresh?: string };
    if (!data.access) {
      tokenStore.clear();
      notifyAuthExpired();
      return null;
    }
    tokenStore.set(data.access, data.refresh);
    return data.access;
  })();

  try {
    return await refreshInFlight;
  } finally {
    refreshInFlight = null;
  }
}

export interface RequestOptions extends Omit<RequestInit, "body"> {
  body?: unknown;
  authenticated?: boolean;
  retryAuth?: boolean;
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { body, authenticated = true, retryAuth = true, headers, ...init } = options;
  const requestHeaders = new Headers(headers);
  if (body !== undefined && !(body instanceof FormData)) requestHeaders.set("Content-Type", "application/json");
  if (authenticated) {
    const access = tokenStore.getAccess();
    if (access) requestHeaders.set("Authorization", `Bearer ${access}`);
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path.startsWith("/") ? path : `/${path}`}`, {
      ...init,
      headers: requestHeaders,
      body: body === undefined ? undefined : body instanceof FormData ? body : JSON.stringify(body)
    });
  } catch {
    throw new ApiRequestError("Unable to reach the API. Check the backend URL and your connection.", 0, null);
  }

  if (response.status === 401 && authenticated && retryAuth) {
    const refreshed = await refreshAccessToken();
    if (refreshed) return apiRequest<T>(path, { ...options, retryAuth: false });
    tokenStore.clear();
    notifyAuthExpired();
  }

  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    const message =
      payload && typeof payload === "object" && "detail" in payload && typeof payload.detail === "string"
        ? payload.detail
        : `API request failed (${response.status}).`;
    throw new ApiRequestError(message, response.status, payload);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
