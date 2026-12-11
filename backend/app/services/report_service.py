from fastapi import UploadFile, HTTPException
from fastapi.concurrency import run_in_threadpool

from app.services.ocr_service import OCRService
from app.services.vision_service import VisionService
from app.ai.prompt_manager import PromptManager
from app.ai.gemini_client import GeminiClient
from app.ai.formatter import formatter
from app.ai.report_memory import report_memory

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = ("pdf", "png", "jpg", "jpeg")


class ReportService:

    def __init__(self):
        self.ocr_service = OCRService()
        self.vision_service = VisionService()
        self.prompt_manager = PromptManager()
        self.gemini_client = GeminiClient()

    async def analyze(self, session_id: str, file: UploadFile):

        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="No file uploaded."
            )

        extension = file.filename.split(".")[-1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Upload a PDF, PNG or JPG."
            )

        file_bytes = await file.read()

        if len(file_bytes) > MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 10 MB."
            )

        # ---------- Images ----------
        # The Gemini SDK call is blocking, so run it in a worker thread.
        # Calling it directly inside an async route would freeze the event
        # loop and stall every other request while Gemini responds.
        if extension in ["png", "jpg", "jpeg"]:

            analysis = await run_in_threadpool(
                self.vision_service.analyze_image,
                file_bytes
            )

            return {
                "success": True,
                "filename": file.filename,
                "analysis": analysis
            }

        # ---------- PDF ----------
        extracted_text = await self.ocr_service.extract_text(
            file_bytes=file_bytes,
            extension=extension
        )

        if not extracted_text:
            # Scanned PDFs have no text layer, so there is nothing to analyze.
            raise HTTPException(
                status_code=422,
                detail=(
                    "No readable text found in this PDF. It may be a scan. "
                    "Please upload a clear photo (PNG/JPG) of the report instead."
                )
            )

        prompt = self.prompt_manager.build_report_prompt(
            report_text=extracted_text
        )

        analysis = await run_in_threadpool(
            self.gemini_client.generate_response,
            prompt
        )

        report_memory.save(session_id, analysis)

        analysis = formatter.format_report_response(analysis)

        return {
            "success": True,
            "filename": file.filename,
            "analysis": analysis
        }
