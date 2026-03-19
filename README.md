# local-vr-beat-sync

Auto-generate playable VR rhythm game levels from any audio file. Drop in an MP3, get instant beat-synced gameplay with physics-based targets and procedural difficulty scaling.

## What is this?

local-vr-beat-sync is a self-hosted VR rhythm game engine that bridges audio analysis and immersive gameplay. It uses onset detection and energy analysis to procedurally generate beat maps from raw audio, then serves them to Unity VR applications via a simple REST API. No cloud dependencies, no manual chart creation—just your audio file and instant playable content.

## Features

- **Procedural beat map generation** — Analyzes audio onset times and energy to create synchronized targets
- **Physics-based targeting** — Targets spawn in 3D space with realistic momentum and collision
- **Multi-difficulty scaling** — Automatically adjusts density, speed, and spatial complexity
- **Local-first architecture** — Run entirely on-device; no external API calls required
- **Unity integration ready** — Drop-in C# components for VR score tracking and target management
- **Docker deployment** — Containerized API server for easy scaling
- **REST API** — Simple endpoints for analysis, generation, and level serving

## Quick Start

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd local-vr-beat-sync

# Install Python dependencies
pip install -e .

# Run tests
pytest
```

### Docker

```bash
# Build and run with Docker Compose
docker-compose up

# Server runs on http://localhost:8000
```

## Usage

### Python API

```python
from vr_beat_sync.analyzer import AudioAnalyzer
from vr_beat_sync.generator import BeatMapGenerator

# Analyze audio
analyzer = AudioAnalyzer()
analysis = analyzer.analyze("path/to/track.mp3")

# Generate beat map
generator = BeatMapGenerator()
beat_map = generator.generate(analysis, difficulty="hard")

# Inspect results
print(f"Detected {len(beat_map.targets)} targets")
print(f"BPM: {beat_map.bpm}")
```

### REST API

```bash
# Analyze audio file
curl -X POST http://localhost:8000/analyze \
  -F "file=@track.mp3"

# Generate beat map (returns JSON)
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"audio_path": "track.mp3", "difficulty": "medium"}'

# Stream beat map to VR client
curl http://localhost:8000/beatmap/<id>
```

### Unity Integration

Import the C# components from `unity-integration/`:

```csharp
// Load beat map into VR scene
BeatMapLoader loader = gameObject.AddComponent<BeatMapLoader>();
loader.LoadFromAPI("http://localhost:8000/beatmap/track-id");

// Track player score
ScoreManager scoreManager = gameObject.AddComponent<ScoreManager>();
scoreManager.OnTargetHit += (target) => Debug.Log($"Hit! +{target.points}");
```

See `examples/` for full cURL and Python test scripts.

## Tech Stack

- **Audio Analysis**: librosa, soundfile
- **Backend**: FastAPI, Pydantic
- **Testing**: pytest
- **Deployment**: Docker, Docker Compose
- **VR Integration**: Unity C#
- **Database**: JSON-based beatmap serialization

## Documentation

- **ARCHITECTURE.md** — System design, component overview, and data flow
- **OVERVIEW.md** — Feature roadmap and research context
- **examples/** — Ready-to-run integration examples

## License

MIT