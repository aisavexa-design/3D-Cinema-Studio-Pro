import argparse
import json
import shutil
import subprocess
from pathlib import Path

def run(command):
    subprocess.run(command, check=True)

def probe_duration(audio):
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio)
        ],
        capture_output=True,
        text=True,
        check=True
    )
    return float(result.stdout.strip())

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--blend", required=True)
    parser.add_argument("--output", default="output")
    parser.add_argument("--audio", default=None)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, required=True)
    parser.add_argument("--fps", type=int, default=24)

    args = parser.parse_args()

    blend = Path(args.blend).resolve()
    output = Path(args.output).resolve()
    frames = output / "frames"
    frames.mkdir(parents=True, exist_ok=True)

    if not blend.is_file():
        raise FileNotFoundError(blend)

    if shutil.which("blender") is None:
        raise RuntimeError("Blender is not installed.")

    if shutil.which("ffmpeg") is None:
        raise RuntimeError("FFmpeg is not installed.")

    if args.end < args.start:
        raise ValueError("End frame must be greater than start frame.")

    status_file = output / "render_status.json"

    status = {
        "project": blend.name,
        "start_frame": args.start,
        "end_frame": args.end,
        "fps": args.fps,
        "completed_frames": [],
        "status": "rendering"
    }

    def save_status():
        status_file.write_text(
            json.dumps(status, indent=2),
            encoding="utf-8"
        )

    save_status()

    total = args.end - args.start + 1

    for index, frame in enumerate(
        range(args.start, args.end + 1), start=1
    ):
        image = frames / f"frame_{frame:04d}.png"

        if image.exists() and image.stat().st_size > 1000:
            print(f"[{index}/{total}] Existing frame: {frame}")
        else:
            print(f"[{index}/{total}] Rendering frame: {frame}")

            run([
                "blender",
                "-b",
                str(blend),
                "-o",
                str(frames / "frame_"),
                "-F",
                "PNG",
                "-f",
                str(frame)
            ])

        if not image.exists() or image.stat().st_size <= 1000:
            raise RuntimeError(f"Missing or invalid frame {frame}")

        status["completed_frames"].append(frame)
        save_status()

    video = output / "final_video.mp4"

    command = [
        "ffmpeg",
        "-y",
        "-framerate", str(args.fps),
        "-start_number", str(args.start),
        "-i", str(frames / "frame_%04d.png")
    ]

    if args.audio:
        audio = Path(args.audio).resolve()

        if not audio.is_file():
            raise FileNotFoundError(audio)

        duration = probe_duration(audio)
        video_duration = total / args.fps

        print("Voiceover duration:", duration)
        print("Video duration:", video_duration)

        if abs(duration - video_duration) > 0.5:
            print("WARNING: Audio/video duration mismatch.")
            print("Review the scene timeline before final delivery.")

        command += ["-i", str(audio)]
        command += [
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:a", "aac",
            "-b:a", "320k"
        ]
    else:
        command += ["-an"]

    command += [
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-r", str(args.fps),
        "-movflags", "+faststart",
        str(video)
    ]

    run(command)

    status["status"] = "completed"
    status["video"] = str(video)
    save_status()

    print("\nRendering completed.")
    print("Output:", video)

if __name__ == "__main__":
    main()
