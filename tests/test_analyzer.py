"""Tests for audio analyzer"""

import pytest
import numpy as np
import librosa
from pathlib import Path

from vr_beat_sync.analyzer import AudioAnalyzer


@pytest.fixture
def test_audio_file(tmp_path):
    """Generate a synthetic audio file for testing"""
    # Generate 5 seconds of 440Hz sine wave
    sr = 22050
    duration = 5.0
    t = np.linspace(0, duration, int(sr * duration))
    y = 0.5 * np.sin(2 * np.pi * 440 * t)

    # Add some amplitude modulation to create "beats"
    y = y * (0.5 + 0.5 * np.sin(2 * np.pi * 2 * t))  # 2 Hz modulation

    # Save to file
    audio_path = tmp_path / "test.wav"
    import soundfile as sf

    sf.write(audio_path, y, sr)
    return audio_path


def test_analyzer_basic(test_audio_file):
    """Test basic audio analysis"""
    analyzer = AudioAnalyzer()
    analysis = analyzer.analyze(test_audio_file)

    assert analysis.duration > 0
    assert analysis.sample_rate > 0
    assert analysis.bpm > 0
    assert len(analysis.beat_times) > 0
    assert len(analysis.onset_times) > 0


def test_analyzer_target_bpm(test_audio_file):
    """Test BPM override"""
    analyzer = AudioAnalyzer()
    analysis = analyzer.analyze(test_audio_file, target_bpm=120.0)

    assert analysis.bpm == 120.0
    # Check that beats are quantized to target BPM
    if len(analysis.beat_times) > 1:
        intervals = np.diff(analysis.beat_times)
        expected_interval = 60.0 / 120.0
        assert np.allclose(intervals, expected_interval, atol=0.1)


def test_analyzer_nonexistent_file():
    """Test error handling for missing file"""
    analyzer = AudioAnalyzer()
    with pytest.raises(FileNotFoundError):
        analyzer.analyze("nonexistent.mp3")
