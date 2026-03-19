# Architecture Overview

## System Design

```
┌──────────────────────────────────────────────────────────────┐
│                        Unity VR Client                        │
│  (Phantom Rack-style physics + XR Interaction Toolkit)       │
└───────────────────────────┬──────────────────────────────────┘
                            │ HTTP POST /analyze
                            │ (Audio file + difficulty)
                            ↓
┌──────────────────────────────────────────────────────────────┐
│                    FastAPI Server (Python)                    │
│  ┌────────────────────────────────────────────────────────┐  │
│  │              Audio Analysis Pipeline                    │  │
│  │  1. Load audio with librosa                            │  │
│  │  2. Onset detection (spectral flux)                    │  │
│  │  3. Beat tracking (dynamic programming)                │  │
│  │  4. Tempo estimation                                   │  │
│  │  5. Feature extraction (RMS, spectral centroid)        │  │
│  └────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────┐  │
│  │           Procedural Beat Map Generator                │  │
│  │  1. Filter onsets by strength threshold                │  │
│  │  2. Determine targets per beat (difficulty scaled)     │  │
│  │  3. Generate spatial patterns (linear/arc/circle)      │  │
│  │  4. Assign target types (hit/hold/dodge)               │  │
│  │  5. Apply hand alternation logic                       │  │
│  └────────────────────────────────────────────────────────┘  │
└───────────────────────────┬──────────────────────────────────┘
                            │ JSON beat map
                            ↓
┌──────────────────────────────────────────────────────────────┐
│                     Unity Runtime                             │
│  BeatMapLoader.cs:                                           │
│    - Spawns targets at correct world positions               │
│    - Schedules spawning based on audio playback time         │
│  VRTarget.cs:                                                │
│    - Handles collision detection with VR controllers         │
│    - Calculates timing accuracy                              │
│    - Triggers haptic feedback                                │
│  ScoreManager.cs:                                            │
│    - Tracks score, combo, accuracy                           │
└──────────────────────────────────────────────────────────────┘
```

## Key Algorithms

### Onset Detection
- Uses librosa's spectral flux algorithm
- Detects rapid energy increases in frequency bins
- Backtracking refinement for precise timing

### Beat Tracking
- Dynamic programming approach (Ellis 2007)
- Tempo estimation via autocorrelation
- Optional BPM quantization for musical alignment

### Spatial Pattern Generation
Three pattern types based on target density:
1. **Linear** (1-2 targets): Horizontal line
2. **Arc** (3-4 targets): 120° horizontal arc
3. **Circle** (5+ targets): Full 360° around player

Positions calculated in Unity world space:
- X: Horizontal spread (-3m to +3m)
- Y: Vertical (standing height ~1.6m ± 0.5m)
- Z: Forward distance (1.5m to 3m)

### Difficulty Scaling
Configurable per difficulty level:
- **Targets per beat**: Density of note patterns
- **Reach radius**: Maximum distance from player
- **Hand alternation**: Probability of alternating hands
- **Special target probability**: Dodge/hold frequency

## Data Flow

1. **Audio Upload** → FastAPI receives multipart form data
2. **Temp Storage** → File saved to /tmp with secure naming
3. **Librosa Analysis** → Mono conversion, onset detection, tempo estimation
4. **Feature Extraction** → RMS energy, spectral centroid, beat times
5. **Pattern Generation** → Procedural placement based on audio features
6. **JSON Serialization** → Pydantic models ensure type safety
7. **HTTP Response** → Client receives structured beat map
8. **Unity Parsing** → JsonUtility deserializes to C# classes
9. **Coroutine Scheduling** → Targets spawned based on audio time
10. **Hit Detection** → Physics triggers + timing validation

## Extension Points

### Adding New Pattern Types
Implement in `vr_beat_sync/generator.py`:
```python
def _wave_pattern(self, count, radius):
    """Vertical wave formation"""
    positions = []
    for i in range(count):
        x = -radius + (i * 2 * radius / count)
        y = 1.6 + 0.5 * sin(x * 2)
        z = 2.0
        positions.append((x, y, z))
    return positions
```

### Custom Audio Features
Extend `AudioAnalyzer` class:
```python
def extract_timbre(self, y, sr):
    """Extract MFCC for timbre-based mapping"""
    mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    return mfccs
```

### ML-Based Difficulty
Train a classifier on existing rhythm game maps:
```python
from sklearn.ensemble import RandomForestClassifier

def predict_difficulty(analysis: AudioAnalysis) -> Difficulty:
    features = extract_ml_features(analysis)
    return model.predict([features])[0]
```

## Performance Considerations

- **Audio Processing**: CPU-bound, ~3-5s for 3min song
- **Memory**: Peak ~200MB during analysis
- **Concurrency**: FastAPI async handlers, but librosa is sync
- **Caching**: Could add Redis for analyzed songs
- **Scaling**: Add Celery for background job processing

## Technology Choices

**Why librosa over essentia/aubio?**
- Better beat tracking accuracy
- Active maintenance and community
- Pure Python (easier deployment)

**Why FastAPI over Flask?**
- Native async support
- Automatic OpenAPI docs
- Pydantic validation built-in

**Why JSON over Protocol Buffers?**
- Unity JsonUtility compatibility
- Human-readable for debugging
- No schema compilation step

**Why local processing over cloud?**
- Aligns with self-hosted trend
- No API costs or rate limits
- Works offline
- Full algorithm control
