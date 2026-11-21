// Prueba de humo con k6: `k6 run -e BASE_URL=https://<alb> infra/loadtest/smoke.js`
// Los escenarios de la tesis (muchos hoteles, autoescalado) se agregan como archivos aparte.
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: 10,
  duration: "30s",
  thresholds: { http_req_duration: ["p(95)<500"], http_req_failed: ["rate<0.01"] },
};

export default function () {
  const res = http.get(`${__ENV.BASE_URL || "http://localhost:8000"}/health`);
  check(res, { "status 200": (r) => r.status === 200 });
  sleep(1);
}
