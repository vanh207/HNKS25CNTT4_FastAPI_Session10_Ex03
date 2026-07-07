from fastapi import FastAPI, Depends, status, HTTPException
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from schema import InventoryInputCreate, ResponsiveAPI
from model import InventoryModel
from database import engine, get_db, Base
from typing import Annotated, Any, cast
from user_service import create_new_inventory
from datetime import datetime, timezone


Base.metadata.create_all(bind=engine)

app = FastAPI()

data_base = Annotated[Session, Depends(get_db)]

@app.exception_handler(HTTPException)
async def htttp_exception_error(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict):
        detail = cast(dict[str,  Any], exc.detail)
        message = detail["message"]
        error = detail["error"]
    else:
        message = exc.detail
        error = None
        
    return JSONResponse(
        status_code= exc.status_code,
        content=ResponsiveAPI[None](
            status_code=exc.status_code,
            message= message,
            error= error,
            data= None,
            timestamp=datetime.now(timezone.utc).isoformat() + "Z",
            path=request.url.path
        ).model_dump()
    )



@app.post("/inventories", response_model=ResponsiveAPI[InventoryInputCreate], status_code=status.HTTP_201_CREATED)
async def add_new_inventory(request: Request, new_inventory: InventoryInputCreate, db: data_base):
    invento = create_new_inventory(new_inventory, db)
    if invento == 400:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng",
                "error": "The Duplicate warehouse_code !"
            }
        )
    return ResponsiveAPI(
        status_code=status.HTTP_201_CREATED,
        message="Tạo Inventory thành công !",
        error= None,
        data= invento,
        timestamp=datetime.now(timezone.utc).isoformat(),
        path=request.url.path
    )
    
""" 
    PHÂN TÍCH 
    INPUT: LÀ REQUEST CỦA CLIENT, 
    REQUEST BODY THÊM VÀO LÀ:
    warehouse_code, location
    DB: VỚI DATABASE 
    OUTPUT:
    THÔNG BÁO THEO 6 TRƯỜNG BĂT BUỘC VÀ THÔNG BÁO THEO HTTP 201 
    NẾU warehouse_code THÌ THÔNG BÁO LỖI CHO NGƯỜI DÙNG 
    LÀ TRÙNG warehouse_code VỚI HTTP 400 
    
    CÁC BƯỚC ĐỂ CHECK XEM CÓ MÃ warehouse_code TỒN TẠI HAY KHÔNG
    ĐẦU TIÊN NGƯỜI DÙNG GỬI REQUEST THÊM VÀO SERVER
    SERVER SẼ BẮT ĐẦU VALIDATE CÁC TRƯỜNG TRONG REQUEST BODY 
    TRƯỚC KHI THÊM VÀO DATA BASE, NẾU THIẾU TRƯỜNG NÀO THÌ SẼ BÁO LỖI
    CHO NGƯỜI DÙNG
    
    SAU KHI CHECK ĐÚNG THÌ SẼ ĐẾN PHẦN LỌC DATABASE XEM CÓ warehouse_code 
    BỊ TRÙNG BẰNG QUERY VỚI FILTER 
    + ĐẦU TÊN SERVER SẼ QUERY TỪ DATABASE RA HẾT RA 
    + SAU ĐÓ SERVER SẼ BẮT ĐẦU ĐẾN PHẦN LỌC VỚI FILTER VỚI ĐIỀU
    KIỆN LÀ (ID warehouse_code CỦA DỮ LIỆU NÀY CÓ TRÙNG VỚI warehouse_code 
    CÁC DỮ LIỆU NÀO TRONG DATA KHÔNG)
    => NẾU TRÙNG THÌ TA SẼ TRẢ VỀ SỐ 400 CHO DỄ HÌNH DUNG TRƯỚC
    SAU NÀY SẼ TRẢ VỀ NONE :Đ 
    
    NẾU KHÔNG TRÙNG TỨC LÀ MÃ warehouse_code NÀY KHÔNG CÓ BỊ TRÙNG
    THÌ TA SẼ BẮT ĐẦU THÊM VÀO DATABASE 
    

"""