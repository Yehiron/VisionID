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

export const requestPasswordReset = (email: string) =>
  apiFetch<{ detail: string }>("/api/v1/auth/password-reset", {
    method: "POST",
    body: JSON.stringify({ email }),
  });

export const confirmPasswordReset = (token: string, newPassword: string) =>
  apiFetch<undefined>("/api/v1/auth/password-reset/confirm", {
    method: "POST",
    body: JSON.stringify({ token, new_password: newPassword }),
  });
