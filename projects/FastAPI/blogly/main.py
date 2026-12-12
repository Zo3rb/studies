from fastapi import FastAPI

app = FastAPI()


posts: list[dict] = [
    {
        "id": 1,
        "author": "Alice Johnson",
        "title": "Getting Started with FastAPI",
        "content": (
            "FastAPI is a modern, fast web framework for building APIs with Python "
            "based on standard Python type hints. In this post, we explore how to "
            "set up your first FastAPI application."
        ),
        "date_posted": "January 15, 2024",
    },
    {
        "id": 2,
        "author": "Bob Smith",
        "title": "Understanding Python Type Hints",
        "content": (
            "Type hints help catch bugs early and improve code readability. "
            "This post covers built-in types, generics, TypedDict, and how to use "
            "them effectively in production code."
        ),
        "date_posted": "February 3, 2024",
    },
    {
        "id": 3,
        "author": "Carol Martinez",
        "title": "Async/Await in Python Explained",
        "content": (
            "Asynchronous programming can boost performance for I/O-bound tasks. "
            "We walk through coroutines, the event loop, and practical patterns "
            "using asyncio."
        ),
        "date_posted": "March 21, 2024",
    },
    {
        "id": 4,
        "author": "David Lee",
        "title": "Building REST APIs with Pydantic",
        "content": (
            "Pydantic models make data validation simple and reliable. Learn how "
            "to define schemas, validate input, and serialize output for your "
            "FastAPI endpoints."
        ),
        "date_posted": "April 10, 2024",
    },
    {
        "id": 5,
        "author": "Eve Nakamura",
        "title": "Testing FastAPI Applications",
        "content": (
            "From unit tests to integration tests, discover how to write robust "
            "tests using pytest and TestClient, including mocking dependencies "
            "and testing authentication flows."
        ),
        "date_posted": "May 5, 2024",
    },
]


@app.get("/")
def home_page():
    return {"status": "ok", "data": posts}
