// Every request to the API goes through this file.

// The access token is kept only in memory, so it disappears when the page closes.
// The refresh token is in a cookie that this code cannot read.
let accessToken: string | null = null;
let refreshing: Promise<boolean> | null = null;
let sessionEnded = () => {};

export function setAccessToken(token: string | null) {
  accessToken = token;
}

export function onSessionEnded(action: () => void) {
  sessionEnded = action;
}

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function send(path: string, options: RequestInit): Promise<Response> {
  const headers = new Headers(options.headers);
  if (accessToken) headers.set("Authorization", `Bearer ${accessToken}`);
  try {
    return await fetch(`/api/v1${path}`, { ...options, headers });
  } catch {
    throw new ApiError("The server can't be reached. Please try again.", 0);
  }
}

// If several requests need a new token at once, they all share one refresh.
export function refreshSession(): Promise<boolean> {
  refreshing ??= (async () => {
    const reply = await send("/auth/refresh", { method: "POST" });
    accessToken = reply.ok ? (await reply.json()).access_token : null;
    return reply.ok;
  })().finally(() => {
    refreshing = null;
  });
  return refreshing;
}

async function readError(reply: Response): Promise<ApiError> {
  const detail = (await reply.json().catch(() => null))?.detail;
  if (typeof detail === "string") return new ApiError(detail, reply.status);
  if (Array.isArray(detail)) {
    const field = String(detail[0].loc.at(-1)).replaceAll("_", " ");
    return new ApiError(`Please check the ${field} and try again.`, reply.status);
  }
  return new ApiError("Something went wrong. Please try again.", reply.status);
}

async function request(path: string, options: RequestInit = {}): Promise<Response> {
  let reply = await send(path, options);
  if (reply.status === 401 && accessToken) {
    if (await refreshSession()) reply = await send(path, options);
    else sessionEnded();
  }
  if (!reply.ok) throw await readError(reply);
  return reply;
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const reply = await request(path, options);
  return reply.status === 204 ? (undefined as T) : reply.json();
}

// A normal link cannot send the access token, so the file is fetched first and then saved.
export async function download(path: string, filename: string): Promise<void> {
  const file = await (await request(path)).blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(file);
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 60_000);
}

export function postJson<T>(path: string, body: unknown): Promise<T> {
  return api<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export async function isApiRunning(): Promise<boolean> {
  try {
    const reply = await fetch("/api/v1/health");
    if (!reply.ok) return false;
    const body = await reply.json();
    return body.status === "ok";
  } catch {
    return false;
  }
}
