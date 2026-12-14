"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";

import { api, getAccessToken, setTokens } from "./api";
import type { User } from "./types";

type AuthState = {
  user: User | null;
  loading: boolean;
  lastNotify: { channel: string; status: string }[] | null;
  login: (username: string, password: string) => Promise<void>;
  register: (payload: {
    username: string;
    email: string;
    password: string;
    first_name?: string;
    phone?: string;
  }) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  clearNotify: () => void;
};

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [lastNotify, setLastNotify] = useState<
    { channel: string; status: string }[] | null
  >(null);

  const refreshUser = useCallback(async () => {
    if (!getAccessToken()) {
      setUser(null);
      return;
    }
    const me = await api.me();
    setUser(me);
  }, []);

  useEffect(() => {
    refreshUser()
      .catch(() => {
        setTokens(null);
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, [refreshUser]);

  const login = useCallback(async (username: string, password: string) => {
    const res = await api.login(username, password);
    setTokens(res.tokens);
    setUser(res.user);
    setLastNotify(res.notifications || []);
  }, []);

  const register = useCallback(
    async (payload: {
      username: string;
      email: string;
      password: string;
      first_name?: string;
      phone?: string;
    }) => {
      const res = await api.register(payload);
      setTokens(res.tokens);
      setUser(res.user);
    },
    []
  );

  const logout = useCallback(async () => {
    try {
      const res = await api.logout();
      setLastNotify(res.notifications || []);
    } catch {
      // still clear local session
    }
    setTokens(null);
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({
      user,
      loading,
      lastNotify,
      login,
      register,
      logout,
      refreshUser,
      clearNotify: () => setLastNotify(null),
    }),
    [user, loading, lastNotify, login, register, logout, refreshUser]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
