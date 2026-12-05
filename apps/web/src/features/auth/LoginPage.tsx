import { useMutation, useQueryClient } from "@tanstack/react-query";
import { type FormEvent, useId, useState } from "react";
import { Link, useNavigate } from "react-router";

import { ApiError } from "../../shared/api/client";
import { login } from "./api";

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 429) {
      const seconds = error.retryAfter ?? 60;
      return `Demasiados intentos. Vuelve a intentarlo en ${seconds} segundos.`;
    }
    if (error.status === 401) return "Correo o contraseña incorrectos.";
  }
  return "No pudimos iniciar sesión. Inténtalo de nuevo en unos minutos.";
}

export function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const emailId = useId();
  const passwordId = useId();
  const errorId = useId();
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  const mutation = useMutation({
    mutationFn: () => login(email, password),
    onSuccess: (me) => {
      setPassword("");
      queryClient.setQueryData(["me"], me);
      void navigate("/", { replace: true });
    },
    onError: () => setPassword(""),
  });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    mutation.mutate();
  };

  const hasError = mutation.isError;

  return (
    <main className="auth">
      <h1>SARA</h1>
      <p className="subtitle">Sistema de Asistencia Inteligente</p>
      <form onSubmit={onSubmit} noValidate aria-describedby={hasError ? errorId : undefined}>
        <h2>Iniciar sesión</h2>
        <label htmlFor={emailId}>Correo</label>
        <input
          id={emailId}
          type="email"
          autoComplete="username"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          aria-invalid={hasError || undefined}
        />
        <label htmlFor={passwordId}>Contraseña</label>
        <input
          id={passwordId}
          type="password"
          autoComplete="current-password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          aria-invalid={hasError || undefined}
        />
        {hasError && (
          <p id={errorId} role="alert" className="error">
            {errorMessage(mutation.error)}
          </p>
        )}
        <button type="submit" disabled={mutation.isPending || !email || !password}>
          {mutation.isPending ? "Ingresando…" : "Ingresar"}
        </button>
      </form>
      <p className="auth-links">
        <Link to="/recuperar">¿Olvidaste tu contraseña?</Link>
      </p>
    </main>
  );
}
