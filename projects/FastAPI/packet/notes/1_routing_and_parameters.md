# 🚀 FastAPI Routing & Parameters — Module Recap

> **Course:** _Introduction to FastAPI and Backend Development Fundamentals_
>
> **Modules covered:** 3 · Path Parameters — 4 · Query Parameters (+ a first taste of POST & request bodies)
>
> **Project:** `projects/FastAPI/packet/project/main.py`
>
> **Goal of this note:** a single place to re-read before starting the **CRUD Operations** module.

---

## 🧭 TL;DR

| Concept              | One-liner                                                                                         |
| -------------------- | ------------------------------------------------------------------------------------------------- |
| **Path parameter**   | Part of the URL _path_ — `/shipment/12701` → `id = 12701`                                         |
| **Query parameter**  | After the `?` — `/shipments?id=12701` → `id = 12701`                                              |
| **Request body**     | JSON payload sent with `POST`/`PUT`/`PATCH`                                                       |
| **Detection rule**   | Name is in the path → path param · type is `dict`/Pydantic model → body · everything else → query |
| **Missing record**   | Raise `HTTPException(404)` — not `return {"detail": ...}`                                         |
| **Defaults**         | Path params are **always required**; query params are optional when given a default               |
| **Path() / Query()** | Helpers that add validation, metadata, and aliases                                                |
| **Route order**      | Static routes (`/shipment/latest`) **before** dynamic (`/shipment/{id}`)                          |

---

## 🗺️ Where we are in the course

```mermaid
flowchart LR
    M2["2 · Getting Started<br/>first app, docs"] --> M3["3 · Path Parameters<br/>dynamic routes, ordering"]
    M3 --> M4["4 · Query Parameters<br/>filters, HTTPException, POST/body"]
    M4 --> M5["5 · CRUD Operations<br/>PUT · PATCH · DELETE ⬅️ next"]
    M5 --> M6["6 · Pydantic Models"]
    M6 --> M7["7 · SQL Database"]

    classDef now fill:#2563eb,stroke:#1e40af,color:#fff
    classDef next fill:#f59e0b,stroke:#b45309,color:#fff
    class M4 now
    class M5 next
```

---

## 🌐 1 · The life of a request

Every endpoint is just a function that FastAPI wraps for you. The framework reads the
incoming HTTP request, **binds each function parameter** to the right place (path, query,
or body), runs the function, then serialises the return value to JSON.

```mermaid
flowchart LR
    A["🌍 Client<br/>POST /shipment/12708?overwrite=true"] --> B["FastAPI Router"]
    B --> C["Path: id = 12708"]
    B --> D["Query: overwrite = true"]
    B --> E["Body: content, weight"]
    C --> F["🐍 Route handler<br/>create_shipment_with_id(...)"]
    D --> F
    E --> F
    F --> G["📦 JSON Response<br/>200 OK"]
```

That single flow is the whole module. The rest is _where_ each parameter comes from.

---

## 🛣️ 2 · Path parameters

```python
@app.get("/shipment/{id}")
@log_route
def get_shipment(id: int) -> dict[str, Any]:
    """Return a single shipment by its id."""
    if id not in shipments:
        return {"detail": "Given id doesn't exist!"}

    return {"id": id, **shipments[id]}
```

- `{id}` in the route **names** the parameter.
- The `id: int` type hint tells FastAPI to **convert and validate** it — `/shipment/abc`
  returns `422 Unprocessable Entity` automatically.

### ⚠️ Route ordering matters

FastAPI checks routes **top to bottom**. A dynamic route can swallow a static one.

```mermaid
flowchart TD
    R["GET /shipment/latest"] --> C1{"/shipment/latest<br/>declared first?"}
    C1 -- "✅ Yes" --> OK["get_latest_shipment()"]
    C1 -- "❌ No" --> BAD["/shipment/{id} matches<br/>id = 'latest' → 422"]

    classDef good fill:#16a34a,stroke:#15803d,color:#fff
    classDef bad fill:#dc2626,stroke:#b91c1c,color:#fff
    class OK good
    class BAD bad
```

```python
# ✅ Declare the static route BEFORE the dynamic one.
@app.get("/shipment/latest")   # matches first
@log_route
def get_latest_shipment() -> dict[str, Any]:
    latest_id = max(shipments.keys())
    return {"id": latest_id, **shipments[latest_id]}


@app.get("/shipment/{id}")     # matches only if the line above didn't
@log_route
def get_shipment(id: int) -> dict[str, Any]:
    ...
```

> **🧠 Remember:** _static before dynamic._ The same rule applies to any pair like
> `/users/me` vs `/users/{id}`.

