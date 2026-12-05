import { useMutation } from "@tanstack/react-query";
import { type FormEvent, useId, useState } from "react";
import { Link } from "react-router";

import { ApiError } from "../../shared/api/client";
import { requestPasswordReset } from "./api";

function errorMessage(error: unknown): string {
  if (error instanceof ApiError && error.status === 429) {
    const seconds = error.retryAfter ?? 60;
    return `Ya pediste varios enlaces. Vuelve a intentarlo en ${seconds} segundos.`;
  }
  return "No pudimos procesar la solicitud. Inténtalo de nuevo en unos minutos.";
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const emailId = useId();
  const statusId = useId();
  const mutation = useMutation({ mutationFn: () => requestPasswordReset(email) });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    mutation.mutate();
  };

  return (
    <main className="auth">
      <h1>SARA</h1>
      <p className="subtitle">Sistema de Asistencia Inteligente</p>
      {mutation.isSuccess ? (
        <section aria-labelledby={statusId}>
          <h2 id={statusId}>Revisa tu correo</h2>
          {/* Mismo mensaje exista o no la cuenta: no revela qué correos están registrados. */}
          <p role="status" className="success">
            {mutation.data.detail}
          </p>
        </section>
      ) : (
        <form onSubmit={onSubmit} noValidate>
          <h2>Recuperar contraseña</h2>
          <p className="hint">Te enviaremos un enlace que sirve una sola vez.</p>
          <label htmlFor={emailId}>Correo</label>
          <input
            id={emailId}
            type="email"
            autoComplete="username"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          {mutation.isError && (
            <p role="alert" className="error">
              {errorMessage(mutation.error)}
            </p>
          )}
          <button type="submit" disabled={mutation.isPending || !email}>
            {mutation.isPending ? "Enviando…" : "Enviar enlace"}
          </button>
        </form>
      )}
      <p className="auth-links">
        <Link to="/login">Volver a iniciar sesión</Link>
      </p>
    </main>
  );
}
