import argparse
import json
from pathlib import Path
from datetime import datetime, timezone

FOLDERS = [
    "assets/characters",
    "assets/environments",
    "assets/materials",
    "assets/textures",
    "scenes",
    "audio",
    "renders/frames",
    "renders/previews",
    "exports",
    "checkpoints"
]

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--name",
        default="my-3d-explainer"
    )

    parser.add_argument(
        "--output",
        default="projects"
    )

    args = parser.parse_args()

    root = Path(args.output).resolve() / args.name
    root.mkdir(parents=True, exist_ok=True)

    for folder in FOLDERS:
        (root / folder).mkdir(
            parents=True,
            exist_ok=True
        )

    manifest = {
        "project_name": args.name,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "resolution": [1080, 1920],
        "fps": 24,
        "render_engine": "CYCLES",
        "target_samples": 128,
        "text_policy": "NO_VISIBLE_TEXT",
        "production_status": "pre-production",
        "scenes": [],
        "completed_scenes": []
    }

    path = root / "manifest.json"

    path.write_text(
        json.dumps(manifest, indent=4),
        encoding="utf-8"
    )

    print("Project created:", root)
    print("Manifest:", path)

if __name__ == "__main__":
    main()
