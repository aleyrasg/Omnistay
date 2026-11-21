# omnistay-db

Modelos SQLAlchemy, migraciones y políticas de seguridad de la base de datos.

- `base.py`: `Base`, `TenantMixin` (`hotel_id`) y `TimestampMixin`.
- `session.py`: `tenant_session(hotel_id)` fija `app.hotel_id` para que las políticas RLS filtren por hotel.
- `migrations/`: migraciones Alembic (`make migrate`).

Plantilla de política RLS para cada tabla con `hotel_id`:

```sql
ALTER TABLE <tabla> ENABLE ROW LEVEL SECURITY;
ALTER TABLE <tabla> FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON <tabla>
  USING (hotel_id = current_setting('app.hotel_id')::uuid);
```

La tabla central para la Inteligencia de insumos es `inventory_movements`: cada consumo
(receta vendida, kit de reposición, lavandería, almacén, refacciones) es un movimiento.
