# Guía de desarrollo de OmniStay

Guía para trabajar en el código entre los dos integrantes del equipo: qué hay en el repositorio,
cómo levantarlo, cómo repartir el trabajo sin pisarse y cómo agregar funciones a un módulo.

La arquitectura sale de [OmniStay_Stack_e_Infraestructura.docx](tecnico/OmniStay_Stack_e_Infraestructura.docx)
(v2.0). Si algo de esta guía contradice ese documento, manda el documento, y hay que actualizar la guía.

---

## 1. Qué se hizo en la base del proyecto

Es el esqueleto completo de la arquitectura. Ya funciona de punta a punta, **pero los diez
módulos todavía no tienen lógica de negocio**.

| Pieza | Estado |
| --- | --- |
| Monolito modular en FastAPI con los 10 módulos como paquetes | ✅ Paquetes y routers creados, vacíos |
| Login con JWT (30 min) y contraseñas con Argon2 | ✅ `POST /auth/login` |
| Roles: recepción, camarista, ama de llaves, técnico, cocina, gerente, super admin | ✅ `require_roles(...)` |
| Aislamiento por hotel: toda consulta se filtra sola por `hotel_id` | ✅ Probado en PostgreSQL |
| Tiempo real: Redis Pub/Sub → WebSocket `/ws` por hotel | ✅ Probado con varios procesos |
| Límite de peticiones (slowapi, contador en Redis) | ✅ En el login: 10 por minuto |
| Celery con colas `ia`, `notificaciones`, `default` y calendario de Beat | ✅ Las tareas solo registran que corrieron |
| Migraciones con Alembic (`btree_gist`, `hotels`, `users`) | ✅ |
| Interfaces de WhatsApp, correo, PAC, pagos, clima y R2 | ⏳ Solo las interfaces, sin implementación |
| PWA en React 18 + Vite + Tailwind + TanStack Query, una ruta por rol | ✅ Pantallas vacías |
| Docker Compose con Caddy (HTTPS), memoria de la Tabla 4 | ✅ |
| CI en GitHub Actions: backend, frontend e imagen arm64 | ✅ |
| Despliegue a la VM de Oracle y publicación en GHCR | ⏳ Fase 1 |
| Respaldo diario a R2 | ⏳ Hay script manual (`infra/scripts/backup.sh`), falta programarlo |

### Estructura

```
backend/
  app/core/          configuración, auth, filtro por hotel, tiempo real, adaptadores
  app/modules/       front_office, housekeeping, maintenance, room_service, inventory,
                     crm, purchasing, analytics, guest_channel, invoicing
  app/workers/       Celery y calendario de tareas
  app/seed.py        hotel y usuario de demostración
  migrations/        Alembic
  tests/
frontend/            PWA (src/routes.tsx tiene las vistas por rol)
infra/               docker-compose.yml, docker-compose.dev.yml, Caddyfile, scripts/backup.sh
ml/                  notebooks y datos locales (los datos no se suben)
scripts/             setup.sh, test-backend.sh
docs/                protocolo, documentos técnicos, planeación
```

---

## 2. Primer arranque

Requisitos: **Docker Desktop** (corriendo), **Node 22+** y, opcional, **Python 3.12**.
En Windows, trabaja dentro de WSL2 (Ubuntu).

```bash
git clone https://github.com/aleyrasg/Omnistay.git
cd Omnistay
./scripts/setup.sh
```

El script:

1. Revisa los requisitos.
2. Crea `infra/.env` con contraseñas aleatorias. Si un puerto está ocupado en tu computadora,
   elige el siguiente libre (por ejemplo, PostgreSQL en 5433).
3. Levanta el backend en Docker y aplica las migraciones.
4. Crea **Hotel Demo** con el usuario `gerente@demo.mx` / `demo-omnistay`.
5. Instala el frontend y, si tienes Python 3.12, crea `backend/.venv`.

Se puede volver a correr cuando quieras: no repite lo que ya está hecho y nunca sobrescribe tu
`infra/.env`.

Al terminar:

| Qué | Dónde |
| --- | --- |
| API vía Caddy (como en el servidor) | https://localhost/health (acepta el certificado local) |
| API directa y documentación | http://localhost:8000/docs |
| PWA | `cd frontend && npm run dev` → http://localhost:5173 |
| Uptime Kuma | http://localhost:3001 |

Los puertos reales están en tu `infra/.env` (`API_PORT`, `KUMA_PORT`, …).

---

## 3. Comandos del día a día

