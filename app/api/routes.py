from fastapi import APIRouter, UploadFile, File
from app.services.text_extractor import extract_text_from_pdf
from app.services.resume_parser import parse_resume

router = APIRouter()

@router.post("/parse-resume")
async def parse_resume_api(file: UploadFile = File(...)):
    content = await file.read()
    text = extract_text_from_pdf(content)
    parsed = parse_resume(text)
    return parsed
