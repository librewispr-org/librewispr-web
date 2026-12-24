"""Cuts the recording: cut.py light|dark. Leaves out most of the talking and the time the notes take, and changes nothing else."""
import json
import subprocess
import sys
from pathlib import Path

W, look = Path(__file__).resolve().parent, sys.argv[1]
out = Path(sys.argv[2]) if len(sys.argv) > 2 else W / f"out-{look}"
at = dict(json.loads((out / "events.json").read_text()))
FADE = 0.3
start, stop = at["start"], at["stop"]
parts = [(start - 1.6, start + 9.5), (start + 25.6, start + 32.6), (stop - 1.2, stop + 3.4), (at["written"] - 0.4, at["end"] - 0.3)]  # from, to
graph, last, long = "", "", 0.0
for i, (a, b) in enumerate(parts):
    graph += f"[{i}:v]setpts=PTS-STARTPTS,fps=24,format=yuv420p,settb=1/24[p{i}];"
    if i:
        graph += f"[{last}][p{i}]xfade=duration={FADE}:offset={long - FADE:.2f}[x{i}];"
    last, long = f"x{i}" if i else "p0", long + b - a - (FADE if i else 0)
graph += f"[{last}]scale=1760:-2:flags=lanczos,format=yuv420p[v]"
print(f"{long:.1f} s, {round(at['written'] - at['stop'])} s of waiting left out")
# Each part is opened by itself. With one input for all of them, ffmpeg keeps every picture in memory until its part is due: 11 GB.
inputs = [x for a, b in parts for x in ("-ss", f"{a:.2f}", "-t", f"{b - a:.2f}", "-i", str(out / "film.mkv"))]
common = ["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[v]", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "37", "-row-mt", "1", "-tile-columns", "2", "-g", "240", "-an", "-map_metadata", "-1"]
for n in (1, 2):
    subprocess.run([*common, "-pass", str(n), "-passlogfile", str(out / "pass"), "-cpu-used", "4" if n == 1 else "2", *(["-f", "null", "-"] if n == 1 else [str(W / f"call-{look}.webm")])], check=True)
# The still picture: a while into the call.
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start + 21), "-i", str(out / "film.mkv"), "-frames:v", "1", str(out / "still.png")], check=True)
subprocess.run(["cwebp", "-quiet", "-m", "6", "-q", "88", "-sharp_yuv", "-metadata", "none", "-resize", "1760", "0", str(out / "still.png"), "-o", str(W / f"call-{look}.webp")], check=True)
