#!/usr/bin/env python3
"""
Shipment Tracking API — Modules 1-6: Routing, Parameters, CRUD & Pydantic Models.

This module builds on Modules 1-5 (routing, parameters, error handling, CRUD)
and adds Pydantic models for typed request/response validation (Module 6).

It demonstrates:

- Pydantic BaseModel for typed request/response schemas
- Pydantic Enum for constrained field values (shipment status)
- Replacing plain ``dict`` bodies with Pydantic models
- ``response_model`` on route decorators for automatic response validation
- Separation of input models (create/update) from output models (responses)
- Modules 1-5 features: path/query params, CRUD, Path()/Query() helpers,
  Scalar docs, in-memory storage

Run with: `uv run fastapi dev main.py`
"""

from enum import Enum
from typing import Any

from fastapi import FastAPI, HTTPException, Path, Query, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, condecimal, conint, constr
from scalar_fastapi import get_scalar_api_reference


app = FastAPI(title="Shipment Tracking API")


class ShipmentStatus(str, Enum):
    """Allowed shipment statuses.

    Using an Enum constrains the ``status`` field to these exact values and
    documents them in the OpenAPI schema.
    """

    PLACED = "placed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    IN_TRANSIT = "in transit"
    RETURNED = "returned"
    PROCESSING = "processing"


class ShipmentBase(BaseModel):
    """Shared fields between create/update/read models."""

    content: constr(min_length=1, strip_whitespace=True) = Field(
        description="Human-readable description of the shipment contents."
    )
    weight: condecimal(ge=0, le=25) = Field(
        description="Weight in kilograms. Must be between 0 and 25 kg."
    )
    status: ShipmentStatus = Field(
        default=ShipmentStatus.PLACED,
        description="Current status of the shipment.",
    )


class ShipmentCreate(ShipmentBase):
    """Model for creating a new shipment via POST body."""

    model_config = {
        "json_schema_extra": {
            "example": {
                "content": "glassware",
                "weight": 0.6,
                "status": "placed",
            }
        }
    }


class ShipmentUpdate(BaseModel):
    """Model for partially updating a shipment via PATCH body.

    All fields are optional; only provided fields are updated.
    """

    content: constr(min_length=1, strip_whitespace=True) | None = Field(
        default=None,
        description="New content description (optional).",
    )
    weight: condecimal(ge=0, le=25) | None = Field(
        default=None,
        description="New weight in kg (optional).",
    )
    status: ShipmentStatus | None = Field(
        default=None,
        description="New status (optional).",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "delivered",
            }
        }
    }


class ShipmentResponse(BaseModel):
    """Model returned to clients for a single shipment.

    Includes the auto-generated id plus the base fields. ``weight`` is
    optional because the ``/details`` endpoint can omit it when
    ``include_weight=False``.
    """

    id: int
    content: str
    weight: float | None = Field(
        default=None,
        description="Weight in kilograms (omitted if not requested).",
    )
    status: ShipmentStatus

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": 12701,
                "content": "glassware",
                "weight": 0.6,
                "status": "placed",
            }
        }
    }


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
def get_latest_shipment() -> ShipmentResponse:
    """Return the most recently created shipment.

    The shipment with the highest numeric id is treated as the latest.

    Returns:
        The latest shipment with its id included, validated as ShipmentResponse.
    """
    latest_id = max(shipments.keys())
    data = {"id": latest_id, **shipments[latest_id]}
    return ShipmentResponse(**data)


@app.get("/shipment/{id}")
def get_shipment(id: int) -> ShipmentResponse | dict[str, str]:
    """Return a single shipment by its id.

    Args:
        id: The integer id of the shipment to retrieve.

    Returns:
        The shipment validated as ShipmentResponse, or an error dict if not found.

    Note:
        At this stage in the course, a plain error dict is returned
        instead of raising HTTPException. The query-parameter version
        introduces proper HTTPException usage.
    """
    if id not in shipments:
        return {"detail": "Given id doesn't exist!"}
    data = {"id": id, **shipments[id]}
    return ShipmentResponse(**data)


@app.get("/shipments")
def get_shipment_query_parameter(id: int) -> ShipmentResponse:
    """Return a shipment using an ``id`` query parameter.

    Unlike ``/shipment/{id}``, the id is supplied as a query parameter,
    for example ``/shipments?id=12701``. This version demonstrates
    proper error handling with ``HTTPException``.

    Args:
        id: The shipment id from the query string.

    Returns:
        The shipment details validated as ShipmentResponse.

    Raises:
        HTTPException: 404 Not Found if the id does not exist.
    """
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )
    data = {"id": id, **shipments[id]}
    return ShipmentResponse(**data)


