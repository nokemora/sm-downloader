#!/usr/bin/env python3
"""
yt_download.py - download YouTube videos (or just the audio) into your Downloads folder.

Usage:
    python3 yt_download.py                    # interactive: paste links when asked
    python3 yt_download.py URL [URL ...]      # download one or more videos
    python3 yt_download.py URL --audio        # audio only, saved as MP3
    python3 yt_download.py URL -q 720         # cap video quality at 720p
    python3 yt_download.py URL --playlist     # download the whole playlist
    python3 yt_download.py URL -o ~/Videos    # save somewhere other than Downloads

Setup (once):
    python3 -m pip install -U yt-dlp

    If pip says "externally-managed-environment" (common with Homebrew Python),
    use a virtual environment instead:
        python3 -m venv .venv
        source .venv/bin/activate
        pip install -U yt-dlp

    ffmpeg (recommended, needed for 1080p and MP3):
        macOS:    brew install ffmpeg
        Windows:  winget install ffmpeg
        Linux:    sudo apt install ffmpeg

Only download videos you own, that are licensed for reuse, or that you
otherwise have the right to save.
"""

import argparse
import shutil
import sys
from pathlib import Path

try:
    import yt_dlp
    from yt_dlp.utils import DownloadError
except ImportError:
    sys.exit(
        "yt-dlp is not installed. Run this first:\n"
        "    python3 -m pip install -U yt-dlp"
    )

# Files are saved to ~/Downloads/<SUBFOLDER>. Set to "" to save directly in Downloads.
SUBFOLDER = "YouTube"


def downloads_folder() -> Path:
    """~/Downloads works on macOS, Windows and Linux."""
    folder = Path.home() / "Downloads"
    if SUBFOLDER:
        folder = folder / SUBFOLDER
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def build_options(out_dir: Path, audio_only: bool, max_height: int, playlist: bool) -> dict:
    has_ffmpeg = shutil.which("ffmpeg") is not None

    opts = {
        "outtmpl": str(out_dir / "%(title).150s [%(id)s].%(ext)s"),
        "noplaylist": not playlist,
        "retries": 5,
    }

    if audio_only:
        opts["format"] = "bestaudio/best"
        if has_ffmpeg:
            opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        else:
            print("Note: ffmpeg not found, so audio is saved in its original "
                  "format (m4a/webm) instead of MP3.")
    elif has_ffmpeg:
        h = max_height
        # Prefer H.264 video + AAC audio: it plays in QuickTime, iPhones, TVs, etc.
        # (YouTube only offers H.264 up to 1080p; higher qualities use VP9/AV1.)
        opts["format"] = (
            f"bv*[height<={h}][vcodec^=avc1]+ba[acodec^=mp4a]/"
            f"bv*[height<={h}]+ba/"
            f"b[height<={h}]/best"
        )
        opts["merge_output_format"] = "mp4"
    else:
        h = max_height
        print("Note: ffmpeg not found, so video is limited to the best "
              "single-file quality (usually up to 720p).")
        opts["format"] = f"b[height<={h}][ext=mp4]/b[height<={h}]/best"

    return opts


def read_links_interactively() -> list:
    print("Paste a YouTube link and press Enter.")
    print("When you're done, press Enter on an empty line to start.\n")
    links = []
    while True:
        line = input(f"Link {len(links) + 1}: ").strip()
        if not line:
            break
        links.append(line)
    return links


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download YouTube videos into your Downloads folder."
    )
    parser.add_argument("urls", nargs="*", help="one or more YouTube links")
    parser.add_argument("-a", "--audio", action="store_true",
                        help="download audio only (MP3)")
    parser.add_argument("-q", "--quality", type=int, default=1080, metavar="HEIGHT",
                        help="maximum video height, e.g. 480, 720, 1080, 2160 (default: 1080)")
    parser.add_argument("-p", "--playlist", action="store_true",
                        help="if the link is part of a playlist, download the whole playlist")
    parser.add_argument("-o", "--output", type=Path, default=None,
                        help="output folder (default: ~/Downloads/YouTube)")
    args = parser.parse_args()

    urls = args.urls
    audio = args.audio

    if not urls:
        try:
            urls = read_links_interactively()
            if urls and not audio:
                answer = input("Audio only (MP3)? [y/N]: ").strip().lower()
                audio = answer in ("y", "yes")
        except (EOFError, KeyboardInterrupt):
            print()
            return 1

    if not urls:
        print("No links given.")
        return 1

    out_dir = args.output.expanduser() if args.output else downloads_folder()
    out_dir.mkdir(parents=True, exist_ok=True)

    opts = build_options(out_dir, audio, args.quality, args.playlist)

    failed = []
    with yt_dlp.YoutubeDL(opts) as ydl:
        for url in urls:
            try:
                ydl.download([url])
            except DownloadError as err:
                print(f"\nFailed: {url}\n  {err}\n")
                failed.append(url)
            except KeyboardInterrupt:
                print("\nStopped.")
                return 130

    done = len(urls) - len(failed)
    print(f"\nDone: {done}/{len(urls)} downloaded to {out_dir}")

    if failed:
        print("If downloads keep failing, update yt-dlp (YouTube changes often):")
        print("    python3 -m pip install -U yt-dlp")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
