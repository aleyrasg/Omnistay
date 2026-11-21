# OmniStay — Stack tecnológico y estructura del monorepo

> Documento de decisión. Define las tecnologías del proyecto, la justificación de cada una y cómo se organiza el código en un solo repositorio. Complementa a `plan-titulacion.md` (secciones 2, 4 y 5).

**Estado:** propuesta para revisión del equipo · noviembre de 2026
**Cierra el pendiente:** "Definir el stack tecnológico" (plan de titulación, sección 9)

---

## 1. Criterios de selección

Cada tecnología se eligió con los mismos cinco criterios, en este orden:

1. **Tiempo realista.** Dos personas, ~6 meses. Se prefiere lo que el equipo ya conoce o que tiene la curva de aprendizaje más corta, y se evita la complejidad que no se evalúa en la tesis.
2. **Coherencia con el protocolo.** El protocolo ya declara React (PWA), FastAPI, PostgreSQL, Redis, Celery y el ecosistema de ML en Python (Tabla 15). Cambiar algo de eso exige una razón fuerte, porque obliga a modificar el documento aprobado.
3. **Demostrable en la tesis.** Cada pieza de infraestructura debe poder probarse con evidencia (plan, sección 2.7).
4. **Costo.** Código abierto y servicios que caben en los créditos educativos de AWS; la infraestructura se apaga cuando no hay demostraciones.
5. **Un solo lenguaje por capa.** TypeScript en el navegador, Python en todo lo demás. Así la API, los *workers* y los modelos comparten código (modelos de datos, validaciones y lógica de pronóstico) sin duplicarlo.

---

## 2. Stack propuesto (resumen)

| Capa | Tecnología | Alternativa descartada |
| --- | --- | --- |
| Monorepo | **pnpm workspaces** (TypeScript) + **uv workspaces** (Python) + **Makefile** como punto de entrada único | Nx, Turborepo, Bazel, Pants |
| Frontend | **React 18 + TypeScript + Vite + vite-plugin-pwa** | Next.js, Angular |
| UI y datos en el cliente | Tailwind CSS + shadcn/ui · TanStack Query · React Router · Recharts | Material UI, Redux |
| Cliente de la API | Tipos generados desde OpenAPI (`openapi-typescript` + `openapi-fetch`) | Escribir los tipos a mano |
| API | **Python 3.12 + FastAPI + Pydantic v2** como **monolito modular** | Microservicios, NestJS, Django |
| Acceso a datos | SQLAlchemy 2.0 + Alembic (migraciones) + psycopg 3 | ORM de Django, SQL a mano |
| Tiempo real | WebSocket de FastAPI + **Redis pub/sub** entre servidores | Socket.IO, servicio aparte |
| Tareas de fondo | **Celery + Celery Beat** con Redis como *broker* | RQ, Dramatiq, Airflow |
| Base de datos | **PostgreSQL 16** con *Row-Level Security* por `hotel_id` | MySQL, MongoDB |
| Caché / estado en vivo | **Redis 7** | Memcached |
| ML y datos | pandas · statsmodels (Poisson, STL) · statsforecast (Croston/TSB, referencias) · LightGBM cuantílico · SHAP · scikit-learn · MLflow (seguimiento de experimentos) | Prophet, redes neuronales, SageMaker |
| Seguridad de aplicación | JWT (PyJWT) con roles · contraseñas con Argon2 · límite de peticiones | Cognito, Auth0 |
| Nube | **AWS** (créditos AWS Academy) | GCP, Azure |
| Infraestructura como código | **Terraform** | AWS CDK, CloudFormation |
| Cómputo web | **Auto Scaling Group de EC2** con contenedores Docker detrás de un **Application Load Balancer** | ECS Fargate, Kubernetes (EKS) |
| Firewall | **AWS WAF** (reglas administradas + límite por IP) + *Security Groups* entre capas | Firewall en una instancia propia |
| VPN de administración | **WireGuard** en una instancia pequeña (bastión) | AWS Client VPN |
| Frontend en producción | S3 + CloudFront | Servir el frontend desde la API |
| CI/CD | **GitHub Actions** (filtros por carpeta) + Amazon ECR | Jenkins, GitLab CI |
| Calidad de código | Ruff + mypy + pytest · ESLint + Prettier + Vitest · pre-commit | — |
| Pruebas de infraestructura y seguridad | **k6** (carga) · **OWASP ZAP** (vulnerabilidades) · Trivy (imágenes) · gitleaks (secretos) | JMeter, Locust |
| Desarrollo local | **Docker Compose** (PostgreSQL, Redis, API, worker) | Instalar todo en cada laptop |