---

## 🔎 3 · Query parameters

Anything in a route handler that is **not** in the path and is a simple type (`int`, `str`,
`bool`, `float`, …) becomes a **query parameter**.

```python
# GET /shipments?id=12701
@app.get("/shipments")
@log_route
def get_shipment_query_parameter(id: int) -> dict[str, Any]:
    """Return a shipment using an ``id`` query parameter."""
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    return shipments[id]
```

| URL                       | Result                                          |
| ------------------------- | ----------------------------------------------- |
| `GET /shipments?id=12701` | `200` + shipment details                        |
| `GET /shipments?id=99999` | `404` + `{"detail": "Given id doesn't exist!"}` |
| `GET /shipments`          | `422` — `id` is required                        |

### 💥 HTTPException — fail loudly, fail correctly

Early in the course we returned an error dictionary:

```python
# 🚫 Don't do this for real errors
return {"detail": "Given id doesn't exist!"}
```

The proper way is to raise, so the **status code** is correct too:

```python
# ✅ Do this
raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Given id doesn't exist!",
)
```

```mermaid
sequenceDiagram
    participant C as Client
    participant F as FastAPI
    participant H as Handler
    C->>F: GET /shipments?id=99999
    F->>H: get_shipment_query_parameter(id=99999)
    H-->>F: raise HTTPException(404)
    F-->>C: 404 Not Found<br/>{"detail": "Given id doesn't exist!"}
```

### 📮 Status codes we've used

| Code                       | Constant                         | When                                                  |
| -------------------------- | -------------------------------- | ----------------------------------------------------- |
| `200 OK`                   | —                                | Successful `GET` / `POST`                             |
| `400 Bad Request`          | `status.HTTP_400_BAD_REQUEST`    | Bad client input (e.g. missing body field)            |
| `404 Not Found`            | `status.HTTP_404_NOT_FOUND`      | Record doesn't exist                                  |
| `406 Not Acceptable`       | `status.HTTP_406_NOT_ACCEPTABLE` | Business rule violated (weight > 25 kg)               |
| `409 Conflict`             | `status.HTTP_409_CONFLICT`       | Duplicate id / resource already exists                |
| `422 Unprocessable Entity` | _(automatic)_                    | FastAPI validation failed (wrong type, missing param) |

> **💡 Tip:** Use the `status.HTTP_*` constants instead of raw numbers — they're readable
> and autocompleted by your editor.

### 🐛 The `if not id` trap

The earlier draft had:

```python
if not id:                       # ❌ dead code for a required int
    raise HTTPException(400, "No ID provided.")
```

- `id` is a **required** `int`, so FastAPI already rejects a missing `id` with `422`.
- `not id` is also `True` for `id = 0`, which is a legitimate (if absent) id.

**Lesson:** let validation handle missing/typed values; use `HTTPException` for _domain_ rules.

### 🎯 Defaults — path vs query

Only **query parameters** can be optional. A path parameter is always required, so
FastAPI does not allow a real default for it.

| | Path parameter | Query parameter |
| --- | --- | --- |
| Optional? | ❌ never | ✅ with a default |
| Required marker | `Path(...)` (or a bare `id: int`) | no default → required; default → optional |
| A real default | ❌ `Path(5)` → `AssertionError` | ✅ `Query(10)` or `= 10` |

```python
# ✅ Query param with a default → optional
@app.get("/shipments/filter")
def filter_shipments(limit: int = 10): ...

# ✅ Query param without a default → required
@app.get("/shipments")
def get_shipment(id: int): ...

# ❌ Path param with a real default → FastAPI raises AssertionError
@app.get("/shipment/{id}")
def bad(id: int = Path(5)): ...

# ✅ Path param stays required; Path(...) only adds metadata/validation
@app.get("/shipment/{id}/details")
def details(id: int = Path(..., ge=1)): ...
```

```mermaid
flowchart LR
    A["Route parameter"] --> B{"Named in the path?"}
    B -- "Yes" --> C["🔒 Required<br/>default must be ..."]
    B -- "No" --> D{"Has a default?"}
    D -- "Yes" --> E["✅ Optional<br/>uses the default"]
    D -- "No" --> F["🔒 Required<br/>422 if missing"]

    classDef req fill:#dc2626,stroke:#b91c1c,color:#fff
    classDef opt fill:#16a34a,stroke:#15803d,color:#fff
    class C,F req
    class E opt
```

> **⚠️ The `Path(...)` gotcha:** `...` is Python's `Ellipsis`. In `Path(...)` it literally
> means "no default, required." Writing `Path(5)` raises
> `AssertionError: Path parameters cannot have a default value`.

