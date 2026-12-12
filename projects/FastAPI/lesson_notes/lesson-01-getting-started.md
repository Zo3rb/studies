# FastAPI from Zero — Lesson 01

## Getting Started: Web App + REST API

**Follow-along:** [Corey Schafer, Part 1](https://www.youtube.com/watch?v=7AMjmCTumuo)  
**Official docs checked:** 2026-12-11  
**Your code:** build it yourself in the instructor-follow-along project. This guide mirrors the instructor's code snippets lesson by lesson, so you can copy each step instead of only watching.

> **Command convention:** run these in a terminal. Lines beginning with `$` are commands; don't type the `$`. Keep the development server running in its terminal, and use a second terminal for other commands. The examples assume the project folder is named `example` and the entry point is `main.py`.

---

## Before the video: FastAPI in one minute

FastAPI is a **Python web framework** for building APIs. An API is a way for programs to communicate: a browser app, mobile app, or another service sends an HTTP request, and your server returns a response.

FastAPI uses standard Python type hints and works with **Starlette** for web/ASGI behavior and **Pydantic** for data validation. It can generate an **OpenAPI** description of your API and interactive documentation from your code. These are the framework’s building blocks; you’ll meet them gradually rather than needing to master them before this first video.

### The feature map

| FastAPI feature           | In everyday words                                               | You’ll meet it in |
| ------------------------- | --------------------------------------------------------------- | ----------------- |
| Path operations           | Connect an HTTP method and URL to a Python function             | This lesson       |
| Automatic API docs        | A browsable, testable map of your API                           | This lesson       |
| Type hints and validation | Describe expected input and get useful checks/errors            | Later lessons     |
| Dependency injection      | Reuse services such as database sessions or current-user checks | Later lessons     |
| Security helpers          | Build common authentication flows on standard protocols         | Later lessons     |
| Async support             | Write asynchronous request handlers when useful                 | Later lessons     |
| Testing support           | Exercise API behavior with a test client                        | Later lessons     |

FastAPI’s docs highlight these features alongside OpenAPI and JSON Schema support. For today, keep just this mental model: **you write Python functions; FastAPI connects them to HTTP and helps describe the API.**

```mermaid
flowchart LR
    client[Browser / frontend / service] -->|HTTP request| app[FastAPI application]
    app --> route[Matching path operation]
    route -->|Python return value| response[HTTP response]
    response -->|JSON or HTML| client
    app -. describes API with .-> schema[OpenAPI schema]
    schema --> docs[Interactive docs]
```

---

## What you are building in this video

The playlist eventually grows into a blog-style web application. This first installment deliberately starts from an empty app and creates a tiny slice: a home page, a JSON endpoint with sample posts, API docs, and a basic HTML response. The sample list is temporary; a database comes later.

The same FastAPI application can answer different kinds of requests:

```mermaid
flowchart TD
    request[Incoming request] --> decision{Which route?}
    decision -->|GET /api/posts| api[Return post data as JSON]
    decision -->|GET / or /posts| page[Return an HTML page]
    api --> consumer[Frontend or another program]
    page --> person[Person's browser]
```

This is why the lesson title says **Web App + REST API**: JSON endpoints are useful to software clients; HTML pages are directly rendered by browsers. Later, templates replace hand-written HTML strings.

---

## Learn it in the same order as the video

### 1. Start with a clean project

Corey creates a project, installs FastAPI with its standard extras, and opens a Python entry-point file. He uses `uv`; the same concepts work with other Python environment/package tools.

**Understand:** the virtual environment keeps this project's dependencies separate. The standard extras provide the common pieces needed to run and develop the app, including the CLI/server tooling used in the lesson.

**Do it in the terminal:** if you already have an empty folder named `example`, move into it and initialize uv there. If you do not have the folder yet, create it first. Use one of these two paths, not both:

```bash
# Option A: the folder already exists and is empty
cd path/to/example
uv init --bare

# Option B: create and initialize the folder in one step
uv init --bare example
cd example
```

`--bare` creates a minimal project configuration without starter source files, so you can follow the instructor's file creation. If your folder already contains a project or a `pyproject.toml`, don't initialize over it; inspect what is there and continue in that project instead. Add the dependencies:

```bash
uv add "fastapi[standard]"
```

Now create `main.py` in this folder using your editor. Check that `pyproject.toml` lists FastAPI and that the project files are in the folder where you ran `uv init`.

**What uv creates:** `pyproject.toml` records project metadata and dependencies. The first project command creates/updates `uv.lock` and the local `.venv`; `uv run` runs tools inside that project environment, so you usually do not need to activate it manually.

**Your checkpoint:** before moving on, know which Python environment is active and how you will run commands inside it. If your editor marks `fastapi` as missing, check that it is using the project's interpreter.

### 2. Create the smallest FastAPI app

The app begins with two ideas: import `FastAPI`, then create an instance. That instance is where you register routes.

In `main.py`, follow the video and type the import and app instance. Save the file before moving on. Your minimal file should now have the same two building blocks (the instructor may use a different variable name):

```python
from fastapi import FastAPI

app = FastAPI()
```

The instructor's version of this file ends up as the final code shown in the lesson; this block is the starting point only.

Don't paste this over later code; keep adding the route functions to this file as the lesson proceeds.

```mermaid
flowchart LR
    import[Import FastAPI] --> instance[Create app instance]
    instance --> register[Register route functions]
    register --> serve[ASGI server runs the app]
```

**Vocabulary:** an **ASGI server** accepts web traffic and runs an async-capable Python web application. You do not need to understand the ASGI specification yet; just know that FastAPI is the application and the server runs it.

### 3. Add the first path operation

A **path operation** is a pairing of an HTTP method (such as `GET`) and a URL path (such as `/`). A decorator like `@app.get("/")` registers the function below it to handle matching requests.

```mermaid
flowchart LR
    req[GET /] --> match[Method GET + path /]
    match --> fn[Your Python function runs]
    fn --> result[Return value becomes response]
```

The video returns a small Python dictionary. FastAPI serializes it as JSON. In other words, the Python object is the value your function works with; JSON is the format sent over HTTP.

**Pause and predict:** if you visit the same path with a different HTTP method, should you assume this `GET` operation handles it too? Why?

**Do it:** add the decorator and function shown by the instructor below the app instance. Save `main.py`. At this stage, the file should contain the app instance plus the first route. Match the instructor's response body; the code above describes the shape, not the final project solution.

```python
@app.get("/")
def home():
    return {"message": "Hello, World"}
```

The response body you see for `GET /` is the JSON serialization of that dictionary: `{"message":"Hello, World"}`.

### 4. Run the development server and inspect the response

The video starts the app in development mode. The server prints a local address; opening that address sends a request to your running application. Development mode reloads code changes automatically.

The current FastAPI CLI uses `fastapi dev` for local development and `fastapi run` for production mode. With uv, run the command through the project environment using `uv run`. Follow the exact invocation that fits your setup and the current docs.

From the project root (the folder containing `main.py`), start the server:

```bash
uv run fastapi dev main.py
```

Leave this command running. Open the local URL printed in the terminal, usually `http://127.0.0.1:8000/`. When you change and save the file, development mode reloads the app. To stop the server, focus its terminal and press `Ctrl+C`. If the CLI cannot find the app, check that the terminal is in the project root, the file is named `main.py`, and the FastAPI instance is named `app`.

**Your checkpoint:** visit the route in a browser. Look at the response body. Is it a web page, or data in JSON format? What clues tell you?

### 5. Explore the generated docs

FastAPI builds an OpenAPI schema from the routes it knows about. By default:

| URL             | What you see                                        |
| --------------- | --------------------------------------------------- |
| `/docs`         | Swagger UI: interactive docs that can send requests |
| `/redoc`        | ReDoc: another view of the API description          |
| `/openapi.json` | The underlying machine-readable OpenAPI schema      |

```mermaid
flowchart LR
    code[Registered API routes] --> generate[FastAPI generates OpenAPI]
    generate --> file[/openapi.json/]
    file --> swagger[/docs — Swagger UI/]
    file --> redoc[/redoc — ReDoc/]
```

Swagger UI is useful while learning because you can expand an operation, execute it, and inspect the request and response without writing a separate client.

With the server still running, open `http://127.0.0.1:8000/docs`, `http://127.0.0.1:8000/redoc`, and `http://127.0.0.1:8000/openapi.json`. These pages are served by your app; the terminal running `fastapi dev` must stay open.

### 6. Add sample posts as JSON

The video adds a small in-memory list of dictionaries and a route that returns it. This teaches you that a route can return a collection and that FastAPI converts the list to a JSON array.

**Important boundary:** in-memory sample data is not persistent storage. It can disappear when the process restarts, and it is not shared safely between multiple server processes. The series introduces a real database later.

**Your checkpoint:** use `/docs` to call the posts endpoint, then compare its response with the sample data in your code.

Add the sample list and its route to `main.py` as the instructor does, save, and let the dev server reload. Return to `/docs` and execute the operation. If the route does not appear, check the decorator path and HTTP method, then refresh the docs page.

The instructor first types the sample data as an offscreen snippet, then pastes it into `main.py`. The pasted snippet is:

```python
posts: list[dict] = [
    {
        "id": 1,
        "author": "Corey Schafer",
        "title": "FastAPI is Awesome",
        "content": "This framework is really easy to use and super fast.",
        "date_posted": "April 20, 2025",
    },
    {
        "id": 2,
        "author": "Jane Doe",
        "title": "Python is Great for Web Development",
        "content": "Python is a great language for web development, and FastAPI makes it even better.",
        "date_posted": "April 21, 2025",
    },
]
```

Then the instructor adds the route that returns that list (put this after the `posts` list):

```python
@app.get("/api/posts")
def get_posts():
    return posts
```

`GET /api/posts` returns that list as a JSON array.

### 7. Return HTML for a browser page

For one route, the video returns an HTML string and declares `HTMLResponse`. The response has the `text/html` content type, so the browser renders it as a page. A Python string by itself is just text; the response class tells FastAPI what kind of response to send and document.

Raw HTML strings are only a first demonstration. They become awkward to maintain, which is why the next video introduces Jinja2 templates.

Add the HTML response import and page route shown in the video. Save the file, then visit that route directly in the browser. Compare the rendered result with its response in the browser's developer tools or by inspecting the response headers: the content type should be `text/html`.

First add the import the instructor uses (below the existing imports):

```python
from fastapi.responses import HTMLResponse
```

Then change the home route so it returns HTML instead of JSON. The instructor's version of the home route at this point is:

```python
@app.get("/", response_class=HTMLResponse)
def home():
    return f"<h1>{posts[0]['title']}</h1>"
```

The home route now renders an H1 whose text is the first post's title. `GET /` renders this page in the browser.

### 8. Reuse a page handler and tidy the API docs

The video attaches more than one URL to a page handler, then uses `include_in_schema=False` to keep those HTML-only routes out of the generated API schema.

**Key distinction:** this changes documentation visibility. It does not turn off the route, require a password, or block requests.

Apply the extra route decorator and schema option as shown, save, then check both outcomes: the alternate page URL should still load, while the HTML-only route should not be listed as an API operation in `/docs`.

The instructor's version of the home route with both aliases and the schema option is:

```python
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
@app.get("/posts", response_class=HTMLResponse, include_in_schema=False)
def home():
    return f"<h1>{posts[0]['title']}</h1>"
```

Stacking decorators means both `GET /` and `GET /posts` execute the same function. `include_in_schema=False` removes these HTML-only routes from `/docs` and `/redoc`, but the routes keep working in the browser. Only the JSON API route (`GET /api/posts`) remains listed as an API operation.

The complete `main.py` from the instructor's repo (<https://github.com/CoreyMSchafer/FastAPI-01-Getting-Started>):

```python
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()


posts: list[dict] = [
    {
        "id": 1,
        "author": "Corey Schafer",
        "title": "FastAPI is Awesome",
        "content": "This framework is really easy to use and super fast.",
        "date_posted": "April 20, 2025",
    },
    {
        "id": 2,
        "author": "Jane Doe",
        "title": "Python is Great for Web Development",
        "content": "Python is a great language for web development, and FastAPI makes it even better.",
        "date_posted": "April 21, 2025",
    },
]


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
@app.get("/posts", response_class=HTMLResponse, include_in_schema=False)
def home():
    return f"<h1>{posts[0]['title']}</h1>"


@app.get("/api/posts")
def get_posts():
    return posts
```

### Deprecation check (2026-12-12)

I checked every code snippet above against the current FastAPI docs (<https://fastapi.tiangolo.com>) and uv docs (<https://docs.astral.sh/uv>). None of the snippets is deprecated:

- `@app.get(...)`, returning a dict/list, `include_in_schema=False`, and `response_class=HTMLResponse` with `HTMLResponse` imported from `fastapi.responses` are all still the current, supported API (see [Custom Response - HTML](https://fastapi.tiangolo.com/advanced/custom-response/)).
- `uv init --bare` is still supported (creates only a `pyproject.toml`).
- `uv add "fastapi[standard]"` is still valid; the `standard` extra still provides `fastapi-cli`, `uvicorn`, and friends.
- Known FastAPI deprecations that do NOT appear in this lesson: `ORJSONResponse` and `UJSONResponse` (deprecated since FastAPI 0.131.0, use a Response Model with `response_model=` instead).

Rule for future lessons: for each note, check the instructor's code against current docs; if anything is deprecated, keep the instructor's snippet but add a note under it with the current documentation-based replacement code.

### If a command or checkpoint fails

- **`uv: command not found`:** uv is not installed or is not on your terminal's PATH. Install uv using its official installation instructions, then reopen the terminal.
- **`No pyproject.toml found`:** run `pwd` to see the current directory and `ls` to inspect it; `cd` to the folder initialized with `uv init`.
- **`Could not import module` / app not found:** confirm `main.py` is in the current project root and contains `app = FastAPI()`; run `uv run fastapi dev main.py` from there.
- **Address already in use:** another server may already be using port 8000. Stop that process with `Ctrl+C`, or start this one on another port with `uv run fastapi dev main.py --port 8001` and visit port 8001.
- **Browser cannot connect:** check that the server terminal is still running and use the exact host and port printed there.

---

## Official docs: today’s small reading list

Read only the sections that support this video; the full documentation is large and you do not need to read it all now.

1. [FastAPI Features](https://fastapi.tiangolo.com/features/) — the framework overview: OpenAPI, validation, editor support, security, dependency injection, and the roles of Starlette and Pydantic.
2. [First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/) — app instance, first path operation, local run, `/docs`, `/redoc`, and OpenAPI.
3. [FastAPI CLI](https://fastapi.tiangolo.com/fastapi-cli/) — current `dev` and `run` commands.
4. [Custom Responses: HTML](https://fastapi.tiangolo.com/advanced/custom-response/) — `HTMLResponse` and response content types.

### Video and docs cross-check

The basic concepts in the video still match the current docs. The docs provide the canonical names and explain the generated schema more fully. Use the current CLI docs if a command differs from what you remember, and remember that `include_in_schema=False` only removes a route from the OpenAPI description.

---

## Recap before your next study day

Try these from memory first; then check the relevant section above or the official docs.

1. Explain the difference between the FastAPI app and the ASGI server.
2. What two things make up a path operation?
3. Trace a request from its URL to the Python function and back to the client.
4. What does FastAPI do with a returned Python dictionary or list?
5. How are `/docs`, `/redoc`, and `/openapi.json` related?
6. What tells the browser to render a response as HTML?
7. What does `include_in_schema=False` do—and what does it not do?
8. Why is the sample post list not a database?

## Before you mark Lesson 01 complete

- [x] I started with an empty app and followed the video in order.
- [x] I can explain what each route is for without reading its code aloud.
- [x] I visited the JSON responses and exercised at least one operation in `/docs`.
- [x] I compared the HTML route with a JSON route in the browser.
- [x] I can answer the recap questions in my own words.
- [x] I wrote down one confusion or surprise to revisit.

## My recap

Write a short explanation as if you were teaching this lesson to a friend:

> _Your recap goes here._

1. Difference between the FastAPI app and the ASGI server
   Comprehensive: The FastAPI() instance is a pure ASGI callable — it's a Python object that defines your routes, middleware, dependencies, and validation rules, but it does no networking. It only knows how to take an ASGI "scope/receive/send" triple and produce a response. The ASGI server (uvicorn, hypercorn, daphne, or Gunicorn with a Uvicorn worker) is the process that binds to a socket, parses raw HTTP/TLS bytes, manages the event loop, handles concurrency, and calls your app object once per request. In short: app = what to answer; server = how to receive and transmit. You can swap servers without changing your app, and you can test your app without any server at all (via TestClient, which calls the ASGI interface directly).

   Brief: The FastAPI app defines routes/validation/logic and speaks ASGI; the ASGI server (uvicorn) owns the socket, HTTP parsing, and event loop and invokes your app per request.

2. What two things make up a path operation
   Comprehensive: A path operation is the pairing of (1) a path (the URL rule, e.g. /items/{item_id}) plus its HTTP method (the "operation," e.g. GET), and (2) the path operation function — the Python function decorated with @app.get(...), @app.post(...), etc., which contains the logic and whose signature (type hints, parameters) drives validation and docs. Equivalently: the route declaration (method + path + decorator) and the function it points to. FastAPI matches an incoming (method, path) pair to exactly one such combination.

   Brief: A path (with its HTTP method) and the decorated function that handles it.

3. Trace a request from URL to Python function and back
   Comprehensive:

   Client sends e.g. GET /items/5?q=foo → the ASGI server (uvicorn) accepts the TCP connection and parses the raw HTTP into an ASGI scope.
   Uvicorn calls the FastAPI app (the ASGI callable) with the scope, a receive channel (request body stream) and a send channel (for the response).
   FastAPI runs its middleware stack (CORS, etc.), then the router matches the (method, path) to a route. The path parameter item_id is extracted from /items/5.
   FastAPI resolves dependencies (Depends(...)) and validates/coerces path, query, header, cookie, and body values using the function's type hints (Pydantic). On failure it short-circuits with a 422.
   The path operation function is called with the validated arguments — e.g. read_item(item_id=5, q="foo").
   The return value (dict/list/Pydantic model/Response) is serialized to JSON (or passed through if it's already a Response), wrapped in an HTTP response with status code and headers.
   FastAPI calls send(...) back to the ASGI server, which writes the bytes to the socket; the client receives the HTTP response.
   Brief: Client → uvicorn parses HTTP → calls FastAPI app → middleware → router matches method+path → dependency resolution & validation via type hints → path operation function runs → return value serialized to a Response → send() to uvicorn → bytes to client.

4. What FastAPI does with a returned dict or list
   Comprehensive: When a path operation returns a dict or list, FastAPI treats it as data to be serialized to JSON. It runs it through jsonable_encoder (converting datetimes, UUIDs, Pydantic models, etc. into JSON-compatible types), sets Content-Type: application/json, and uses the JSONResponse class. If you declared a response_model (or a return type annotation), FastAPI first validates and filters the value through that model — dropping extra keys and coercing types. If you return an actual Response object instead, FastAPI passes it through untouched (no serialization, no response_model validation).

   Brief: It JSON-encodes the value (via jsonable_encoder), optionally validates/filters it against response_model, and returns a JSONResponse with Content-Type: application/json.

5. How /docs, /redoc, and /openapi.json relate
   Comprehensive: /openapi.json is the source of truth: FastAPI generates an OpenAPI 3 schema describing every route, its parameters, request bodies, response models, and status codes (from your type hints and decorators). /docs is Swagger UI — a JavaScript app that fetches /openapi.json and renders interactive "Try it out" documentation. /redoc is ReDoc — a different JS app that fetches the same /openapi.json and renders cleaner, read-only reference docs. So: one schema, two viewers. You can disable either viewer (docs_url=None, redoc_url=None) or point them at a different schema URL.

   Brief: /openapi.json is the generated schema; /docs (Swagger UI) and /redoc (ReDoc) are two different UIs that both render that same schema.

6. What tells the browser to render a response as HTML
   Comprehensive: The Content-Type response header — specifically Content-Type: text/html (usually text/html; charset=utf-8). The browser's rendering mode is driven by this MIME type, not by the URL extension or the body's contents. In FastAPI you produce it either by returning HTMLResponse(content=...) (which sets the header for you) or by setting response_class=HTMLResponse on the route decorator. Returning a plain str from a path operation yields text/plain, and a dict/list yields application/json — neither renders as HTML.

   Brief: The Content-Type: text/html response header (e.g., via HTMLResponse or response_class=HTMLResponse).

7. What include_in_schema=False does — and doesn't
   Comprehensive: It excludes the route from the generated OpenAPI schema (/openapi.json), which means it won't appear in /docs or /redoc. That's all it does. It does not disable the route — the endpoint still works and is still reachable at its URL. It does not add authentication, authorization, or any security. It does not hide the route from someone reading your source code or probing URLs. It does not affect validation, middleware, or dependencies. It's purely a documentation/visibility toggle, useful for internal endpoints, legacy routes, or noisy utilities you don't want cluttering your public API docs.

   Brief: It hides the route from the OpenAPI schema and thus from /docs and /redoc — but the route still works, is still reachable, and gets no security. Documentation visibility only.

8. Why the sample post list is not a database
   Comprehensive: A Python list (e.g., posts = [...] at module level) lives in the process's memory. That has several consequences: (1) It's not persistent — every restart of uvicorn (including each --reload triggered by saving a file) resets it to its initial state, so created/edited/deleted posts vanish. (2) It's not shared across processes — if you run multiple workers (--workers 4), each worker has its own copy, so a POST handled by worker 1 is invisible to worker 2, producing inconsistent reads. (3) It has no concurrency control — no transactions, locking, or isolation; simultaneous requests mutate shared state unsafely. (4) It has no query engine — no indexing, filtering, pagination, or joins beyond hand-written Python. (5) It has no durability, backup, or access control. A real database (Postgres, SQLite, etc.) provides persistence, cross-process sharing, ACID transactions, indexing, and concurrent-access guarantees. The list is fine as a teaching placeholder, but it's storage in the loosest sense — not a database.

   Brief: It's just in-memory process state: wiped on restart, not shared across workers, no transactions or concurrency safety, no indexing or persistence — a teaching placeholder, not durable shared storage.