Para no escribir los dos `-f` cada vez:

```bash
alias dc='docker compose -f infra/docker-compose.yml -f infra/docker-compose.dev.yml'
```

| Para… | Comando |
| --- | --- |
| Levantar todo (y reconstruir si cambió el backend) | `dc up -d --build` |
| Apagar (los datos se conservan) | `dc down` |
| Ver logs | `dc logs -f api` · `dc logs -f worker` |
| Pruebas, lint y formato del backend (como CI) | `./scripts/test-backend.sh` |
| Lint y build del frontend (como CI) | `cd frontend && npm run lint && npm run build` |
| Entrar a PostgreSQL | `dc exec postgres psql -U omnistay -d omnistay` |
| Generar tipos de TypeScript desde la API | `cd frontend && npm run gen:api` |

**Borrar la base local y empezar de cero.** `dc down -v` borra los volúmenes; se pierden
todos los datos locales. Después corre `./scripts/setup.sh` otra vez.

> El backend corre en Docker con la imagen construida, así que **después de cambiar código del
> backend hay que reconstruir** (`dc up -d --build api worker beat`). Si tienes Python 3.12,
> puedes correr la API con recarga automática: `dc stop api`, y luego en `backend/`:
> `DATABASE_URL=postgresql+asyncpg://omnistay:<POSTGRES_PASSWORD>@localhost:<POSTGRES_PORT>/omnistay .venv/bin/uvicorn app.main:app --reload --port <API_PORT>`.

---

## 4. Cómo trabajamos entre dos

### Ramas y pull requests

- Nadie sube directo a `main`. Todo cambio entra por **pull request**.
- Una rama por tarea, corta y con prefijo: `feat/front-office-reservas`, `fix/login-roles`,
  `docs/guia`, `infra/deploy-oracle`.
- Antes de empezar: `git switch main && git pull` y crea tu rama desde ahí.
- El PR solo se une a `main` cuando **la CI está en verde** y **lo revisó la otra persona**.
- Si `main` avanzó mientras trabajabas: `git fetch && git rebase origin/main`.
- Commits y PRs en español, en imperativo: "Agrega reservas a Front Office".

### Reparto del trabajo

El plan de titulación propone dos vías en paralelo que se juntan en el BPM:

| Vía | Incluye |
| --- | --- |
| **Infraestructura y seguridad** | Despliegue a Oracle, Caddy, respaldos, monitoreo, pruebas de carga y de falla, auth y roles |
| **Datos y ML** | Generador de datos sintéticos, `ml/`, Analytics (pronósticos, ABC-XYZ, SHAP) |

Para los módulos, el orden lo marcan las dependencias (Tabla 8 del documento de stack):

1. **Front Office** y **Almacén**: no dependen de nadie.
2. **Housekeeping** y **Room service**: dependen de los dos anteriores. Son los que generan
   el consumo con el que se entrena Analytics.
3. **CRM**, **Canal huésped** y **Mantenimiento**.
4. **Analytics** (cuando haya historial), luego **Compras** y **Facturación**.

Para no pisarse: **cada quien toma módulos completos**. Las piezas compartidas (`app/core/`,
`infra/`, `.github/`, `frontend/src/routes.tsx`) se cambian en PRs pequeños y avisando a la otra
persona.

### Migraciones entre dos

Dos ramas que crean migraciones al mismo tiempo terminan con dos "head" en Alembic. Para evitarlo:

- Haz `git pull` de `main` justo antes de generar una migración.
- Si al hacer rebase aparecen dos heads (`alembic heads` muestra dos), cambia el
  `down_revision` de tu migración para que apunte a la que ya está en `main`.
- Nunca edites una migración que ya se unió a `main`; crea una nueva.

---

## 5. Cómo agregar funciones a un módulo

Ejemplo: tabla de habitaciones y un endpoint en **Front Office**.

**1. El modelo** en `backend/app/modules/front_office/models.py`. Toda tabla de negocio hereda
`TenantMixin` (agrega `hotel_id`):

```python
import uuid

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, TenantMixin, TimestampMixin


class Room(TenantMixin, TimestampMixin, Base):
    __tablename__ = "rooms"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    number: Mapped[str] = mapped_column(String(10))
    floor: Mapped[int]
```

**2. La migración.** Alembic detecta los modelos de cada `models.py` por su cuenta:

```bash
dc up -d --build migrate      # que la base esté al día
dc run --rm -v "$PWD/backend/migrations:/app/migrations" migrate \
  alembic revision --autogenerate -m "front office: rooms"
dc up -d --build              # aplica la migración nueva
```