---

## 3. Justificación por capa

### 3.1 Monorepo: pnpm + uv + Makefile

**Por qué un monorepo.** La API, los *workers*, los modelos y el frontend cambian juntos: una columna nueva en la tabla de movimientos de inventario afecta a la migración, al endpoint, al generador de datos sintéticos, al modelo de pronóstico y a la pantalla del gerente. En un solo repositorio ese cambio es **un solo pull request**, revisado y probado de una vez. Además, la tesis gana trazabilidad: cada issue del GitHub Project apunta a un solo historial.

**Por qué esta combinación de herramientas.** El proyecto es *políglota* (TypeScript + Python). Las herramientas "todo en uno" (Nx, Bazel, Pants) resuelven bien esto, pero exigen semanas de configuración y aprendizaje que no se evalúan. La alternativa ligera es usar el gestor nativo de cada lenguaje:

- **pnpm workspaces** para los paquetes de TypeScript (`apps/web`, `packages/api-client`). Es rápido, ahorra disco y evita dependencias "fantasma".
- **uv workspaces** para los paquetes de Python (`apps/api`, `apps/worker`, `packages/db`, `packages/ml`, `packages/synth`). Un solo `uv.lock` garantiza que la API, el *worker* y los notebooks usen exactamente las mismas versiones de pandas o LightGBM, lo que hace **reproducibles** los experimentos de la tesis. uv instala entre 10 y 100 veces más rápido que pip y también gestiona la versión de Python.
- **Makefile** como interfaz común: `make dev`, `make test`, `make lint`, `make migrate`. Nadie tiene que recordar qué herramienta va en qué carpeta.

Si más adelante crece el número de paquetes de TypeScript, se agrega **Turborepo** encima de pnpm sin reorganizar nada.

### 3.2 Frontend: React + Vite como PWA

- **React** ya está en el protocolo y es el ecosistema con más componentes y documentación.
- **Vite** en lugar de Next.js: la aplicación es una PWA detrás de inicio de sesión; no necesita renderizado en servidor ni SEO. Una aplicación estática se sirve desde S3 + CloudFront casi sin costo y no agrega otro servidor que mantener. `vite-plugin-pwa` genera el *service worker* y el manifiesto para instalarla y para que el kiosco funcione en pantalla completa.
- **TanStack Query** maneja caché, reintentos y sincronización con el servidor; junto con el WebSocket cubre el estado de habitaciones en tiempo real sin necesidad de Redux.
- **Tailwind + shadcn/ui**: componentes accesibles que se copian al proyecto (no son una dependencia cerrada) y permiten vistas por rol consistentes con poco esfuerzo.
- **Cliente generado desde OpenAPI**: FastAPI publica su contrato automáticamente; el frontend genera sus tipos a partir de él. Si la API cambia, el frontend deja de compilar en CI en lugar de fallar en producción. Este es uno de los beneficios más concretos del monorepo.

### 3.3 API: FastAPI como monolito modular

**FastAPI** se mantiene del protocolo: es Python (el mismo lenguaje de los modelos), valida con Pydantic, documenta la API sola (Swagger/OpenAPI), es asíncrono y soporta WebSockets de forma nativa.

**Monolito modular y no microservicios.** El protocolo habla de "servicios FastAPI" por módulo. La recomendación es implementarlos como **módulos dentro de una sola aplicación** (`front_office`, `housekeeping`, `fnb`, `inventory`, `analytics`, `auth`), con fronteras claras entre ellos. Razones:

- Con dos personas, los microservicios multiplican el trabajo (un despliegue, una base, una red y un monitoreo por servicio) sin aportar a la evaluación.
- **La escalabilidad que pide el profesor se demuestra igual**: el clúster web corre *n* copias idénticas del monolito detrás del balanceador. Eso es escalamiento horizontal.
- Las fronteras por módulo permiten extraer un servicio después (por ejemplo, el channel manager en el roadmap comercial) sin reescribir.

**SQLAlchemy 2.0 + Alembic**: el estándar de Python para bases relacionales, con migraciones versionadas que viven en el repositorio y corren en CI.

### 3.4 Tiempo real: WebSocket + Redis pub/sub

