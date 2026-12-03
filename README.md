# OmniStay

Plataforma inteligente de gestión hotelera con BPM, CRM del huésped e inteligencia de insumos,
para hoteles boutique, independientes y cadenas pequeñas de México y Latinoamérica.
Proyecto de titulación — Ingeniería en Desarrollo de Software, CETI.

## Arquitectura

Monolito modular: un solo backend en FastAPI con un paquete por cada uno de los diez módulos,
que comparten base de datos, autenticación y estado en tiempo real. El detalle está en
[docs/tecnico/OmniStay_Stack_e_Infraestructura.docx](docs/tecnico/OmniStay_Stack_e_Infraestructura.docx).

| Carpeta | Contenido |
| --- | --- |
| `frontend/` | PWA en React + TypeScript (Vite); vistas por rol y link del huésped |
| `backend/app/modules/` | Un paquete por módulo: `front_office`, `housekeeping`, `maintenance`, `room_service`, `inventory`, `crm`, `purchasing`, `analytics`, `guest_channel`, `invoicing` |
| `backend/app/core/` | Configuración, autenticación (JWT + Argon2), filtro obligatorio por `hotel_id`, WebSockets con Redis Pub/Sub y adaptadores de servicios externos |
| `backend/app/workers/` | Tareas de Celery y calendario de Celery Beat (colas `ia`, `notificaciones`, `default`) |
| `backend/migrations/` | Migraciones de Alembic |
| `ml/` | Exploración, entrenamiento y evaluación de modelos |
| `infra/` | `docker-compose.yml`, `Caddyfile`, script de respaldos y variables de ejemplo |
| `docs/` | Protocolo, documentos técnicos, presentaciones y planeación |

## Desarrollo local

Requisitos: Docker Desktop, Node 22+ y, opcional, Python 3.12.

```bash
./scripts/setup.sh                  # primer arranque: .env, Docker, migraciones, usuario demo
cd frontend && npm run dev          # PWA en http://localhost:5173
./scripts/test-backend.sh           # lint y pruebas del backend, como en CI
```

Usuario de demostración: `gerente@demo.mx` / `demo-omnistay`.

Cómo trabajamos, comandos del día a día y cómo agregar funciones a un módulo:
**[docs/guia-desarrollo.md](docs/guia-desarrollo.md)**.
