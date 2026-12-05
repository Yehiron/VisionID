import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Navigate } from "react-router";

import { ApiError } from "../../shared/api/client";
import { getMe, logout } from "./api";

const ROLE_LABELS: Record<string, string> = {
  aprendiz: "Aprendiz",
  instructor: "Instructor",
  coordinacion: "Bienestar / Coordinación",
  vigilancia: "Vigilancia / Portería",
  superadmin: "Superadministrador",
};

export function HomePage() {
  const queryClient = useQueryClient();
  const me = useQuery({ queryKey: ["me"], queryFn: getMe, retry: false });
  const exit = useMutation({
    mutationFn: logout,
    onSettled: () => queryClient.removeQueries({ queryKey: ["me"] }),
  });

  if (me.isPending) {
    return (
      <main aria-busy="true">
        <p>Cargando…</p>
      </main>
    );
  }
  if (me.isError) {
    if (me.error instanceof ApiError && me.error.status === 401) {
      return <Navigate to="/login" replace />;
    }
    if (me.error instanceof ApiError && me.error.status === 403) {
      return (
        <main>
          <h1>Sin acceso</h1>
          <p role="alert">Tu cuenta aún no tiene un rol asignado. Contacta a coordinación.</p>
        </main>
      );
    }
    return (
      <main>
        <p role="alert">No pudimos cargar tu información. Recarga la página.</p>
      </main>
    );
  }
  if (exit.isSuccess) return <Navigate to="/login" replace />;

  const user = me.data;
  return (
    <main>
      <header className="topbar">
        <h1>Hola, {user.display_name}</h1>
        <button type="button" onClick={() => exit.mutate()} disabled={exit.isPending}>
          Cerrar sesión
        </button>
      </header>
      <dl>
        <dt>Correo</dt>
        <dd>{user.email}</dd>
        <dt>Roles</dt>
        <dd>{user.roles.map((r) => ROLE_LABELS[r] ?? r).join(", ") || "Sin roles"}</dd>
      </dl>
    </main>
  );
}
