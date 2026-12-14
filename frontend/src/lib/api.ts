import type { ChannelTemplate, NotificationLog, TriggerRow, User } from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000";

type Tokens = { access: string; refresh: string };

function getTokens(): Tokens | null {
  if (typeof window === "undefined") return null;
  const raw = localStorage.getItem("sc_tokens");
  if (!raw) return null;
  try {
    return JSON.parse(raw) as Tokens;
  } catch {
    return null;
  }
}

export function setTokens(tokens: Tokens | null) {
  if (typeof window === "undefined") return;
  if (!tokens) {
    localStorage.removeItem("sc_tokens");
    return;
  }
  localStorage.setItem("sc_tokens", JSON.stringify(tokens));
}

export function getAccessToken() {
  return getTokens()?.access || null;
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  auth = true
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };

  if (auth) {
    const token = getAccessToken();
    if (token) headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  let data: unknown = null;
  const text = await res.text();
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!res.ok) {
    const detail =
      typeof data === "object" && data && "detail" in data
        ? String((data as { detail: unknown }).detail)
        : `Request failed (${res.status})`;
    throw new Error(detail);
  }

  return data as T;
}

export const api = {
  health: () => request<{ status: string }>("/api/health/", {}, false),

  register: (body: {
    username: string;
    email: string;
    password: string;
    first_name?: string;
    phone?: string;
  }) =>
    request<{ user: User; tokens: Tokens }>(
      "/api/auth/register/",
      { method: "POST", body: JSON.stringify(body) },
      false
    ),

  login: (username: string, password: string) =>
    request<{
      user: User;
      tokens: Tokens;
      notifications: { channel: string; status: string }[];
    }>(
      "/api/auth/login/",
      { method: "POST", body: JSON.stringify({ username, password }) },
      false
    ),

  logout: (refresh?: string) =>
    request<{
      detail: string;
      notifications: { channel: string; status: string }[];
    }>("/api/auth/logout/", {
      method: "POST",
      body: JSON.stringify({ refresh }),
    }),

  me: () => request<User>("/api/auth/me/"),

  updateMe: (body: Partial<{ first_name: string; email: string; phone: string }>) =>
    request<User>("/api/auth/me/", {
      method: "PATCH",
      body: JSON.stringify(body),
    }),

  pushSubscribe: (onesignal_player_id: string) =>
    request<{ detail: string }>("/api/auth/push-subscribe/", {
      method: "POST",
      body: JSON.stringify({ onesignal_player_id }),
    }),

  passwordReset: (email: string) =>
    request<{ detail: string }>("/api/auth/password-reset/", {
      method: "POST",
      body: JSON.stringify({ email }),
    }, false),

  triggers: () => request<TriggerRow[]>("/api/notifications/triggers/"),

  createTrigger: (body: {
    slug: string;
    name: string;
    description?: string;
  }) =>
    request<TriggerRow>("/api/notifications/triggers/", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  updateTemplate: (id: number, body: Partial<ChannelTemplate>) =>
    request<ChannelTemplate>(`/api/notifications/templates/${id}/`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),

  toggleTemplate: (id: number) =>
    request<ChannelTemplate>(`/api/notifications/templates/${id}/toggle/`, {
      method: "POST",
      body: "{}",
    }),

  syncTemplate: (id: number) =>
    request<ChannelTemplate>(`/api/notifications/templates/${id}/sync/`, {
      method: "POST",
      body: "{}",
    }),

  testTemplate: (id: number, recipient?: string) =>
    request<NotificationLog>(`/api/notifications/templates/${id}/test/`, {
      method: "POST",
      body: JSON.stringify({ recipient: recipient || "" }),
    }),

  fireTrigger: (slug: string) =>
    request<{ trigger: string; results: NotificationLog[] }>(
      `/api/notifications/fire/${slug}/`,
      { method: "POST", body: "{}" }
    ),

  logs: () => request<NotificationLog[]>("/api/notifications/logs/"),
};

export { API_BASE };
