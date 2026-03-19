"""FastAPI server for audio analysis and beat map generation"""

import tempfile
import logging
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from .analyzer import AudioAnalyzer
from .generator import BeatMapGenerator
from .models import BeatMap, Difficulty

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Local VR Beat Sync API",
    description="Procedural VR rhythm game beat map generator",
    version="0.1.0",
)

# CORS for Unity WebGL builds
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer = AudioAnalyzer()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "0.1.0"}


@app.post("/analyze")
async def analyze_audio(
    file: UploadFile = File(...),
    difficulty: Literal["easy", "medium", "hard", "expert"] = Form("medium"),
    target_bpm: float | None = Form(None),
) -> JSONResponse:
    """
    Analyze an audio file and generate a VR beat map.

    Args:
        file: Audio file (mp3, wav, ogg, flac)
        difficulty: Game difficulty level
        target_bpm: Optional target BPM for quantization

    Returns:
        JSON beat map with target positions and timing
    """
    # Validate file type
    allowed_extensions = {".mp3", ".wav", ".ogg", ".flac", ".m4a"}
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}",
        )

    # Save uploaded file to temp location
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name

        logger.info(f"Processing {file.filename} ({len(content)} bytes) at difficulty={difficulty}")

        # Analyze audio
        analysis = analyzer.analyze(tmp_path, target_bpm=target_bpm)

        # Generate beat map
        generator = BeatMapGenerator(Difficulty(difficulty))
        beat_map = generator.generate(analysis)

        logger.info(
            f"Generated {len(beat_map.targets)} targets "
            f"(BPM: {beat_map.metadata.bpm:.1f}, duration: {beat_map.metadata.duration:.1f}s)"
        )

        return JSONResponse(content=beat_map.model_dump())

    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

    finally:
        # Cleanup temp file
        Path(tmp_path).unlink(missing_ok=True)


@app.post("/analyze-batch")
async def analyze_batch(
    files: list[UploadFile] = File(...),
    difficulty: Literal["easy", "medium", "hard", "expert"] = Form("medium"),
) -> JSONResponse:
    """
    Batch process multiple audio files.

    Returns a list of beat maps in the same order as input files.
    """
    results = []
    for file in files:
        try:
            # Reuse single-file analysis logic
            response = await analyze_audio(file, difficulty)
            results.append({"filename": file.filename, "beatmap": response.body.decode()})
        except HTTPException as e:
            results.append({"filename": file.filename, "error": e.detail})

    return JSONResponse(content={"results": results})


def main():
    """Entry point for CLI"""
    uvicorn.run(
        "vr_beat_sync.server:app",
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=False,
    )


if __name__ == "__main__":
    main()
