from decimal import Decimal

import pytest
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from db.db_helper import db_helper
from main import lifespan, main_app
from schemas.operations import OperationCreate
from schemas.parts import PartRead


async def test_lifespan():
    async with lifespan(main_app):
        pass


async def test_session_getter():
    async for s in db_helper.session_getter():
        assert isinstance(s, AsyncSession)


def test_part_available():
    class Obj:
        part_id = 1; category_id = 1; name = "x"; sku = "s"
        price = Decimal("10.00"); quantity = 10; reserved = 3; min_stock = 2

    assert PartRead.model_validate(Obj()).available == 7


def test_operation_validators():
    with pytest.raises(ValidationError):
        OperationCreate(part_id=1, type="receipt", quantity=5)
    with pytest.raises(ValidationError):
        OperationCreate(part_id=1, type="reserve", quantity=1)
    ok = OperationCreate(part_id=1, type="receipt", quantity=5, supplier_id=1, price=Decimal("9.90"))
    assert ok.quantity == 5