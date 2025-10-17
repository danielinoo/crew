import os
import shutil
from uuid import UUID
from fastapi import APIRouter, HTTPException, UploadFile
from service.cruise_service import CruiseService
from service.destination_service import DestinationService
from service.place_service import PlaceService
from utility.exceptions import NotFoundError

class DocumentValidator:
    def __init__(self): 
        self.allowed_extensions = {'.png', '.jpeg', '.jpg'}

    async def validate_file(self, file: UploadFile):
        filename, file_ext = os.path.splitext(file.filename)
        print(file_ext)
        if file_ext.lower() not in self.allowed_extensions:
            return False
        return True


router = APIRouter(
    prefix="/files",
    tags=["files"]
)

#  Base URL dei file statici
BASE_URL = "http://localhost/static"

file_validator = DocumentValidator()
cruise_service = CruiseService()
destination_service = DestinationService()
place_service = PlaceService()


@router.post("/upload-cruise")
async def upload_cruise(file: UploadFile, cruise_id: UUID):
    validation = await file_validator.validate_file(file)
    if not validation:
        raise HTTPException(status_code=400, detail={"message": "File validation failed"})

    if not cruise_service.get_by_id(cruise_id):
        raise NotFoundError("Cruise not found")

    try:
        cruise_storage_path = f"./storage/cruises/{cruise_id}"
        os.makedirs(cruise_storage_path, exist_ok=True)


        for f in os.listdir(cruise_storage_path):
            os.remove(os.path.join(cruise_storage_path, f))

        file_path = os.path.join(cruise_storage_path, file.filename)
        with open(file_path, "wb") as dest:
            shutil.copyfileobj(file.file, dest)


        public_url = f"{BASE_URL}/cruises/{cruise_id}/{file.filename}"

        cruise_service.add_img(cruise_id, public_url)
        print("Saved file:", os.path.abspath(file_path))
        print("Accessible at:", public_url)

        return {"message": "File saved successfully", "url": public_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-destination")
async def upload_destination(file: UploadFile, destination_id: UUID):
    validation = await file_validator.validate_file(file)
    if not validation:
        raise HTTPException(status_code=400, detail={"message": "File validation failed"})

    if not destination_service.get_by_id(destination_id):
        raise NotFoundError("Destination not found")

    try:
        destination_storage_path = f"./storage/destinations/{destination_id}"
        os.makedirs(destination_storage_path, exist_ok=True)

        for f in os.listdir(destination_storage_path):
            os.remove(os.path.join(destination_storage_path, f))

        file_path = os.path.join(destination_storage_path, file.filename)
        with open(file_path, "wb") as dest:
            shutil.copyfileobj(file.file, dest)

        public_url = f"{BASE_URL}/destinations/{destination_id}/{file.filename}"

        destination_service.add_img(destination_id, public_url)
        print("Saved file:", os.path.abspath(file_path))
        print("Accessible at:", public_url)

        return {"message": "File saved successfully", "url": public_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




@router.post("/upload-place")
async def upload_place(file: UploadFile, place_id: UUID):
    validation = await file_validator.validate_file(file)
    if not validation:
        raise HTTPException(status_code=400, detail={"message": "File validation failed"})

    if not place_service.get_by_id(place_id):
        raise NotFoundError("Destination not found")

    try:
        place_storage_path = f"./storage/places/{place_id}"
        os.makedirs(place_storage_path, exist_ok=True)

        for f in os.listdir(place_storage_path):
            os.remove(os.path.join(place_storage_path, f))

        file_path = os.path.join(place_storage_path, file.filename)
        with open(file_path, "wb") as dest:
            shutil.copyfileobj(file.file, dest)

        public_url = f"{BASE_URL}/places/{place_id}/{file.filename}"

        place_service.add_img(place_id, public_url)
        print("Saved file:", os.path.abspath(file_path))
        print("Accessible at:", public_url)

        return {"message": "File saved successfully", "url": public_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
