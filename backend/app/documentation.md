# Documentación del paquete `app`

API FastAPI para emparejar solicitudes de préstamo con políticas de prestamistas (underwriting / matching). Este documento describe cada módulo bajo `backend/app/` y su propósito.

---

## `main.py` — Punto de entrada

- Instancia **FastAPI** y metadatos (título, versión).
- **CORS** hacia el frontend en `http://localhost:5173` y `http://127.0.0.1:5173`.
- Evento **startup**: crea tablas con SQLAlchemy (`Base.metadata.create_all`) y ejecuta el seed de prestamistas (`seed_lenders`).
- Endpoint **`GET /health`** para comprobar que el servicio responde.
- Registra los routers: `applications`, `lenders`, `underwriting`.

---

## `core/` — Infraestructura compartida

| Archivo        | Propósito |
|----------------|-----------|
| `config.py`    | Carga variables de entorno (`.env`) mediante `python-dotenv`. Expone `Settings` con `DATABASE_URL` para la conexión a la base de datos. |
| `database.py`  | Motor SQLAlchemy (`create_engine`), fábrica de sesiones `SessionLocal`, `Base` declarativo y `get_db()` (dependencia FastAPI que abre y cierra una sesión por petición). |

---

## `models/` — Modelos ORM (SQLAlchemy)

Representan tablas en PostgreSQL; son la capa de persistencia.

| Archivo            | Modelo            | Propósito |
|--------------------|-------------------|-----------|
| `lender.py`        | `LenderPolicy`    | Política de un programa de un prestamista: FICO mínimo, PayNet, años en negocio, montos mín/máx, edad máxima del equipo, listas JSON de estados/industrias/tipos de equipo permitidos o excluidos, y `extra_rules` opcional. |
| `application.py` | `LoanApplication` | Solicitud de préstamo: datos del negocio, industria, estado, ingresos, garante (FICO, bancarrota, gravamen), crédito comercial (PayNet, trade lines), monto/plazo y datos del equipo. |
| `match_result.py`  | `MatchResult`     | Resultado de evaluar una solicitud contra una política: elegibilidad, `fit_score`, razones y detalle por criterio (`criteria_results` en JSON). |
| `__init__.py`      | —                 | Reexporta los modelos para que `import app.models` registre las tablas en metadata. |

---

## `schemas/` — Contratos API (Pydantic)

Validación y serialización de entrada/salida HTTP; no definen tablas, sino DTOs.

| Archivo           | Esquemas principales | Propósito |
|-------------------|----------------------|-----------|
| `application.py`  | `ApplicationCreate`, `ApplicationResponse` | Crear solicitudes (POST) y devolver solicitudes con `id`. |
| `lender.py`       | `LenderPolicyCreate`, `LenderPolicyUpdate`, `LenderPolicyResponse` | Crear, actualizar y listar políticas de prestamistas. |
| `match_result.py` | `MatchResultResponse`, `CriterionResult` | Respuestas del underwriting y estructura de cada criterio evaluado. |
| `__init__.py`     | —                    | Marca el directorio como paquete Python. |

---

## `routes/` — Endpoints HTTP

| Archivo             | Prefijo / tags        | Endpoints (resumen) |
|---------------------|----------------------|----------------------|
| `applications.py` | `/applications`      | `POST ""` crear, `GET ""` listar, `GET "/{application_id}"` obtener una solicitud. |
| `lenders.py`      | `/lenders`             | `POST ""` crear política, `GET ""` listar, `GET "/{policy_id}"` obtener, `PUT "/{policy_id}"` actualizar. |
| `underwriting.py` | `/underwriting`      | `POST "/run/{application_id}"` ejecutar matching (borra resultados previos de esa solicitud, evalúa todas las políticas, persiste `MatchResult`, devuelve lista ordenada por `fit_score`). `GET "/applications/{application_id}/results"` leer resultados guardados. |

---

## `services/` — Lógica de negocio

| Archivo              | Propósito |
|----------------------|-----------|
| `matching_engine.py` | `evaluate_policy(application, policy)`: compara la solicitud con los criterios configurados en la política (FICO, PayNet, años en negocio, montos, estados excluidos/permitidos, industrias excluidas, tipos de equipo permitidos, edad del equipo, etc.). Construye `criteria_results`, lista de razones de rechazo, bandera `eligible` (todos los criterios evaluados pasan) y `fit_score` como porcentaje de checks superados. |
| `seed_lenders.py`    | En el arranque, si la tabla de políticas está vacía, lee `backend/data/normalized_policies.json` e inserta registros `LenderPolicy`. |

---

## `tests/` — Pruebas

| Archivo                    | Propósito |
|----------------------------|-----------|
| `test_matching_engine.py`  | Pruebas del motor de matching (`evaluate_policy` y comportamiento esperado). |

---

## Flujo resumido

1. **Startup**: migración implícita con `create_all`, seed de políticas si hace falta.
2. **Datos**: se crean solicitudes (`/applications`) y políticas (`/lenders` o vía seed).
3. **Underwriting**: `POST /underwriting/run/{application_id}` usa `evaluate_policy` por cada política, guarda `MatchResult` y devuelve el ranking por `fit_score`.

---

## Dependencias entre capas

```
main.py
  → core (config, database)
  → routes → schemas + models + services
  → services → models (solo tipos / uso en lógica)
```

Los **routes** no deberían contener reglas de negocio pesadas; la evaluación vive en **`matching_engine`**.
