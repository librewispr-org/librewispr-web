#!/usr/bin/env bash
# Cuts the three camera pictures out of the films. Put sprite.webm and cosmos.webm (480p, from Wikimedia Commons) into films/ first; see README.md.
set -euo pipefail
cd "$(dirname "$0")/films"
camera() {  # film, from, seconds, left edge, name: a few seconds, forwards and backwards, so that they can be repeated
  ffmpeg -loglevel error -y -ss "$2" -t "$3" -i "$1.webm" -an -filter_complex "[0:v]crop=480:270:$4:0,fps=24,scale=1280:720:flags=lanczos,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1" \
    -c:v mjpeg -q:v 3 -pix_fmt yuvj420p "$5.mjpeg"
}
camera sprite 103.6 2.2 155 ellie
camera sprite 100.15 3.0 62 rex
camera cosmos 320.75 3.0 218 victor
ffmpeg -loglevel error -y -i ellie.mjpeg -c:v libvpx-vp9 -b:v 0 -crf 24 -cpu-used 4 -row-mt 1 -pix_fmt yuv420p ellie-cam.webm
