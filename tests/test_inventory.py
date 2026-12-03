import pytest
from fastapi import HTTPException

from schemas.operations import OperationCreate
from services.inventory import apply_operation


async def test_unsupported_operation_type(session, users, part):
    data = OperationCreate.model_construct(
        part_id=part.part_id, type="foo", quantity=1,
        supplier_id=None, request_id=None, price=None, reason=None)
    with pytest.raises(HTTPException) as exc:
        await apply_operation(session, data, users["admin"])
    assert exc.value.status_code == 501