
"""Wiremit transfers service: the HTTP API."""

from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Path, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.db import get_connection, get_db
from app.fees import calculate_fee
from app.schemas import MAX_ID, TransferCreate, TransferOut, TransferStatus

app = FastAPI(title="Wiremit Transfers Service", version="0.1.0")

Db = Annotated[psycopg.Connection, Depends(get_db)]
TransferId = Annotated[int, Path(gt=0, le=MAX_ID)]
CustomerId = Annotated[int, Path(gt=0, le=MAX_ID)]
StatusFilter = Annotated[
    TransferStatus | None, Query(description="Only return transfers with this status")
]

TRANSFER_COLUMNS = """
    id, customer_id AS "customerId", recipient_id AS "recipientId",
    amount, fee, total, currency, status,
    created_at AS "createdAt", updated_at AS "updatedAt"
"""


@app.exception_handler(RequestValidationError)
async def invalid_input_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        if err["type"] == "json_invalid":
            errors.append({"field": "body", "message": "Request body is not valid JSON"})
        else:
            field = ".".join(str(part) for part in err["loc"][1:]) or err["loc"][0]
            errors.append({"field": field, "message": err["msg"]})
    return JSONResponse(
        status_code=400,
        content={"detail": "Invalid input", "errors": errors},
    )


@app.exception_handler(psycopg.OperationalError)
async def database_down_handler(request: Request, exc: psycopg.OperationalError):
    return JSONResponse(
        status_code=503,
        content={"detail": "Database is unavailable"},
    )


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "Database is unreachable"},
        )
    return {"status": "ok"}


@app.post("/transfers", status_code=201, response_model=TransferOut)
def create_transfer(body: TransferCreate, conn: Db):
    customer = conn.execute(
        "SELECT id FROM customers WHERE id = %s",
        (body.customerId,),
    ).fetchone()

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail=f"Customer {body.customerId} does not exist",
        )

    recipient = conn.execute(
        "SELECT id FROM recipients WHERE id = %s AND customer_id = %s",
        (body.recipientId, body.customerId),
    ).fetchone()

    if recipient is None:
        raise HTTPException(
            status_code=400,
            detail=f"Recipient {body.recipientId} does not belong to "
                   f"customer {body.customerId}",
        )

    fee = calculate_fee(body.amount)
    total = body.amount + fee

    return conn.execute(
        f"""INSERT INTO transfers
            (customer_id, recipient_id, amount, fee, total, status)
            VALUES (%s, %s, %s, %s, %s, 'PENDING')
            RETURNING {TRANSFER_COLUMNS}""",
        (body.customerId, body.recipientId, body.amount, fee, total),
    ).fetchone()


@app.get("/transfers/{transfer_id}", response_model=TransferOut)
def get_transfer(transfer_id: TransferId, conn: Db):
    transfer = conn.execute(
        f"SELECT {TRANSFER_COLUMNS} FROM transfers WHERE id = %s",
        (transfer_id,),
    ).fetchone()

    if transfer is None:
        raise HTTPException(
            status_code=404,
            detail=f"Transfer {transfer_id} not found",
        )

    return transfer


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferOut)
def cancel_transfer(transfer_id: TransferId, conn: Db):
    cancelled = conn.execute(
        f"""UPDATE transfers
            SET status = 'CANCELLED', updated_at = now()
            WHERE id = %s AND status = 'PENDING'
            RETURNING {TRANSFER_COLUMNS}""",
        (transfer_id,),
    ).fetchone()

    if cancelled is not None:
        return cancelled

    current = conn.execute(
        "SELECT status FROM transfers WHERE id = %s",
        (transfer_id,),
    ).fetchone()

    if current is None:
        raise HTTPException(
            status_code=404,
            detail=f"Transfer {transfer_id} not found",
        )

    raise HTTPException(
        status_code=409,
        detail=f"Transfer {transfer_id} is {current['status']}; "
               "only PENDING transfers can be cancelled",
    )


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferOut])
def list_customer_transfers(
    customer_id: CustomerId,
    conn: Db,
    status: StatusFilter = None,
):
    customer = conn.execute(
        "SELECT id FROM customers WHERE id = %s",
        (customer_id,),
    ).fetchone()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail=f"Customer {customer_id} not found",
        )

    sql = f"SELECT {TRANSFER_COLUMNS} FROM transfers WHERE customer_id = %s"
    params = [customer_id]

    if status is not None:
        sql += " AND status = %s"
        params.append(status.value)

    sql += " ORDER BY created_at DESC, id DESC"
    return conn.execute(sql, params).fetchall()