Revisa siempre el archivo generado en `backend/migrations/versions/` antes de subirlo.

**3. El endpoint** en `backend/app/modules/front_office/router.py`:

```python
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import realtime
from app.core.deps import require_roles, tenant_session
from app.core.models import Role
from app.core.security import TokenData
from app.modules.front_office.models import Room

router = APIRouter(prefix="/front-office", tags=["front_office"])


@router.get("/rooms")
async def list_rooms(
    user: TokenData = Depends(require_roles(Role.RECEPCION, Role.GERENTE)),
    session: AsyncSession = Depends(tenant_session),
) -> list[dict]:
    rooms = await session.scalars(select(Room).order_by(Room.number))  # ya filtrado por hotel
    return [{"id": str(r.id), "number": r.number, "floor": r.floor} for r in rooms]


@router.post("/rooms/{number}/status/{status}")
async def change_status(
    number: str,
    status: str,
    user: TokenData = Depends(require_roles(Role.RECEPCION, Role.AMA_DE_LLAVES)),
) -> dict:
    # Avisa a todas las pantallas abiertas del hotel (recepción, housekeeping, mantenimiento).
    await realtime.publish(user.hotel_id, "room.status", {"number": number, "status": status})
    return {"ok": True}
```

Reglas que no se rompen:

- **Usa `tenant_session`** en todo endpoint con datos de un hotel. `get_session` (sin filtro)
  es solo para el login y para el super admin.
- **Al crear filas, asigna `hotel_id=user.hotel_id`.** El filtro automático cubre lecturas,
  cambios y borrados, no las inserciones.
- **Lo pesado va a Celery.** Entrenar, pronosticar y enviar mensajes masivos nunca ocurre dentro
  de una petición: agrega la tarea en `app/workers/tasks.py` y llámala con `.delay()`.
- **Servicios externos solo por adaptadores** (`app/core/adapters/`), nunca llamando directo al
  proveedor desde un módulo.
- **Cada cambio de estado se publica** con `realtime.publish(...)` para que las pantallas se
  actualicen solas.
- **Agrega pruebas** en `backend/tests/` para lo que escribas.

### Convenciones

- **Código en inglés** (tablas, clases, funciones), con los nombres de tabla del documento de stack.
- **Comentarios, docstrings, mensajes al usuario y documentación en español.**
- Python: `ruff` define el estilo; corre `./scripts/test-backend.sh` antes de subir.
- TypeScript: `npm run lint`.
- **Nunca se suben secretos.** `infra/.env` y `frontend/.env` están en `.gitignore`. Si
  agregas una variable nueva, ponla también en el `.env.example` correspondiente, con un valor
  de ejemplo.

---

## 6. Problemas comunes

| Síntoma | Causa y solución |
| --- | --- |
| `setup.sh` dice que el puerto 80 o 443 está ocupado | Otro programa (otro servidor web, Skype, AirPlay en macOS…) los usa. Ciérralo y vuelve a correr el script. |
| El navegador marca https://localhost como inseguro | El certificado es local y lo crea Caddy. Acéptalo; en el servidor será uno real. |
| Un cambio del backend no se ve | La API corre desde la imagen: `dc up -d --build api worker beat`. |
| `alembic` dice "Multiple head revisions" | Dos migraciones en paralelo; ver *Migraciones entre dos*. |
| La PWA no llega a la API | Revisa que `API_PORT` en `infra/.env` sea el puerto en el que corre la API; Vite lo lee de ahí. |
| Error de memoria al entrenar modelos | La imagen se construye sin librerías de ML; pon `INSTALL_ML=true` en `infra/.env` y reconstruye el worker. |

---

## 7. Pendientes de la base

- [ ] Instalar shadcn/ui en el frontend (`cd frontend && npx shadcn@latest init`; el alias `@/` ya está).
- [ ] Despliegue a la VM de Oracle: publicar imágenes en GHCR y desplegar por SSH desde GitHub Actions.
- [ ] Programar el respaldo diario a R2.
- [ ] Implementar los adaptadores (Resend, WhatsApp, Facturama, Mercado Pago, Open-Meteo, R2).
- [ ] Decidir si se agrega Row-Level Security en PostgreSQL además del filtro de la aplicación (lo pide el plan de titulación).
- [ ] Aclarar con el profesor la VPN y el balanceador del plan de titulación frente a la infraestructura del documento de stack.