@app.post("/shipment", response_model=ShipmentResponse, status_code=status.HTTP_201_CREATED)
def submit_shipment(
    shipment: ShipmentCreate,
    initial_status: str = "placed",
) -> ShipmentResponse:
    """Create a new shipment from a validated request body.

    The shipment details are read from the Pydantic ``ShipmentCreate`` model,
    while the optional ``initial_status`` is read from the URL query string,
    for example ``/shipment?initial_status=processing``.

    Args:
        shipment: Validated body with content, weight, and optional status.
        initial_status: Optional query parameter, defaults to "placed".

    Returns:
        The created shipment validated as ShipmentResponse with assigned id.

    Raises:
        HTTPException: 406 Not Acceptable if weight exceeds 25 kg
            (enforced by Pydantic ``condecimal`` automatically).
    """
    new_id = max(shipments.keys()) + 1
    shipments[new_id] = {
        "content": shipment.content,
        "weight": float(shipment.weight),
        "status": initial_status,
    }
    data = {"id": new_id, **shipments[new_id]}
    return ShipmentResponse(**data)


@app.post("/shipment/{id}", response_model=ShipmentResponse)
def create_shipment_with_id(
    id: int,
    shipment: ShipmentCreate,
    overwrite: bool = False,
) -> ShipmentResponse:
    """Create a shipment with a client-specified id.

    Combines all three parameter locations: ``id`` from the path,
    ``overwrite`` from the query string, and shipment details from the
    validated Pydantic request body
    (e.g. ``POST /shipment/12708?overwrite=true``).

    Args:
        id: Shipment id from the path.
        shipment: Validated body with content, weight, and optional status.
        overwrite: Query parameter; if true, replaces existing id.

    Returns:
        The created/updated shipment validated as ShipmentResponse.

    Raises:
        HTTPException: 409 Conflict if id exists and overwrite=False.
        HTTPException: 406 Not Acceptable if weight > 25
            (enforced by Pydantic ``condecimal`` automatically).
    """
    if id in shipments and not overwrite:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Shipment id already exists. Pass 'overwrite=true' to "
                "replace it."
            ),
        )

    shipments[id] = {
        "content": shipment.content,
        "weight": float(shipment.weight),
        "status": "placed",
    }
    data = {"id": id, **shipments[id]}
    return ShipmentResponse(**data)


@app.get("/shipment/{id}/details", response_model=ShipmentResponse)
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
) -> ShipmentResponse:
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
        A ShipmentResponse with id, content, status, and optionally weight.

    Raises:
        HTTPException: 404 Not Found if no shipment exists for ``id``.
    """
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    shipment = shipments[id]
    data: dict[str, Any] = {
        "id": id,
        "content": shipment["content"],
        "status": shipment["status"],
    }
    if include_weight:
        data["weight"] = shipment["weight"]

    return ShipmentResponse(**data)


@app.get("/shipments/filter", response_model=list[ShipmentResponse])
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
) -> list[ShipmentResponse]:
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
        A list of matching shipments, each validated as ShipmentResponse.
    """
    matches = [
        {"id": shipment_id, **shipment}
        for shipment_id, shipment in shipments.items()
        if min_weight <= shipment["weight"] <= max_weight
        and (status_filter is None or shipment["status"] == status_filter)
    ]
    return [ShipmentResponse(**item) for item in matches[:limit]]


@app.put("/shipment/{id}", response_model=ShipmentResponse)
def shipment_update(
    id: int,
    content: str,
    weight: float,
    shipment_status: str = Query(..., alias="status"),
) -> ShipmentResponse:
    """Replace a shipment entirely (PUT = full replacement).

    The client must provide all fields. Missing fields are not preserved.

    Args:
        id: Shipment id (query parameter).
        content: New content.
        weight: New weight.
        shipment_status: New status.

    Returns:
        The replaced shipment record validated as ShipmentResponse.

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
    data = {"id": id, **shipments[id]}
    return ShipmentResponse(**data)


@app.patch("/shipment/{id}", response_model=ShipmentResponse)
def patch_shipment(
    id: int,
    shipment: ShipmentUpdate,
) -> ShipmentResponse:
    """Partially update a shipment (PATCH = partial update).

    Only the provided fields are updated; others remain unchanged.

    Args:
        id: Shipment id (path parameter).
        shipment: Validated partial update body. All fields optional.

    Returns:
        The updated shipment record validated as ShipmentResponse.

    Raises:
        HTTPException: 404 Not Found if id does not exist.
    """
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    if shipment.content is not None:
        shipments[id]["content"] = shipment.content
    if shipment.weight is not None:
        shipments[id]["weight"] = float(shipment.weight)
    if shipment.status is not None:
        shipments[id]["status"] = shipment.status

    data = {"id": id, **shipments[id]}
    return ShipmentResponse(**data)


@app.delete("/shipment/{id}", response_model=dict[str, str])
def delete_shipment(id: int) -> dict[str, str]:
    """Delete a shipment by id.

    Args:
        id: Shipment id (path parameter).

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
