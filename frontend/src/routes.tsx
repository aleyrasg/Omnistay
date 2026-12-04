import { Link, Outlet, createBrowserRouter, useParams } from "react-router-dom";

/** Vistas por rol del documento de stack (sección 2). Cada una se llena con su módulo. */
const ROLES = [
  { path: "recepcion", label: "Recepción", modulos: "Front Office" },
  { path: "camaristas", label: "Camaristas", modulos: "Housekeeping" },
  { path: "ama-de-llaves", label: "Ama de llaves", modulos: "Housekeeping" },
  { path: "tecnicos", label: "Técnicos", modulos: "Mantenimiento" },
  { path: "cocina", label: "Cocina (KDS)", modulos: "Room service" },
  { path: "gerente", label: "Gerente", modulos: "Analytics, Compras, Almacén, CRM" },
  { path: "admin", label: "Super admin", modulos: "Hoteles y usuarios" },
] as const;

function Layout() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b bg-white px-4 py-3">
        <Link to="/" className="font-semibold">
          OmniStay
        </Link>
      </header>
      <main className="mx-auto max-w-5xl p-4">
        <Outlet />
      </main>
    </div>
  );
}

function Inicio() {
  return (
    <ul className="grid gap-3 sm:grid-cols-2">
      {ROLES.map((r) => (
        <li key={r.path}>
          <Link to={`/${r.path}`} className="block rounded-lg border bg-white p-4 hover:bg-slate-100">
            <span className="font-medium">{r.label}</span>
            <span className="block text-sm text-slate-500">{r.modulos}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}

function Pendiente({ titulo }: { titulo: string }) {
  return (
    <section>
      <h1 className="text-xl font-semibold">{titulo}</h1>
      <p className="mt-2 text-slate-500">Vista pendiente de implementar.</p>
    </section>
  );
}

/** Link del huésped: sin cuenta ni instalación (Canal huésped). */
function Huesped() {
  const { token } = useParams();
  return <Pendiente titulo={`Mi estancia (${token?.slice(0, 6)}…)`} />;
}

export const router = createBrowserRouter([
  { path: "/g/:token", element: <Huesped /> },
  {
    path: "/",
    element: <Layout />,
    children: [
      { index: true, element: <Inicio /> },
      ...ROLES.map((r) => ({ path: r.path, element: <Pendiente titulo={r.label} /> })),
    ],
  },
]);