### 🧰 The `Path()` and `Query()` helpers

`Path()` and `Query()` are FastAPI *parameter functions*. Use them when a bare type hint
isn't enough: validation (`ge`, `le`, `min_length`, …), OpenAPI metadata (`title`,
`description`), or an alias.

| Option | Applies to | Meaning |
| --- | --- | --- |
| `...` | `Path`, `Query` | Mark as **required** (Ellipsis) |
| `ge` / `le` | numbers | `>=` / `<=` bounds |
| `gt` / `lt` | numbers | strict `>` / `<` bounds |
| `min_length` / `max_length` | strings | length bounds |
| `alias` | `Query` | expose a different URL name |
| `title` / `description` | both | docs metadata in `/docs` |

**Project example 1 — `Path()` + `Query()` with a default:**

```python
# GET /shipment/12701/details?include_weight=true
@app.get("/shipment/{id}/details")
@log_route
def get_shipment_details(
    id: int = Path(..., ge=1, description="Shipment id"),
    include_weight: bool = Query(False, description="Include weight"),
) -> dict[str, Any]:
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    shipment = shipments[id]
    details = {
        "id": id,
        "content": shipment["content"],
        "status": shipment["status"],
    }
    if include_weight:
        details["weight"] = shipment["weight"]
    return details
```

**Project example 2 — several `Query()` params, all with defaults:**

```python
# GET /shipments/filter?status=placed&min_weight=1&max_weight=4&limit=2
@app.get("/shipments/filter")
@log_route
def filter_shipments(
    status_filter: str | None = Query(None, alias="status"),
    min_weight: float = Query(0.0, ge=0),
    max_weight: float = Query(25.0, le=25),
    limit: int = Query(10, ge=1, le=100),
) -> list[dict[str, Any]]:
    matches = [
        {"id": sid, **shipment}
        for sid, shipment in shipments.items()
        if min_weight <= shipment["weight"] <= max_weight
        and (status_filter is None or shipment["status"] == status_filter)
    ]
    return matches[:limit]
```

| Request | Result |
| --- | --- |
| `GET /shipments/filter` | all shipments (defaults applied) |
| `GET /shipments/filter?status=placed&limit=1` | first `placed` shipment |
| `GET /shipments/filter?limit=0` | `422` — `ge=1` fails |
| `GET /shipment/12701/details` | details without weight |
| `GET /shipment/12701/details?include_weight=true` | details + weight |
| `GET /shipment/0/details` | `422` — `ge=1` fails on the path |

> **💡 Plain hint vs helper:** `limit: int = 10` and
> `limit: int = Query(10, ge=1, le=100)` both work. The helper adds validation and docs
> without any code inside the function body.

---

## 📨 4 · POST & request bodies

When a parameter is typed as a `dict` (or a Pydantic model), FastAPI reads it from the
**JSON request body**.

```python
# POST /shipment?initial_status=processing
@app.post("/shipment")
@log_route
def submit_shipment(
    req_body: dict[str, Any],          # ← request body
    initial_status: str = "placed",    # ← query parameter
) -> dict[str, int]:
    """Create a new shipment from a JSON request body."""
    content = req_body.get("content")
    weight = req_body.get("weight")

    if content is None or weight is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both 'content' and 'weight' are required.",
        )

    if weight > 25:
        raise HTTPException(
            status_code=status.HTTP_406_NOT_ACCEPTABLE,
            detail="Maximum weight limit is 25 kgs",
        )

    new_id = max(shipments.keys()) + 1
    shipments[new_id] = {
        "content": content,
        "weight": weight,
        "status": initial_status,
    }

    return {"id": new_id}
```

Request:

```bash
curl -X POST "http://127.0.0.1:8000/shipment?initial_status=processing" \
  -H "Content-Type: application/json" \
  -d '{"content": "desk", "weight": 2.0}'
```

```json
{ "id": 12708 }
```

> **⚠️ Shadowing gotcha:** the query parameter is named `initial_status`, **not** `status`.
> If we named it `status`, it would shadow the imported `fastapi.status` module and
> `status.HTTP_400_BAD_REQUEST` would explode.

---

## 🎛️ 5 · Path + query + body on one route

This is the full combination — every parameter location in a single handler:

