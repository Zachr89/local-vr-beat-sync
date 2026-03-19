"""Audio analysis engine using librosa"""

import librosa
import numpy as np
from pathlib import Path

from .models import AudioAnalysis


class AudioAnalyzer:
    """Analyzes audio files to extract rhythmic and spectral features"""

    def __init__(self, hop_length: int = 512):
        self.hop_length = hop_length

    def analyze(self, audio_path: str | Path, target_bpm: float | None = None) -> AudioAnalysis:
        """
        Analyze an audio file and extract beat/onset information.

        Args:
            audio_path: Path to audio file
            target_bpm: Optional target BPM to snap beats to

        Returns:
            AudioAnalysis with all extracted features
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Load audio
        y, sr = librosa.load(audio_path, sr=None, mono=True)
        duration = librosa.get_duration(y=y, sr=sr)

        # Tempo/beat tracking
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=self.hop_length)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=self.hop_length)

        # Use target BPM if provided
        if target_bpm:
            tempo = target_bpm
            # Re-quantize beats to target tempo
            beat_interval = 60.0 / target_bpm
            num_beats = int(duration / beat_interval)
            beat_times = np.arange(num_beats) * beat_interval

        # Onset detection (more granular than beats)
        onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=self.hop_length)
        onset_frames = librosa.onset.onset_detect(
            onset_envelope=onset_env,
            sr=sr,
            hop_length=self.hop_length,
            backtrack=True,
        )
        onset_times = librosa.frames_to_time(onset_frames, sr=sr, hop_length=self.hop_length)

        # Get onset strengths for difficulty scaling
        onset_strengths = onset_env[onset_frames]
        onset_strengths = onset_strengths / onset_strengths.max()  # Normalize to [0, 1]

        # Spectral features
        spectral_centroids = librosa.feature.spectral_centroid(
            y=y, sr=sr, hop_length=self.hop_length
        )[0]

        # RMS energy
        rms = librosa.feature.rms(y=y, hop_length=self.hop_length)[0]

        return AudioAnalysis(
            duration=float(duration),
            sample_rate=sr,
            bpm=float(tempo),
            beat_times=beat_times.tolist(),
            onset_times=onset_times.tolist(),
            onset_strengths=onset_strengths.tolist(),
            spectral_centroid=spectral_centroids.tolist(),
            rms_energy=rms.tolist(),
        )