El balanceador puede mandar a la recamarera al servidor 1 y al recepcionista al servidor 2. Cuando la recamarera marca una habitación como limpia, el servidor 1 publica el evento en Redis y **todos** los servidores lo reenvían a sus clientes conectados. Así los servidores web siguen siendo **sin estado**, que es la condición para que el autoescalado y la prueba de "apagar un servidor" funcionen (plan, secciones 2.3 y 2.4).

### 3.5 Tareas de fondo: Celery

Los pronósticos nocturnos, el reentrenamiento semanal y las alertas de merma no deben correr dentro de los servidores web. **Celery** está en el protocolo, es el estándar de Python, reutiliza Redis como *broker* (no agrega infraestructura) y **Celery Beat** programa las tareas periódicas. El *worker* es una aplicación aparte (`apps/worker`) por una razón práctica: carga LightGBM, SHAP y pandas, que pesan cientos de MB. Separarlo deja la imagen de la API ligera, de modo que un servidor nuevo arranca rápido durante el autoescalado.

Airflow o Prefect se descartan: son orquestadores completos para decenas de *pipelines*; aquí hay tres o cuatro tareas programadas.

### 3.6 Datos: PostgreSQL + Redis

- **PostgreSQL** está en el protocolo y tiene lo que la tesis necesita: transacciones para el inventario, **Row-Level Security** para aislar hoteles a nivel de base de datos (no solo en el código), funciones de ventana para KPIs y réplicas de lectura en RDS.
- **Redis** guarda sesiones, estado de habitaciones en vivo, el pub/sub del punto anterior y la cola de Celery: un servicio, cuatro usos.

### 3.7 Machine learning y datos

Se adopta exactamente el conjunto de técnicas de la Tabla 16 del protocolo, organizado como una **librería propia** (`packages/ml`) que usan tanto los notebooks como el *worker*:

| Necesidad | Librería |
| --- | --- |
| Manipulación de datos | pandas |
| Regresión de Poisson y descomposición STL | statsmodels |
| Croston/TSB y métodos de referencia (promedio por día de la semana) | statsforecast |
| Pronóstico cuantílico global (P50, P75, P90) | LightGBM |
| Explicabilidad | SHAP |
| Validación temporal y métricas auxiliares | scikit-learn |
| Registro de experimentos, métricas y modelos | MLflow |
| Generador de datos sintéticos | `packages/synth` (propio, con NumPy) |

**Por qué una librería y no solo notebooks.** El mismo código que se evalúa en el notebook es el que corre en producción cada noche. Esto evita la diferencia clásica entre "el modelo del experimento" y "el modelo desplegado", y permite probar las métricas (WAPE, pinball, sesgo) con pytest.

**MLflow** registra cada entrenamiento con sus parámetros y métricas. Para la tesis eso produce, sin trabajo extra, la tabla de comparación entre modelos y contra el método de referencia (fase 3 del plan). También soporta la regla del protocolo: un modelo nuevo reemplaza al anterior solo si mejora el error. Se descartan Prophet (bajo desempeño en demanda intermitente) y redes neuronales (requieren más datos de los que habrá y son menos explicables, contra el principio de transparencia del protocolo, sección 4.5).

### 3.8 Infraestructura en AWS con Terraform

**AWS** porque la sugerencia del profesor menciona su calculadora y porque AWS Academy otorga créditos. **Terraform** porque describe toda la arquitectura en archivos versionados: `terraform apply` la levanta en minutos y `terraform destroy` la apaga, que es la estrategia de costos del plan (sección 6). Además, `terraform plan` deja evidencia revisable de cada cambio de infraestructura, y la herramienta sirve con cualquier nube.

Correspondencia con la arquitectura del profesor:

| Pieza del profesor | Implementación |
| --- | --- |
| Firewall | AWS WAF frente al balanceador (reglas administradas contra inyección SQL y XSS, límite por IP) + *Security Groups* que solo permiten el tráfico capa a capa |
| VPN | WireGuard en una instancia `t4g.nano` en la subred pública; es la única forma de llegar por SSH a los servidores y a la base de datos |
| Balanceador de carga | Application Load Balancer: termina HTTPS, soporta WebSockets y revisa la salud de cada servidor |
| Clúster de servidores web | Auto Scaling Group de EC2 en dos zonas de disponibilidad, cada instancia corre el contenedor de la API; mínimo 2, escala por CPU |
| Servidores de base de datos | RDS PostgreSQL Multi-AZ (principal + espera) y una réplica de lectura para Analytics y entrenamiento, en subred privada; ElastiCache Redis también privado |
| Calculadora de AWS | AWS Pricing Calculator con los mismos recursos del Terraform en tres escenarios (5, 20 y 100 hoteles) |