```python
# POST /shipment/12708?overwrite=true
@app.post("/shipment/{id}")
@log_route
def create_shipment_with_id(
    id: int,                          # ← path
    req_body: dict[str, Any],         # ← body
    overwrite: bool = False,          # ← query
) -> dict[str, Any]:
    """Create a shipment using an id from the path and details from the body."""
    if id in shipments and not overwrite:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Shipment id already exists. Pass 'overwrite=true' to "
                "replace it."
            ),
        )

    content = req_body.get("content")
    weight = req_body.get("weight")

    if content is None or weight is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both 'content' and 'weight' are required.",
        )

    if weight > 25:
        raise HTTPException(
            status_code=status.HTTP_406_NOT_ACCEPTABLE,
            detail="Maximum weight limit is 25 kgs",
        )

    shipments[id] = {
        "content": content,
        "weight": weight,
        "status": "placed",
    }

    return {"id": id, **shipments[id]}
```

### 🧩 How FastAPI decides where each parameter lives

```mermaid
flowchart TD
    P["Function parameter"] --> Q{"Name appears<br/>in the route path?"}
    Q -- "Yes · {id}" --> PATH["🛣️ Path parameter"]
    Q -- "No" --> R{"Type is dict<br/>or Pydantic model?"}
    R -- "Yes" --> BODY["📨 Request body"]
    R -- "No · int/str/bool" --> QUERY["🔎 Query parameter"]

    classDef path fill:#7c3aed,stroke:#5b21b6,color:#fff
    classDef body fill:#0891b2,stroke:#0e7490,color:#fff
    classDef query fill:#ca8a04,stroke:#a16207,color:#fff
    class PATH path
    class BODY body
    class QUERY query
```

### 🧾 Parameter location cheat sheet

| Where in the signature            | Example                                          | Location                      |
| --------------------------------- | ------------------------------------------------ | ----------------------------- |
| Name matches `{...}` in the route | `def f(id: int = Path(...))` on `/shipment/{id}` | **Path** (required)           |
| Type is `dict` / `BaseModel`      | `req_body: dict[str, Any]`                       | **Body**                      |
| Simple type, not in path          | `initial_status: str = "placed"`                 | **Query**                     |
| Simple type in path with metadata | `id: int = Path(..., ge=1)`                      | **Path**                      |
| `Query()` with a default          | `limit: int = Query(10, ge=1)`                   | **Query** (optional)          |
| `bool` with default               | `overwrite: bool = False`                        | **Query** (`?overwrite=true`) |

---

## 🧵 6 · The `@log_route` decorator

A small logging wrapper that shows exactly what FastAPI handed to the handler — great for
_seeing_ parameter binding in action.

```python
def log_route(func: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.info(
            "Calling route handler '%s' with args=%s kwargs=%s",
            func.__name__, args, kwargs,
        )
        result = func(*args, **kwargs)
        logger.info("Route handler '%s' returned %s", func.__name__, result)
        return result

    return wrapper
```

Usage — **order matters**:

```python
@app.post("/shipment/{id}")
@log_route                    # applied first (closest to the function)
def create_shipment_with_id(id: int, req_body: dict[str, Any], overwrite: bool = False):
    ...
```

```mermaid
flowchart LR
    A["@app.post"] --> B["@log_route"] --> C["create_shipment_with_id"]
    C --> D["wrapper() logs,<br/>then calls the real handler"]
```

Log output from a real run:

```text
Calling route handler 'create_shipment_with_id' with args=() kwargs={'id': 12799, 'overwrite': True, 'req_body': {'content': 'sofa', 'weight': 8.5}}
Route handler 'create_shipment_with_id' returned {'id': 12799, 'content': 'sofa', 'weight': 8.5, 'status': 'placed'}
```

> **💡 Why it works:** `@wraps(func)` preserves `__wrapped__`, so FastAPI's signature
> inspection still sees the original parameters and keeps binding them correctly.

---

## 📚 7 · Interactive docs

- Swagger UI (auto): `http://127.0.0.1:8000/docs`
- Scalar reference (custom): `http://127.0.0.1:8000/scalar`

```python
@app.get("/scalar", include_in_schema=False)   # hide the docs route itself
def get_scalar_docs() -> HTMLResponse:
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Scalar API",
    )
```

`include_in_schema=False` keeps `/scalar` out of the generated OpenAPI schema.

---

## 🛠️ 8 · Environment bonus: `uv` + VS Code

`uv` manages `.venv` for you — you don't activate it manually:

```bash
uv sync                              # create/update .venv from pyproject.toml + uv.lock
uv add fastapi                       # add a dependency
uv run uvicorn main:app --reload     # run inside the managed env
```

