"""Data models for beat maps and audio analysis"""

from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


class Hand(str, Enum):
    LEFT = "left"
    RIGHT = "right"
    BOTH = "both"


class TargetType(str, Enum):
    HIT = "hit"
    HOLD = "hold"
    DODGE = "dodge"


class Target(BaseModel):
    """A single VR target to hit/interact with"""

    time: float = Field(description="Timestamp in seconds when target should be hit")
    position: tuple[float, float, float] = Field(
        description="3D position [x, y, z] in Unity world space (meters)"
    )
    type: TargetType = Field(description="Interaction type")
    hand: Hand = Field(description="Which hand should hit this target")
    energy: float = Field(
        ge=0.0, le=1.0, description="Audio energy level (affects target visual intensity)"
    )
    hold_duration: float | None = Field(
        None, description="Duration in seconds for hold-type targets"
    )


class BeatMapMetadata(BaseModel):
    """Metadata about the generated beat map"""

    duration: float = Field(description="Total audio duration in seconds")
    bpm: float = Field(description="Detected or target BPM")
    difficulty: Difficulty
    target_count: int = Field(description="Total number of targets")
    analysis_version: str = Field(default="0.1.0")


class BeatMap(BaseModel):
    """Complete beat map for a VR rhythm game level"""

    metadata: BeatMapMetadata
    targets: list[Target]


class AudioAnalysis(BaseModel):
    """Raw audio analysis data"""

    duration: float
    sample_rate: int
    bpm: float
    beat_times: list[float] = Field(description="Timestamps of detected beats")
    onset_times: list[float] = Field(description="Timestamps of all onset events")
    onset_strengths: list[float] = Field(description="Energy levels of onsets")
    spectral_centroid: list[float] = Field(description="Spectral centroid over time")
    rms_energy: list[float] = Field(description="RMS energy envelope")
