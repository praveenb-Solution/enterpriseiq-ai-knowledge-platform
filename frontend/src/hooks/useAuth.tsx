import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api, onSessionEnded, postJson, refreshSession, setAccessToken } from "../services/api";
import { queryClient } from "../services/queryClient";
import type { Registration, User } from "../types/auth";

type Auth = {
  user: User | null | undefined; // undefined means we are still checking
  signIn: (email: string, password: string) => Promise<void>;
  register: (details: Registration) => Promise<void>;
  signOut: () => Promise<void>;
  reloadUser: () => Promise<User>; // after joining or leaving an organization
};

const AuthContext = createContext<Auth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null | undefined>(undefined);

  useEffect(() => {
    onSessionEnded(() => setUser(null));
    // After a page reload, the cookie can sign the person in again.
    refreshSession()
      .then((ok) => (ok ? api<User>("/auth/me") : null))
      .then(setUser, () => setUser(null));
  }, []);

  async function signIn(email: string, password: string) {
    const form = new URLSearchParams({ username: email, password });
    const reply = await api<{ access_token: string }>("/auth/login", { method: "POST", body: form });
    setAccessToken(reply.access_token);
    setUser(await api<User>("/auth/me"));
  }

  async function register(details: Registration) {
    await postJson("/auth/register", details);
    await signIn(details.email, details.password);
  }

  async function signOut() {
    await api("/auth/logout", { method: "POST" });
    setAccessToken(null);
    queryClient.clear(); // the next person must not see this person's data
    setUser(null);
  }

  async function reloadUser() {
    const fresh = await api<User>("/auth/me");
    setUser(fresh);
    return fresh;
  }

  return <AuthContext value={{ user, signIn, register, signOut, reloadUser }}>{children}</AuthContext>;
}

export function useAuth(): Auth {
  const auth = useContext(AuthContext);
  if (!auth) throw new Error("useAuth must be used inside AuthProvider");
  return auth;
}
