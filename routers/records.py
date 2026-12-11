"""The four /records endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

import database
from auth import verify_token
from schemas import RecordCreate, RecordResponse

# dependencies=[...] applies the token check to EVERY endpoint in this router.
router = APIRouter(
    prefix="/records", tags=["records"], dependencies=[Depends(verify_token)]
)


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(record: RecordCreate) -> dict:
    """Create a new financial record."""
    new_id = await database.create_record(
        title=record.title,
        amount=record.amount,
        record_type=record.type,
        date=record.date.isoformat(),  # store the date as text "YYYY-MM-DD"
        category=record.category,
    )
    saved_record = await database.get_record_by_id(new_id)
    return saved_record


@router.get("", response_model=list[RecordResponse])
async def list_records() -> list[dict]:
    """Return all records ([] if there are none)."""
    return await database.get_all_records()


@router.get("/{record_id}", response_model=RecordResponse)
async def get_record(record_id: int) -> dict:
    """Return one record or 404."""
    record = await database.get_record_by_id(record_id)
    if record is None:
        raise HTTPException(
            status_code=404, detail=f"Record with id {record_id} was not found."
        )
    return record


@router.delete("/{record_id}")
async def delete_record(record_id: int) -> dict:
    """Delete one record or 404."""
    was_deleted = await database.delete_record_by_id(record_id)
    if not was_deleted:
        raise HTTPException(
            status_code=404, detail=f"Record with id {record_id} was not found."
        )
    return {"message": f"Record {record_id} deleted successfully."}