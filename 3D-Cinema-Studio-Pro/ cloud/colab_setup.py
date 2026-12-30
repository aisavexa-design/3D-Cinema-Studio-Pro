import os
import shutil
import subprocess
import sys

def run(command):
    print("Running:", command)
    subprocess.run(command, shell=True, check=True)

def main():
    if shutil.which("apt-get") is None:
        raise RuntimeError("This setup expects a Debian-based environment.")

    run("apt-get update -qq")
    run("DEBIAN_FRONTEND=noninteractive apt-get install -y blender ffmpeg")

    print("\nChecking installations...")

    for program in ["blender", "ffmpeg", "ffprobe"]:
        path = shutil.which(program)

        if path is None:
            raise RuntimeError(program + " was not installed.")

        print(program, ":", path)

    subprocess.run(["blender", "--version"], check=True)
    subprocess.run(["ffmpeg", "-version"], check=True)

    if shutil.which("nvidia-smi"):
        subprocess.run(["nvidia-smi"], check=False)
    else:
        print("No NVIDIA GPU detected. CPU rendering may be used.")

    print("\nCloud setup complete.")

if __name__ == "__main__":
    main()
