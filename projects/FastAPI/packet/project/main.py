#!/usr/bin/env python3
"""
Shipment Tracking API — Module 1: Routing, Parameters & CRUD.

This module implements the foundational FastAPI application for the
"Introduction to FastAPI and Backend Development" course. It demonstrates:

- FastAPI application creation and basic routing
- Static and dynamic path parameters with correct route ordering
- Query parameters and proper HTTP error handling with HTTPException
- Request body handling combined with query and path parameters
- Path() and Query() helpers for validation, metadata, and defaults
- In-memory data storage (replaced by a database in later modules)
- CRUD operations: Create, Read, Update (full/partial), Delete
- Interactive API documentation via Scalar (hidden from OpenAPI schema)

Run with: `uv run fastapi dev main.py`
"""

from typing import Any

from fastapi import FastAPI, HTTPException, Path, Query, status
from fastapi.responses import HTMLResponse
from scalar_fastapi import get_scalar_api_reference

app = FastAPI(title="Shipment Tracking API")


shipments: dict[int, dict[str, Any]] = {
    12701: {"weight": 0.6, "content": "glassware", "status": "placed"},
    12702: {"weight": 2.3, "content": "books", "status": "shipped"},
    12703: {"weight": 1.1, "content": "electronics", "status": "delivered"},
    12704: {"weight": 3.5, "content": "furniture", "status": "in transit"},
    12705: {"weight": 0.9, "content": "clothing", "status": "returned"},
    12706: {"weight": 4.0, "content": "appliances", "status": "processing"},
    12707: {"weight": 1.8, "content": "toys", "status": "placed"},
}


@app.get("/", include_in_schema=False)
def home_page() -> dict[str, str]:
    """Health check endpoint.

    Returns:
        A simple status indicator for load balancers and monitoring.
    """
    return {"status": "healthy"}


@app.get("/shipment/latest")
def get_latest_shipment() -> dict[str, Any]:
    """Return the most recently created shipment.

    The shipment with the highest numeric id is treated as the latest.

    Returns:
        The latest shipment with its id included.
    """
    latest_id = max(shipments.keys())
    return {"id": latest_id, **shipments[latest_id]}


@app.get("/shipment/{id}")
def get_shipment(id: int) -> dict[str, Any]:
    """Return a single shipment by its id.

    Args:
        id: The integer id of the shipment to retrieve.

    Returns:
        The shipment with its id included, or an error dict if not found.

    Note:
        At this stage in the course, a plain error dict is returned
        instead of raising HTTPException. The query-parameter version
        introduces proper HTTPException usage.
    """
    if id not in shipments:
        return {"detail": "Given id doesn't exist!"}
    return {"id": id, **shipments[id]}


@app.get("/shipments")
def get_shipment_query_parameter(id: int) -> dict[str, Any]:
    """Return a shipment using an ``id`` query parameter.

    Unlike ``/shipment/{id}``, the id is supplied as a query parameter,
    for example ``/shipments?id=12701``. This version demonstrates
    proper error handling with ``HTTPException``.

    Args:
        id: The shipment id from the query string.

    Returns:
        The shipment details.

    Raises:
        HTTPException: 404 Not Found if the id does not exist.
    """
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )
    return shipments[id]


@app.post("/shipment")
def submit_shipment(
    req_body: dict[str, Any],
    initial_status: str = "placed",
) -> dict[str, int]:
    """Create a new shipment from a JSON request body.

    The shipment details are read from the JSON request body, while the
    optional ``initial_status`` is read from the URL query string, for
    example ``/shipment?initial_status=processing``.

    Args:
        req_body: JSON body containing "content" (str) and "weight" (float).
        initial_status: Optional query parameter, defaults to "placed".

    Returns:
        Dict with the assigned shipment id.

    Raises:
        HTTPException: 400 Bad Request if content or weight is missing.
        HTTPException: 406 Not Acceptable if weight exceeds 25 kg.
    """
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


@app.post("/shipment/{id}")
def create_shipment_with_id(
    id: int,
    req_body: dict[str, Any],
    overwrite: bool = False,
) -> dict[str, Any]:
    """Create a shipment with a client-specified id.

    Combines all three parameter locations: ``id`` from the path,
    ``overwrite`` from the query string, and shipment details from the
    JSON request body (e.g. ``POST /shipment/12708?overwrite=true``).

    Args:
        id: Shipment id from the path.
        req_body: JSON body with "content" and "weight".
        overwrite: Query parameter; if true, replaces existing id.

    Returns:
        The created/updated shipment with its id.

    Raises:
        HTTPException: 409 Conflict if id exists and overwrite=False.
        HTTPException: 400 Bad Request if content/weight missing.
        HTTPException: 406 Not Acceptable if weight > 25.
    """
    if id in shipments and not overwrite:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Shipment id already exists. Pass 'overwrite=true' to " "replace it."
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


