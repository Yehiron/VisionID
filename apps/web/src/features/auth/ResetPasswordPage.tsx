import { useMutation } from "@tanstack/react-query";
import { type FormEvent, useEffect, useId, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router";

import { ApiError } from "../../shared/api/client";
import { confirmPasswordReset } from "./api";

const MIN_LENGTH = 12;

const RULES: Record<string, string> = {
  too_short: `Usa al menos ${MIN_LENGTH} caracteres. Una frase fácil de recordar funciona bien.`,
  too_long: "La contraseña es demasiado larga.",
  contains_email: "No incluyas tu correo en la contraseña.",
  repeated_character: "No repitas un solo carácter.",
};

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 422) {
      const rules = error.problem?.violations ?? [];
      return rules.map((r) => RULES[r] ?? "La contraseña no cumple la política.").join(" ");
    }
    if (error.status === 400) return "El enlace no es válido o ya venció. Solicita uno nuevo.";
    if (error.status === 429) {
      return `Demasiados intentos. Vuelve a intentarlo en ${error.retryAfter ?? 60} segundos.`;
    }
  }
  return "No pudimos cambiar la contraseña. Inténtalo de nuevo en unos minutos.";
}

function tokenFromHash(hash: string): string {
  return new URLSearchParams(hash.replace(/^#/, "")).get("token") ?? "";
}

export function ResetPasswordPage() {
  const location = useLocation();
  const navigate = useNavigate();
  // El token llega en el fragmento (#): el navegador nunca lo envía al servidor.
  const [token] = useState(() => tokenFromHash(location.hash));
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const passwordId = useId();
  const confirmationId = useId();
  const hintId = useId();

  // Quita el token de la barra de direcciones y del historial apenas se lee.
  useEffect(() => {
    if (location.hash) void navigate(location.pathname, { replace: true });
  }, [location.hash, location.pathname, navigate]);

  const mutation = useMutation({
    mutationFn: () => confirmPasswordReset(token, password),
    onSettled: () => {
      setPassword("");
      setConfirmation("");
    },
  });

  const mismatch = confirmation.length > 0 && confirmation !== password;

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    if (!mismatch) mutation.mutate();
  };

  if (!token) {
    return (
      <main className="auth">
        <h1>SARA</h1>
        <h2>Enlace incompleto</h2>
        <p role="alert" className="error">
          Abre el enlace completo que recibiste por correo o solicita uno nuevo.
        </p>
        <p className="auth-links">
          <Link to="/recuperar">Solicitar un enlace nuevo</Link>
        </p>
      </main>
    );
  }

  if (mutation.isSuccess) {
    return (
      <main className="auth">
        <h1>SARA</h1>
        <h2>Contraseña actualizada</h2>
        <p role="status" className="success">
          Cerramos todas tus sesiones abiertas por seguridad. Ya puedes ingresar con tu nueva
          contraseña.
        </p>
        <p className="auth-links">
          <Link to="/login">Iniciar sesión</Link>
        </p>
      </main>
    );
  }

  return (
    <main className="auth">
      <h1>SARA</h1>
      <p className="subtitle">Sistema de Asistencia Inteligente</p>
      <form onSubmit={onSubmit} noValidate>
        <h2>Definir nueva contraseña</h2>
        <label htmlFor={passwordId}>Nueva contraseña</label>
        <input
          id={passwordId}
          type="password"
          autoComplete="new-password"
          required
          minLength={MIN_LENGTH}
          aria-describedby={hintId}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <p id={hintId} className="hint">
          Mínimo {MIN_LENGTH} caracteres. No incluyas tu correo.
        </p>
        <label htmlFor={confirmationId}>Repite la contraseña</label>
        <input
          id={confirmationId}
          type="password"
          autoComplete="new-password"
          required
          value={confirmation}
          onChange={(e) => setConfirmation(e.target.value)}
          aria-invalid={mismatch || undefined}
        />
        {mismatch && (
          <p role="alert" className="error">
            Las contraseñas no coinciden.
          </p>
        )}
        {mutation.isError && (
          <p role="alert" className="error">
            {errorMessage(mutation.error)}
          </p>
        )}
        <button
          type="submit"
          disabled={mutation.isPending || password.length < MIN_LENGTH || confirmation !== password}
        >
          {mutation.isPending ? "Guardando…" : "Guardar contraseña"}
        </button>
      </form>
    </main>
  );
}
