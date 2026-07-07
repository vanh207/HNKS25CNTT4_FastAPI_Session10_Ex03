from database import Base
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

class InventoryModel(Base):
    __tablename__ = "inventories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    warehouse_code: Mapped[str] = mapped_column(String(50),unique=True, nullable=False)
    location: Mapped[str] =  mapped_column(String(100), nullable=False)
    
