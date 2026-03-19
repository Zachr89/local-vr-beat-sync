"""Pytest configuration"""

import pytest


@pytest.fixture(scope="session")
def sample_audio_path():
    """Path to a sample audio file for integration tests"""
    # In real use, you'd provide a test audio file
    # For now, tests use synthetic audio
    return None
