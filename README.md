# OmniStay

Plataforma de gestión hotelera para PyMEs en México y LATAM. Integra la operación diaria del hotel (recepción, housekeeping, alimentos y bebidas, almacén) con un módulo de **inteligencia de insumos** que pronostica el consumo, sugiere cuándo y cuánto pedir y detecta merma. Proyecto de titulación — CETI, Ingeniería en Desarrollo de Software.

## Documentos

- [Plan de titulación y alcance](docs/plan-titulacion.md)
- [Stack tecnológico y estructura del monorepo](docs/stack-y-monorepo.md)
- [Protocolo de investigación](docs/Protocolo_OmniStay_Puntos_1-5.pdf)

## Estructura

```
apps/        web (PWA React) · api (FastAPI) · worker (Celery)
packages/    db · ml · synth · api-client
ml/          notebooks de análisis y experimentos
infra/       terraform (AWS) · loadtest (k6)
docs/        planeación, decisiones y diagramas
```

## Desarrollo local

Requisitos: Git, Docker, Node 22 y [uv](https://docs.astral.sh/uv/).

```bash
corepack enable           # activa pnpm
cp .env.example .env
make install              # dependencias de Python y TypeScript
make dev                  # PostgreSQL, Redis, API y worker
pnpm dev:web              # frontend en http://localhost:5173
make test
```

`make help` lista todos los comandos.
