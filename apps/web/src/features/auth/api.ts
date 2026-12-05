import { apiFetch } from "../../shared/api/client";

export interface Me {
  id: string;
  email: string;
  display_name: string;
  organization_id: string;
  roles: string[];
}

export const getMe = () => apiFetch<Me>("/api/v1/me");

export const login = (email: string, password: string) =>
  apiFetch<Me>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });

export const logout = () => apiFetch<undefined>("/api/v1/auth/logout", { method: "POST" });
