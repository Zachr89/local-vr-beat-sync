"""Beat map generation from audio analysis"""

import random
from math import sin, cos, radians
import numpy as np

from .models import (
    AudioAnalysis,
    BeatMap,
    BeatMapMetadata,
    Target,
    TargetType,
    Hand,
    Difficulty,
)


class BeatMapGenerator:
    """Generates VR beat maps from audio analysis data"""

    # Difficulty configuration
    DIFFICULTY_CONFIG = {
        Difficulty.EASY: {
            "targets_per_beat": (2, 4),
            "reach_radius": 1.5,
            "hand_alternation": 0.9,  # 90% alternating hands
            "dodge_probability": 0.0,
            "hold_probability": 0.05,
        },
        Difficulty.MEDIUM: {
            "targets_per_beat": (4, 6),
            "reach_radius": 2.0,
            "hand_alternation": 0.7,
            "dodge_probability": 0.05,
            "hold_probability": 0.1,
        },
        Difficulty.HARD: {
            "targets_per_beat": (6, 8),
            "reach_radius": 2.5,
            "hand_alternation": 0.5,
            "dodge_probability": 0.1,
            "hold_probability": 0.15,
        },
        Difficulty.EXPERT: {
            "targets_per_beat": (8, 12),
            "reach_radius": 3.0,
            "hand_alternation": 0.3,
            "dodge_probability": 0.15,
            "hold_probability": 0.2,
        },
    }

    def __init__(self, difficulty: Difficulty):
        self.difficulty = difficulty
        self.config = self.DIFFICULTY_CONFIG[difficulty]

    def generate(self, analysis: AudioAnalysis) -> BeatMap:
        """
        Generate a complete beat map from audio analysis.

        Args:
            analysis: AudioAnalysis output

        Returns:
            Complete BeatMap ready for Unity consumption
        """
        targets = []

        # Use onsets as primary target timing source
        onset_times = np.array(analysis.onset_times)
        onset_strengths = np.array(analysis.onset_strengths)

        # Filter out weak onsets for higher difficulties
        strength_threshold = 0.3 if self.difficulty == Difficulty.EXPERT else 0.2
        strong_indices = onset_strengths >= strength_threshold
        filtered_times = onset_times[strong_indices]
        filtered_strengths = onset_strengths[strong_indices]

        # Determine number of targets per onset
        min_targets, max_targets = self.config["targets_per_beat"]

        last_hand = None
        for time, strength in zip(filtered_times, filtered_strengths):
            # Scale target count by onset strength
            num_targets = int(min_targets + (max_targets - min_targets) * strength)

            # Generate spatial pattern for this beat
            pattern_targets = self._generate_pattern(
                time, num_targets, strength, last_hand=last_hand
            )
            targets.extend(pattern_targets)

            # Track last hand for alternation logic
            if pattern_targets:
                last_hand = pattern_targets[-1].hand

        # Sort by time
        targets.sort(key=lambda t: t.time)

        metadata = BeatMapMetadata(
            duration=analysis.duration,
            bpm=analysis.bpm,
            difficulty=self.difficulty,
            target_count=len(targets),
        )

        return BeatMap(metadata=metadata, targets=targets)

    def _generate_pattern(
        self, time: float, count: int, energy: float, last_hand: Hand | None
    ) -> list[Target]:
        """
        Generate a spatial pattern of targets for a single beat.

        Args:
            time: Timestamp for this beat
            count: Number of targets to generate
            energy: Audio energy level (0-1)
            last_hand: Previous hand used (for alternation)

        Returns:
            List of Target objects
        """
        targets = []
        radius = self.config["reach_radius"]

        # Choose pattern type based on count
        if count <= 2:
            pattern = self._linear_pattern(count, radius)
        elif count <= 4:
            pattern = self._arc_pattern(count, radius)
        else:
            pattern = self._circle_pattern(count, radius)

        for i, position in enumerate(pattern):
            # Determine target type
            rand = random.random()
            if rand < self.config["dodge_probability"]:
                target_type = TargetType.DODGE
                hand = Hand.BOTH
            elif rand < self.config["dodge_probability"] + self.config["hold_probability"]:
                target_type = TargetType.HOLD
                hand = self._choose_hand(last_hand)
            else:
                target_type = TargetType.HIT
                hand = self._choose_hand(last_hand)

            # Add slight time offset for multi-target patterns (chord rolls)
            time_offset = i * 0.05 if count > 4 else 0.0

            target = Target(
                time=time + time_offset,
                position=position,
                type=target_type,
                hand=hand,
                energy=energy,
                hold_duration=random.uniform(0.3, 0.8) if target_type == TargetType.HOLD else None,
            )
            targets.append(target)
            last_hand = hand

        return targets

    def _choose_hand(self, last_hand: Hand | None) -> Hand:
        """Choose hand with alternation logic"""
        if last_hand is None or random.random() > self.config["hand_alternation"]:
            return random.choice([Hand.LEFT, Hand.RIGHT])

        # Alternate
        return Hand.RIGHT if last_hand == Hand.LEFT else Hand.LEFT

    def _linear_pattern(self, count: int, radius: float) -> list[tuple[float, float, float]]:
        """Generate targets in a horizontal line"""
        positions = []
        spacing = radius / max(count, 1)
        for i in range(count):
            x = -radius / 2 + i * spacing
            y = 1.6  # Standing eye level
            z = 2.0  # Forward distance
            positions.append((x, y, z))
        return positions

    def _arc_pattern(self, count: int, radius: float) -> list[tuple[float, float, float]]:
        """Generate targets in a horizontal arc"""
        positions = []
        angle_span = 120  # degrees
        angle_step = angle_span / max(count - 1, 1)

        for i in range(count):
            angle = -angle_span / 2 + i * angle_step
            x = radius * sin(radians(angle))
            y = 1.6
            z = 2.0 + radius * (1 - cos(radians(angle))) * 0.3
            positions.append((x, y, z))
        return positions

    def _circle_pattern(self, count: int, radius: float) -> list[tuple[float, float, float]]:
        """Generate targets in a circle around the player"""
        positions = []
        angle_step = 360 / count

        for i in range(count):
            angle = i * angle_step
            x = radius * 0.7 * sin(radians(angle))
            y = 1.6 + radius * 0.3 * sin(radians(angle * 2))  # Vertical wave
            z = 2.0 + radius * 0.7 * cos(radians(angle))
            positions.append((x, y, z))
        return positions
