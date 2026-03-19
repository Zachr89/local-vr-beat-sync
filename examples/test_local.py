"""Test script to analyze a local audio file"""

import sys
from pathlib import Path

# Add parent directory to path for local imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from vr_beat_sync.analyzer import AudioAnalyzer
from vr_beat_sync.generator import BeatMapGenerator
from vr_beat_sync.models import Difficulty
import json


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_local.py <audio_file.mp3> [difficulty]")
        print("Difficulty options: easy, medium, hard, expert")
        sys.exit(1)

    audio_file = sys.argv[1]
    difficulty = Difficulty(sys.argv[2]) if len(sys.argv) > 2 else Difficulty.MEDIUM

    print(f"Analyzing: {audio_file}")
    print(f"Difficulty: {difficulty.value}")

    # Analyze
    analyzer = AudioAnalyzer()
    analysis = analyzer.analyze(audio_file)

    print(f"\nAudio Analysis:")
    print(f"  Duration: {analysis.duration:.2f}s")
    print(f"  BPM: {analysis.bpm:.1f}")
    print(f"  Beats detected: {len(analysis.beat_times)}")
    print(f"  Onsets detected: {len(analysis.onset_times)}")

    # Generate beat map
    generator = BeatMapGenerator(difficulty)
    beatmap = generator.generate(analysis)

    print(f"\nBeat Map Generated:")
    print(f"  Total targets: {beatmap.metadata.target_count}")
    print(f"  Difficulty: {beatmap.metadata.difficulty.value}")

    # Save to JSON
    output_file = Path(audio_file).stem + "_beatmap.json"
    with open(output_file, "w") as f:
        json.dump(beatmap.model_dump(), f, indent=2)

    print(f"\nSaved to: {output_file}")
    print("\nFirst 5 targets:")
    for target in beatmap.targets[:5]:
        print(f"  {target.time:.2f}s - {target.type.value} ({target.hand.value}) at {target.position}")


if __name__ == "__main__":
    main()
