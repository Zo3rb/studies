"""FastAPI shipment tracking API.

This module contains the first steps of a FastAPI application built while
following the *Introduction to FastAPI and Backend Development* course.
It demonstrates:

* Creating a FastAPI application and its first endpoints.
* Using static and dynamic path parameters with correct route ordering.
* Reading query parameters and raising ``HTTPException`` for missing records.
* Handling POST request bodies together with query and path parameters.
* Using ``Path()`` and ``Query()`` for constraints, metadata, and defaults.
* Adding type hints with ``Any`` and ``Callable``.
* Wrapping route handlers with a logging decorator.
* Storing data in a simple in-memory dictionary.
* Serving Scalar API documentation outside the OpenAPI schema.
"""

import logging
from typing import Callable, Any
from functools import wraps

from fastapi import FastAPI, HTTPException, Path, Query, status
from fastapi.responses import HTMLResponse
from scalar_fastapi import get_scalar_api_reference

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Shipment Tracking API")

# A simple in-memory "database".
# The key is the shipment id, the value is a dictionary of shipment details.
shipments: dict[int, dict[str, Any]] = {
    12701: {
        "weight": 0.6,
        "content": "glassware",
        "status": "placed",
    },
    12702: {
        "weight": 2.3,
        "content": "books",
        "status": "shipped",
    },
    12703: {
        "weight": 1.1,
        "content": "electronics",
        "status": "delivered",
    },
    12704: {
        "weight": 3.5,
        "content": "furniture",
        "status": "in transit",
    },
    12705: {
        "weight": 0.9,
        "content": "clothing",
        "status": "returned",
    },
    12706: {
        "weight": 4.0,
        "content": "appliances",
        "status": "processing",
    },
    12707: {
        "weight": 1.8,
        "content": "toys",
        "status": "placed",
    },
}


def log_route(func: Callable[..., Any]) -> Callable[..., Any]:
    """Log calls to a route handler.

    This decorator is applied below a FastAPI route decorator. It logs the
    handler name, the arguments it received, and the value it returned.

    Args:
        func: The route handler function to wrap.

    Returns:
        A wrapper function that logs the call and delegates to ``func``.
    """

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Log and execute the wrapped route handler.

        Args:
            *args: Positional arguments passed to the route handler.
            **kwargs: Keyword arguments passed to the route handler.

        Returns:
            The value returned by the wrapped route handler.
        """
        logger.info(
            "Calling route handler '%s' with args=%s kwargs=%s",
            func.__name__,
            args,
            kwargs,
        )
        result = func(*args, **kwargs)
        logger.info("Route handler '%s' returned %s", func.__name__, result)
        return result

    return wrapper


@app.get("/")
def home_page() -> dict[str, Any]:
    """Return a simple status message for the application home page.

    Returns:
        A dictionary containing the application status and a short message.
    """
    return {
        "status": "Ok",
        "data": (
            "Nothing to be Displayed. Just a testing for the Home Page "
            "of the Application"
        ),
    }


# The static route must be declared before the dynamic route.
# Otherwise "/shipment/latest" would be matched by "/shipment/{id}" first.
@app.get("/shipment/latest")
@log_route
def get_latest_shipment() -> dict[str, Any]:
    """Return the most recently created shipment.

    The shipment with the highest numeric id is treated as the latest one.

    Returns:
        A dictionary containing the id and details of the latest shipment.
    """
    latest_id = max(shipments.keys())
    return {"id": latest_id, **shipments[latest_id]}


@app.get("/shipment/{id}")
@log_route
def get_shipment(id: int) -> dict[str, Any]:
    """Return a single shipment by its id.

    Args:
        id: The integer id of the shipment to retrieve.

    Returns:
        A dictionary containing the shipment id and its details. If the id
        does not exist, a dictionary with a ``detail`` message is returned.

    Note:
        Returning a normal error dictionary keeps this example consistent
        with the course at this stage. A later lesson replaces it with
        ``HTTPException``.
    """
    if id not in shipments:
        return {"detail": "Given id doesn't exist!"}

    return {"id": id, **shipments[id]}


# Demonstrate a query parameter and 404 error handling.
@app.get("/shipments")
@log_route
def get_shipment_query_parameter(id: int) -> dict[str, Any]:
    """Return a shipment using an ``id`` query parameter.

    Unlike ``/shipment/{id}``, the id is supplied as a query parameter,
    for example ``/shipments?id=12701``.

    Args:
        id: The integer id of the shipment to retrieve, read from the query
            string.

    Returns:
        A dictionary containing the details of the requested shipment.

    Raises:
        HTTPException: 404 Not Found if no shipment exists for ``id``.
    """
    # Check for shipment with given id
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Given id doesn't exist!",
        )

    return shipments[id]


# Demonstrate a POST request with a request body and a query parameter.
@app.post("/shipment")
@log_route
def submit_shipment(
    req_body: dict[str, Any],
    initial_status: str = "placed",
) -> dict[str, int]:
    """Create a new shipment from a JSON request body.

    The shipment details are read from the JSON request body, while the
    optional ``initial_status`` is read from the URL query string, for
    example ``/shipment?initial_status=processing``.

    Args:
        req_body: The JSON body containing the shipment ``content`` and
            ``weight``.
        initial_status: The status to assign to the new shipment, supplied as
            a query parameter. Defaults to ``"placed"``.

    Returns:
        A dictionary containing the id assigned to the new shipment.

    Raises:
        HTTPException: 400 Bad Request if ``content`` or ``weight`` is missing.
        HTTPException: 406 Not Acceptable if the weight exceeds 25 kg.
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


# Demonstrate path, query and body parameters together on one route.
@app.post("/shipment/{id}")
@log_route
def create_shipment_with_id(
    id: int,
    req_body: dict[str, Any],
    overwrite: bool = False,
) -> dict[str, Any]:
    """Create a shipment using an id from the path and details from the body.

    This route combines all three parameter locations: ``id`` is taken from
    the path, ``overwrite`` from the query string, and the shipment details
    from the JSON request body, for example
    ``POST /shipment/12708?overwrite=true``.

    Args:
        id: The shipment id taken from the URL path.
        req_body: The JSON body containing the shipment ``content`` and
            ``weight``.
        overwrite: Whether to replace an existing shipment with the same id.
            Defaults to ``False``.

    Returns:
        A dictionary containing the shipment id and the stored details.

    Raises:
        HTTPException: 409 Conflict if the id already exists and
            ``overwrite`` is ``False``.
        HTTPException: 400 Bad Request if ``content`` or ``weight`` is missing.
        HTTPException: 406 Not Acceptable if the weight exceeds 25 kg.
    """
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


# Demonstrate the Path() and Query() helper functions on one route.
@app.get("/shipment/{id}/details")
@log_route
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
        id: The shipment id taken from the path. ``Path(...)`` keeps it
            required (path parameters cannot have a real default) and adds
            validation metadata.
        include_weight: Whether to include the weight field. ``Query(False)``
            makes it optional and defaults to ``False``.

    Returns:
        A dictionary with the shipment id, content and status. The weight is
        included only when ``include_weight`` is ``True``.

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


# Demonstrate multiple Query() parameters with defaults and constraints.
@app.get("/shipments/filter")
@log_route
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


# Scalar API documentation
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
