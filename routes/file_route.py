import os
import shutil
from uuid import UUID
from fastapi import APIRouter, HTTPException, UploadFile
from service.cruise_service import CruiseService
from utility.exceptions import NotFoundError

class DocumentValidator:
    def __init__(self): 
        self.allowed_extensions = {'.png', '.jpeg', '.jpg'}

    async def validate_file(self, file: UploadFile):
        filename, file_ext = os.path.splitext(file.filename)
        print(file_ext)
        if file_ext not in self.allowed_extensions:
            return False
        else: return True

router = APIRouter(
    prefix="/files",
    tags=["files"]
)

file_validator = DocumentValidator()
cruise_service = CruiseService()

@router.post("/upload-cruise")
async def upload_cruise(file: UploadFile, cruise_id: UUID):
    validation = await file_validator.validate_file(file)
    if not validation:
        raise HTTPException(status_code=400,detail={"message": "File validation failed"})
    if not cruise_service.get_by_id(cruise_id):
        raise NotFoundError("Cruise not found")
    try: 
        cruise_storage_path = f"./storage/cruises/{cruise_id}"
        if os.path.exists(cruise_storage_path):
            for file_in_folder in os.listdir(cruise_storage_path):
                os.remove(os.path.join(cruise_storage_path, file_in_folder))
        os.makedirs(cruise_storage_path, exist_ok=True)
        file_path = os.path.join(f"cruises/{cruise_id}", file.filename)
        with open(f"{cruise_storage_path}/{file.filename}", "wb") as dest:
            shutil.copyfileobj(file.file, dest)
            cruise_service.add_img(cruise_id, file_path)
            print("Saving to:", os.path.abspath(file_path))
        return {"File saved succesfully"}
    except Exception as e:
        return {f"message: {e}"}