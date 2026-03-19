"""Tests for beat map generator"""

import pytest
from vr_beat_sync.generator import BeatMapGenerator
from vr_beat_sync.models import AudioAnalysis, Difficulty, TargetType


@pytest.fixture
def sample_analysis():
    """Create a sample audio analysis for testing"""
    return AudioAnalysis(
        duration=10.0,
        sample_rate=22050,
        bpm=120.0,
        beat_times=[0.5, 1.0, 1.5, 2.0, 2.5],
        onset_times=[0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5],
        onset_strengths=[0.8, 0.3, 0.9, 0.4, 0.7, 0.85, 0.6],
        spectral_centroid=[2000.0] * 10,
        rms_energy=[0.5] * 10,
    )


def test_generator_easy(sample_analysis):
    """Test beat map generation at easy difficulty"""
    generator = BeatMapGenerator(Difficulty.EASY)
    beatmap = generator.generate(sample_analysis)

    assert beatmap.metadata.difficulty == Difficulty.EASY
    assert beatmap.metadata.target_count > 0
    assert len(beatmap.targets) > 0

    # Check that targets are sorted by time
    times = [t.time for t in beatmap.targets]
    assert times == sorted(times)


def test_generator_expert(sample_analysis):
    """Test beat map generation at expert difficulty"""
    generator = BeatMapGenerator(Difficulty.EXPERT)
    beatmap = generator.generate(sample_analysis)

    # Expert should have more targets than easy
    easy_generator = BeatMapGenerator(Difficulty.EASY)
    easy_beatmap = easy_generator.generate(sample_analysis)

    assert len(beatmap.targets) >= len(easy_beatmap.targets)


def test_generator_target_types(sample_analysis):
    """Test that different target types are generated"""
    generator = BeatMapGenerator(Difficulty.HARD)
    beatmap = generator.generate(sample_analysis)

    target_types = {t.type for t in beatmap.targets}
    # Should have at least hit targets
    assert TargetType.HIT in target_types


def test_generator_positions(sample_analysis):
    """Test that target positions are within reasonable bounds"""
    generator = BeatMapGenerator(Difficulty.MEDIUM)
    beatmap = generator.generate(sample_analysis)

    for target in beatmap.targets:
        x, y, z = target.position
        # Check reasonable VR space bounds
        assert -5.0 <= x <= 5.0
        assert 0.5 <= y <= 3.0  # Standing height range
        assert 0.5 <= z <= 5.0  # Forward reach