But **VS Code's Pylance** still needs to be pointed at the interpreter, or imports look
unresolved. Pin it once in `.vscode/settings.json`:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
  "python.terminal.activateEnvironment": true
}
```

> **💡 Tip:** Windows path is `.venv\\Scripts\\python.exe`. If imports still don't resolve,
> run **Developer: Reload Window** from the Command Palette.

---

## 🧠 9 · Recap cheat sheet

```python
from fastapi import FastAPI, HTTPException, Path, Query, status

app = FastAPI()

# Path parameter (always required — Path(...) only adds validation/docs)
@app.get("/shipment/{id}")
def get_one(id: int = Path(..., ge=1)): ...

# Query parameter with a default (optional)
@app.get("/shipments/filter")
def filter_shipments(limit: int = Query(10, ge=1, le=100)): ...

# Request body (+ query)
@app.post("/shipment")
def create(req_body: dict, initial_status: str = "placed"): ...

# Path + body + query
@app.post("/shipment/{id}")
def create_with_id(id: int, req_body: dict, overwrite: bool = False): ...

# Proper error
raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="...")
```

### ✅ Self-check quiz

<details>
<summary><strong>1. On <code>GET /shipment/12701</code>, where does <code>id</code> come from?</strong></summary>

The **path** — because `{id}` is part of the route template. FastAPI converts it to `int`
and returns `422` for non-numeric values.

</details>

<details>
<summary><strong>2. Why must <code>/shipment/latest</code> be declared before <code>/shipment/{id}</code>?</strong></summary>

Routes are matched top to bottom. If the dynamic route came first, `/shipment/latest`
would match it with `id="latest"`, which fails `int` validation → `422`.

</details>

<details>
<summary><strong>3. How does FastAPI know <code>req_body</code> is a body and <code>overwrite</code> is a query param?</strong></summary>

`req_body` is typed `dict[str, Any]` → body. `overwrite` is a simple `bool` not present in
the path → query. See the decision tree in §5.

</details>

<details>
<summary><strong>4. What's wrong with <code>return {"detail": "not found"}</code>?</strong></summary>

It returns `200 OK` with an error-looking payload. Clients and tooling rely on status
codes — raise `HTTPException(status_code=404, ...)` instead.

</details>

<details>
<summary><strong>5. Which decorator is applied first: <code>@app.post</code> or <code>@log_route</code>?</strong></summary>

`@log_route` (the one closest to the function) wraps the handler first, then `@app.post`
registers the wrapped function. `@app.*` must stay on top.

</details>

<details>
<summary><strong>6. Name three status codes you should raise yourself.</strong></summary>

Any of: `400` bad input, `403` forbidden, `404` not found, `406` not acceptable,
`409` conflict, `422` validation (usually automatic).

</details>

<details>
<summary><strong>7. Can a path parameter have a default value like <code>Path(5)</code>?</strong></summary>

No. Path parameters are always required; `Path(5)` raises
`AssertionError: Path parameters cannot have a default value`. `Path(...)` (Ellipsis)
marks it required and only adds metadata/validation.

</details>

<details>
<summary><strong>8. How do you make a query parameter optional, and what is its default?</strong></summary>

Give it a default: `limit: int = 10` or `limit: int = Query(10, ge=1, le=100)`.
If the client omits it, FastAPI uses that default. Without a default the query param is
required and missing it returns `422`.

</details>

---

## ⏭️ 10 · What's next — CRUD Operations

The next module turns these one-off handlers into a full REST surface:

| Method   | Route            | Purpose        | Where the id goes        |
| -------- | ---------------- | -------------- | ------------------------ |
| `GET`    | `/shipment`      | Read           | query                    |
| `POST`   | `/shipment`      | Create         | body (server assigns id) |
| `PUT`    | `/shipment`      | Replace        | query or path            |
| `PATCH`  | `/shipment`      | Partial update | query or path            |
| `DELETE` | `/shipment/{id}` | Delete         | path                     |

Preview of the `PATCH` idea (from lesson `20-patch.py`):

```python
@app.patch("/shipment")
def patch_shipment(
    id: int,                       # required
    content: str | None = None,    # optional → only update if provided
    weight: float | None = None,
    status: str | None = None,
):
    shipment = shipments[id]
    if content:
        shipment["content"] = content
    if weight:
        shipment["weight"] = weight
    if status:
        shipment["status"] = status
    shipments[id] = shipment
    return shipment
```

> **🎯 Next-session goal:** add `PUT`, `PATCH`, and `DELETE` routes to `main.py`, then
> replace the raw `dict` body with a **Pydantic model** in Module 6.

---

<p align="center">
  <strong>Happy shipping 🚚 — static before dynamic, raise your errors, and let type hints do the routing.</strong>
</p>
