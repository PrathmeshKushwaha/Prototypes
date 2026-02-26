import os
import subprocess

def assemble_video(frames_dir="outputs/frames/", output_file="outputs/videos/animated_diagram.mp4", fps=2):
    """
    Assemble PNG frames into MP4 using ffmpeg.
    fps=2 → slow educational flow (adjustable)
    """
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    # ffmpeg command
    cmd = [
        "ffmpeg",
        "-y",  # overwrite
        "-framerate", str(fps),
        "-i", os.path.join(frames_dir, "frame_%03d.png"),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        output_file
    ]

    subprocess.run(cmd, check=True)
    return output_file