@app.get("/shipment/{id}/details")
def get_shipment_details(
    id: int = Path(
        ...,
        title="Shipment ID",
        description="Numeric id of the shipment to inspect.",
        ge=1,
    ),
    include_weight: bool = Query(
        False,
        description="Include the shipment weight in the response.",
    ),
) -> dict[str, Any]:
    """Return shipment details with an optional weight field.

    ``Path()`` documents and validates the path parameter, while ``Query()``
    gives the query parameter a default value and its own validation.

    Args:
        id: Shipment id from the path. ``Path(...)`` keeps it required
            (path parameters cannot have a real default) and adds
            validation metadata (ge=1).
        include_weight: Whether to include the weight field. ``Query(False)``
            makes it optional and defaults to ``False``.

    Returns:
        A dictionary with the shipment id, content, and status. The weight
        is included only when ``include_weight`` is ``True``.

    Raises:
        HTTPException: 404 Not Found if no shipment exists for ``id``.
    """
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    shipment = shipments[id]
    details: dict[str, Any] = {
        "id": id,
        "content": shipment["content"],
        "status": shipment["status"],
    }
    if include_weight:
        details["weight"] = shipment["weight"]

    return details


@app.get("/shipments/filter")
def filter_shipments(
    status_filter: str | None = Query(
        None,
        alias="status",
        description="Only return shipments with this status.",
    ),
    min_weight: float = Query(
        0.0,
        ge=0,
        description="Minimum weight in kg.",
    ),
    max_weight: float = Query(
        25.0,
        le=25,
        description="Maximum weight in kg.",
    ),
    limit: int = Query(
        10,
        ge=1,
        le=100,
        description="Maximum number of shipments to return.",
    ),
) -> list[dict[str, Any]]:
    """Filter shipments using optional query parameters.

    Every parameter is optional because each ``Query()`` call supplies a
    default. Calling the route without a query string returns up to ``limit``
    shipments, e.g. ``/shipments/filter?status=placed&limit=3``.

    Args:
        status_filter: Optional status to match, exposed as ``?status=`` via
            the ``alias`` option.
        min_weight: Lower weight bound in kg. Defaults to ``0.0``.
        max_weight: Upper weight bound in kg. Defaults to ``25.0``.
        limit: Maximum number of results. Defaults to ``10``.

    Returns:
        A list of matching shipments, each including its id.
    """
    matches = [
        {"id": shipment_id, **shipment}
        for shipment_id, shipment in shipments.items()
        if min_weight <= shipment["weight"] <= max_weight
        and (status_filter is None or shipment["status"] == status_filter)
    ]
    return matches[:limit]


@app.put("/shipment")
def shipment_update(
    id: int,
    content: str,
    weight: float,
    shipment_status: str = Query(..., alias="status"),
) -> dict[str, Any]:
    """Replace a shipment entirely (PUT = full replacement).

    The client must provide all fields. Missing fields are not preserved.

    Args:
        id: Shipment id (query parameter).
        content: New content.
        weight: New weight.
        shipment_status: New status.

    Returns:
        The replaced shipment record.

    Raises:
        HTTPException: 404 Not Found if id does not exist.
    """
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    if weight > 25:
        raise HTTPException(
            status_code=status.HTTP_406_NOT_ACCEPTABLE,
            detail="Maximum weight limit is 25 kgs",
        )

    shipments[id] = {
        "content": content,
        "weight": weight,
        "status": shipment_status,
    }
    return {"id": id, **shipments[id]}


@app.patch("/shipment")
def patch_shipment(
    id: int,
    content: str | None = None,
    weight: float | None = None,
    shipment_status: str | None = Query(None, alias="status"),
) -> dict[str, Any]:
    """Partially update a shipment (PATCH = partial update).

    Only the provided fields are updated; others remain unchanged.

    Args:
        id: Shipment id (required, query parameter).
        content: Optional new content.
        weight: Optional new weight.
        shipment_status: Optional new status.

    Returns:
        The updated shipment record.

    Raises:
        HTTPException: 404 Not Found if id does not exist.
        HTTPException: 406 Not Acceptable if weight > 25.
    """
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    if weight is not None and weight > 25:
        raise HTTPException(
            status_code=status.HTTP_406_NOT_ACCEPTABLE,
            detail="Maximum weight limit is 25 kgs",
        )

    if content is not None:
        shipments[id]["content"] = content
    if weight is not None:
        shipments[id]["weight"] = weight
    if shipment_status is not None:
        shipments[id]["status"] = shipment_status

    return {"id": id, **shipments[id]}


@app.delete("/shipment")
def delete_shipment(id: int) -> dict[str, str]:
    """Delete a shipment by id.

    Args:
        id: Shipment id (query parameter).

    Returns:
        A confirmation message.

    Raises:
        HTTPException: 404 Not Found if id does not exist.
    """
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    shipments.pop(id)
    return {"detail": f"Shipment with id #{id} is deleted!"}


@app.get("/scalar", include_in_schema=False)
def get_scalar_docs() -> HTMLResponse:
    """Serve the interactive Scalar API reference.

    The route is hidden from the OpenAPI schema with
    ``include_in_schema=False``, so the documentation page does not
    document itself.

    Returns:
        An HTML response containing the Scalar API reference.
    """
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Scalar API",
    )
