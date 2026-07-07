from schema import InventoryInputCreate
from model import InventoryModel
from sqlalchemy.orm import Session
from collections.abc import Callable

select_the_inventory:Callable[[Session, InventoryInputCreate], InventoryInputCreate | None] = lambda the_data, new_inventory: the_data.query(InventoryModel).filter(InventoryModel.warehouse_code == new_inventory.warehouse_code).first()


def create_new_inventory(new_inven: InventoryInputCreate, db: Session):
    check = select_the_inventory(db, new_inven)
    if check:
        return 400 
    new_data = InventoryModel(
        warehouse_code = new_inven.warehouse_code,
        location = new_inven.location
    )
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data