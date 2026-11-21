import { Route, Routes } from "react-router-dom";

// Vistas por rol (se agregan en la fase 2): recepción, housekeeping, F&B, almacén, gerente,
// huésped (link por reserva) y kiosco. Todas en la misma PWA.
export default function App() {
  return (
    <Routes>
      <Route path="/" element={<h1>OmniStay</h1>} />
    </Routes>
  );
}
