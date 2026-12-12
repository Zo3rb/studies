# FastAPI from Zero — Lesson 01

## Getting Started: Web App + REST API

**Follow-along:** [Corey Schafer, Part 1](https://www.youtube.com/watch?v=7AMjmCTumuo)  
**Official docs checked:** 2026-12-11  
**Your code:** build it yourself in the instructor-follow-along project. This guide explains the ideas, gives you ordered commands, and leaves the application code for you to write along with the video.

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

### 7. Return HTML for a browser page

For one route, the video returns an HTML string and declares `HTMLResponse`. The response has the `text/html` content type, so the browser renders it as a page. A Python string by itself is just text; the response class tells FastAPI what kind of response to send and document.

Raw HTML strings are only a first demonstration. They become awkward to maintain, which is why the next video introduces Jinja2 templates.

Add the HTML response import and page route shown in the video. Save the file, then visit that route directly in the browser. Compare the rendered result with its response in the browser's developer tools or by inspecting the response headers: the content type should be `text/html`.

### 8. Reuse a page handler and tidy the API docs

The video attaches more than one URL to a page handler, then uses `include_in_schema=False` to keep those HTML-only routes out of the generated API schema.

**Key distinction:** this changes documentation visibility. It does not turn off the route, require a password, or block requests.

Apply the extra route decorator and schema option as shown, save, then check both outcomes: the alternate page URL should still load, while the HTML-only route should not be listed as an API operation in `/docs`.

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

- [ ] I started with an empty app and followed the video in order.
- [ ] I can explain what each route is for without reading its code aloud.
- [ ] I visited the JSON responses and exercised at least one operation in `/docs`.
- [ ] I compared the HTML route with a JSON route in the browser.
- [ ] I can answer the recap questions in my own words.
- [ ] I wrote down one confusion or surprise to revisit.

## My recap

Write a short explanation as if you were teaching this lesson to a friend:

> _Your recap goes here._

**Still unclear:** _Your question goes here._