**¿Por qué EC2 y no ECS Fargate o Kubernetes?** Las tres opciones escalan horizontalmente. Se elige EC2 con Auto Scaling porque: (1) corresponde literalmente al "clúster de servidores web" del profesor y permite mostrar en la demostración servidores reales que se apagan y se reemplazan; (2) es el servicio con menos restricciones en AWS Academy; (3) es más barato que Fargate para cargas constantes pequeñas. Kubernetes (EKS) se descarta por costo fijo (~73 USD/mes solo el plano de control) y complejidad. Como la aplicación ya va en contenedores, migrar a ECS después no requiere cambiar código.

**¿Por qué WireGuard y no AWS Client VPN?** Client VPN cobra por hora por cada asociación de subred y por cada conexión activa; para dos administradores es el componente más caro de la arquitectura. WireGuard es código abierto, cuesta lo que la instancia más pequeña y su configuración es corta y explicable en la tesis.

> **Validar antes de enero:** AWS Academy Learner Lab restringe algunos servicios y la creación de roles de IAM. Hay que confirmar que estén disponibles WAF, ElastiCache, réplicas de RDS y CloudFront en la cuenta asignada. Si alguno no está, el plan B es: ModSecurity en Nginx en lugar de WAF, Redis en EC2 en lugar de ElastiCache, y servir el frontend desde el balanceador.

### 3.9 CI/CD y calidad

**GitHub Actions**, porque el repositorio y el Project ya están en GitHub. Cada *workflow* tiene filtros por carpeta: un cambio en `apps/web` no corre las pruebas de ML. Flujo:

1. *Pull request*: lint, pruebas, verificación de tipos y `terraform plan`.
2. *Merge* a `main`: se construyen las imágenes, se suben a ECR y se despliega al entorno de demostración.
3. Semanal o manual: OWASP ZAP contra el entorno desplegado, Trivy sobre las imágenes y gitleaks sobre el historial.

**k6** para las pruebas de carga del plan (sección 2.7): los escenarios se escriben en JavaScript, viven en el repositorio y exportan tiempos de respuesta y percentiles que van directo a las tablas de resultados.

---

## 4. Estructura del monorepo

```
omnistay/
├── apps/
│   ├── web/              # PWA React + Vite (todas las vistas por rol y el kiosco)
│   ├── api/              # FastAPI: monolito modular (REST + WebSocket)
│   │   └── src/omnistay_api/modules/
│   │       ├── auth/  front_office/  housekeeping/
│   │       ├── fnb/   inventory/     analytics/
│   └── worker/           # Celery + Beat: pronósticos, reentrenamiento, alertas
├── packages/
│   ├── db/               # Modelos SQLAlchemy, migraciones Alembic, políticas RLS
│   ├── ml/               # Librería de pronóstico: features, modelos, métricas, SHAP
│   ├── synth/            # Generador de datos sintéticos de consumo
│   └── api-client/       # Cliente TypeScript generado desde el OpenAPI de la API
├── ml/
│   ├── notebooks/        # Análisis exploratorio y experimentos (usan packages/ml)
│   └── data/             # Datos locales (fuera de git)
├── infra/
│   ├── terraform/        # Red, seguridad, cómputo, datos, VPN, edge
│   └── loadtest/         # Escenarios k6
├── docs/                 # Plan, protocolo, este documento, diagramas
├── .github/              # CI, plantillas de issues
├── docker-compose.yml    # Entorno local completo
├── Makefile              # Comandos comunes
├── package.json + pnpm-workspace.yaml   # Workspace TypeScript
└── pyproject.toml + uv.lock             # Workspace Python
```

### 4.1 Reglas de dependencia

Las dependencias van en una sola dirección; nunca al revés:

```
apps/web ──► packages/api-client ──(se genera de)──► apps/api
apps/api ──────► packages/db
apps/worker ───► packages/db, packages/ml
packages/ml ───► (sin dependencias internas)
packages/synth ► packages/db (para escribir los datos generados)
ml/notebooks ──► packages/ml, packages/synth
```

