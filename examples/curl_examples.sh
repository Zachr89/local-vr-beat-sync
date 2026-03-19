#!/bin/bash
# Example curl commands for testing the API

# 1. Health check
echo "=== Health Check ==="
curl http://localhost:8000/health
echo -e "\n"

# 2. Analyze audio file (replace with your file path)
echo "=== Analyze Audio ==="
curl -X POST http://localhost:8000/analyze \
  -F "file=@/path/to/your/song.mp3" \
  -F "difficulty=medium" \
  -o beatmap.json

echo "Beat map saved to beatmap.json"
echo -e "\n"

# 3. Analyze with custom BPM
echo "=== Analyze with Custom BPM ==="
curl -X POST http://localhost:8000/analyze \
  -F "file=@/path/to/your/song.mp3" \
  -F "difficulty=hard" \
  -F "target_bpm=140" \
  -o beatmap_140bpm.json

echo "Beat map saved to beatmap_140bpm.json"
