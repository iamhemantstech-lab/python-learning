import uuid
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException
from services.image import validate_image, resize_image_if_needed, save_image
from services.vision import analyse_image as vision_analyse_image
from database import analyses_collection

router = APIRouter(
    prefix="/analyse",
    tags=["Analyse"]
)

async def process_single_image(file: UploadFile):
    """
    Process a single image for disease detection and persist to MongoDB.
    """
    content = await file.read()

    validation = validate_image(content, file.content_type)
    if not validation["is_valid"]:
        raise HTTPException(status_code=400, detail=validation["message"])

    processed = resize_image_if_needed(content)

    extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    unique_name = f"{uuid.uuid4().hex}.{extension}"
    analysis_id = unique_name.split(".")[0]

    path = save_image(processed, "uploads", unique_name)
    result = await vision_analyse_image(processed, file.content_type)

    # Persist the analysis record to MongoDB
    record = {
        "analysis_id": analysis_id,
        "filename": file.filename,
        "stored_filename": unique_name,
        "image_path": path,
        "content_type": file.content_type,
        "created_at": datetime.now().isoformat(),
        "result": result
    }
    analyses_collection.insert_one(record)

    return {
        "analysis_id": analysis_id,
        "result": result
    }


@router.post("/")
async def analyse_image(file: UploadFile = File(...)):
    """
    Upload a single image for crop disease detection.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload an image.")

    data = await process_single_image(file)

    return {
        "analysis_id": data["analysis_id"],
        "filename": file.filename,
        "result": data["result"],
        "content_type": file.content_type,
        "message": "Image received, diagnosed, and saved to database."
    }


@router.post("/batch")
async def analyse_images(files: list[UploadFile] = File(...)):
    """
    Upload multiple images for batch crop disease detection.
    """
    results = []
    for file in files:
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail=f"Invalid file type for {file.filename}. Please upload an image.")

        data = await process_single_image(file)
        results.append({
            "analysis_id": data["analysis_id"],
            "filename": file.filename,
            "result": data["result"],
            "content_type": file.content_type
        })

    return {
        "message": "Batch image processing completed and saved to database.",
        "total": len(results),
        "results": results
    }

@router.get("/")
async def list_analyses():
    """
    Retrieve a list of all analyses performed.
    """
    records = list(analyses_collection.find({}, {"_id": 0}))
    return {
        "total": len(records),
        "analyses": records
    }


@router.get("/{analysis_id}")
async def get_analysis_by_id(analysis_id: str):
    """
    Retrieve details of a specific analysis by its unique ID.
    """
    record = analyses_collection.find_one({"analysis_id": analysis_id}, {"_id": 0})
    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis with ID '{analysis_id}' not found.")
    return {"analysis": record}