- La API **no** depende de `packages/ml`: no carga LightGBM. Lee los pronósticos ya calculados que el *worker* guarda en la base de datos.
- `packages/ml` no conoce la base de datos: recibe y devuelve DataFrames. Así se prueba y se usa en notebooks sin levantar nada.

### 4.2 Reparto entre las dos vías de trabajo

| Vía | Carpetas principales |
| --- | --- |
| Infraestructura y seguridad | `infra/`, `.github/workflows/`, `apps/api/modules/auth`, `packages/db` (RLS) |
| Datos y ML | `packages/synth`, `packages/ml`, `ml/notebooks`, `apps/worker` |
| Compartido (BPM, fase 2) | `apps/web`, `apps/api/modules/*` |

Se recomienda un archivo `CODEOWNERS` para que cada vía revise los PR de la otra en sus carpetas.

---

## 5. Cómo implementarlo

### 5.1 Requisitos en cada laptop

- Git, Docker Desktop, Node 22 LTS (`corepack enable` activa pnpm), uv (instala Python 3.12 por sí solo).
- Opcional en fase 1: Terraform y la CLI de AWS.

### 5.2 Primer arranque

```bash
corepack enable          # activa pnpm
make install             # uv sync + pnpm install
make dev                 # levanta PostgreSQL, Redis, API y worker con Docker Compose
pnpm --filter web dev    # frontend en http://localhost:5173
make test                # pruebas de Python y TypeScript
```

### 5.3 Orden sugerido (fase 1 del plan, 15 dic – 30 ene)

| Semana | Infraestructura y seguridad | Datos y ML |
| --- | --- | --- |
| 1 | Esqueleto del monorepo (ya creado), CI con lint y pruebas | Esquema de la tabla de movimientos de inventario en `packages/db` |
| 2 | Terraform: VPC, subredes públicas y privadas, Security Groups | Primera versión de `packages/synth`: ocupación diaria y consumo de amenities |
| 3 | RDS + ElastiCache privados; bastión con WireGuard | Generador: recetas F&B, blancos, estacionalidad y feriados de Jalisco |
| 4 | ALB + Auto Scaling Group + imágenes en ECR | Métricas WAPE/pinball/sesgo en `packages/ml` con pruebas |
| 5 | Login con roles (JWT), RLS por `hotel_id` | Métodos de referencia y primer notebook exploratorio |
| 6 | WAF, despliegue automático desde `main` | MLflow local registrando el primer experimento |

### 5.4 Convenciones

- **Ramas:** `feat/…`, `fix/…`, `infra/…`, `ml/…`, `docs/…`; un PR por issue del Project.
- **Commits:** Conventional Commits (`feat(api): check-in endpoint`).
- **Decisiones:** cada decisión técnica importante que cambie este documento se registra como ADR corto en `docs/adr/`. Es evidencia directa para el capítulo de metodología.
- **Secretos:** nunca en el código; `.env` local fuera de git y AWS Secrets Manager / SSM en la nube.

---

## 6. Cambios que implica en el protocolo

| Punto del protocolo | Ajuste |
| --- | --- |
| Tabla 15, capa "Módulos de negocio: Servicios FastAPI" | Precisar que son módulos de un monolito modular escalado horizontalmente |
| Tabla 15, capa "Datos" | Agregar la capa de infraestructura: ALB, Auto Scaling, WAF, VPN WireGuard, RDS Multi-AZ, Terraform |
| Sección 4.2 | Agregar el diagrama de infraestructura de AWS |
| OR-Tools y Claude API | Pasan a trabajo futuro, junto con los módulos fuera de alcance (plan, sección 4.2) |
| Nuevo | MLflow para el registro de experimentos y k6 / OWASP ZAP para las pruebas |

---

## 7. Lo que ya está hecho

- [x] Revisión del stack declarado en el protocolo.
- [x] Propuesta justificada de stack y estructura (este documento).
- [x] Esqueleto del monorepo creado en el repositorio.

## 8. Próximos pasos

- [ ] Revisar este documento entre los dos integrantes y ajustar.
- [ ] Confirmar qué servicios permite la cuenta de AWS Academy (sección 3.8).
- [ ] Validar con los asesores el monolito modular y la elección de WireGuard.
- [ ] Hacer el primer commit del esqueleto y activar CI.
- [ ] Agregar `CODEOWNERS` con el reparto de la sección 4.2.
- [ ] Dibujar el diagrama de infraestructura de AWS para el protocolo.
- [ ] Actualizar la Tabla 15 del protocolo (sección 6).
