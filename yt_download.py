#!/usr/bin/env python3
"""
yt_download.py - download videos (or just the audio) into your Downloads folder.
Works with YouTube and the other sites yt-dlp supports, such as X, Instagram,
Facebook, TikTok and Vimeo.

Usage:
    python3 yt_download.py                    # interactive: paste links when asked
    python3 yt_download.py URL [URL ...]      # download one or more videos
    python3 yt_download.py URL --audio        # audio only, saved as MP3
    python3 yt_download.py URL -q 720         # cap video quality at 720p
    python3 yt_download.py URL --playlist     # download the whole playlist
    python3 yt_download.py URL -o ~/Videos    # save somewhere other than Downloads
    python3 yt_download.py URL -c chrome      # use your logged-in browser session
                                              # (Instagram, Facebook, private videos)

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
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import yt_dlp
    from yt_dlp.postprocessor import PostProcessor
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


def probe_streams(path: Path):
    """Return the list of streams in a media file (needs ffprobe), or None on failure."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_type,codec_name,pix_fmt", "-of", "json", str(path)],
            capture_output=True, text=True, check=True,
        )
        return json.loads(result.stdout).get("streams", [])
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


class QuickTimeFix(PostProcessor):
    """After a video is downloaded, make sure it is an MP4 with H.264 video and AAC audio,
    so it plays in QuickTime, on iPhones and on TVs. Files that already are stay untouched."""

    def run(self, info):
        path = Path(info["filepath"])
        if not path.exists():
            return [], info

        streams = probe_streams(path)
        if streams is None:
            return [], info

        video = next((s for s in streams if s.get("codec_type") == "video"), None)
        audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
        video_ok = video is None or (video.get("codec_name") == "h264"
                                     and video.get("pix_fmt") == "yuv420p")
        audio_ok = audio is None or audio.get("codec_name") == "aac"
        target = path.with_suffix(".mp4")

        if video_ok and audio_ok and path == target:
            return [], info

        self.to_screen("Converting to H.264/AAC so it plays in QuickTime "
                       "(this can take a minute)...")
        tmp = path.with_name(path.stem + ".qt-tmp.mp4")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(path)]
        cmd += (["-c:v", "copy"] if video_ok else
                ["-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p"])
        cmd += ["-c:a", "copy"] if audio_ok else ["-c:a", "aac", "-b:a", "192k"]
        cmd += ["-movflags", "+faststart", str(tmp)]

        try:
            subprocess.run(cmd, check=True)
            os.replace(tmp, target)
            if target != path:
                path.unlink()
                info["filepath"] = str(target)
        except (OSError, subprocess.CalledProcessError):
            self.report_warning("Could not convert the video, so the original file was kept.")
            tmp.unlink(missing_ok=True)
        return [], info


def build_options(out_dir: Path, audio_only: bool, max_height: int, playlist: bool,
                  cookies_browser=None) -> dict:
    has_ffmpeg = shutil.which("ffmpeg") is not None

    opts = {
        "outtmpl": str(out_dir / "%(title).150s [%(id)s].%(ext)s"),
        "noplaylist": not playlist,
        "retries": 5,
    }

    if cookies_browser:
        # Reads the session from your own browser, on your own computer.
        opts["cookiesfrombrowser"] = (cookies_browser,)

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
        # Prefer H.264 video + AAC audio (plays in QuickTime, iPhones, TVs). "res" is the
        # shorter side of the video, so the quality cap also works for vertical videos
        # (Instagram, TikTok, Shorts). YouTube only offers H.264 up to 1080p. If a site has
        # nothing better, QuickTimeFix converts the file after the download.
        opts["format"] = "bv*+ba/b"
        opts["format_sort"] = ["vcodec:h264", f"res:{max_height}", "acodec:aac"]
        opts["merge_output_format"] = "mp4"
    else:
        print("Note: ffmpeg not found, so video is limited to the best "
              "single-file quality (usually up to 720p).")
        opts["format"] = "b"
        opts["format_sort"] = ["vcodec:h264", f"res:{max_height}", "ext:mp4"]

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
        description="Download videos from YouTube and other sites into your Downloads folder."
    )
    parser.add_argument("urls", nargs="*", help="one or more YouTube links")
    parser.add_argument("-a", "--audio", action="store_true",
                        help="download audio only (MP3)")
    parser.add_argument("-q", "--quality", type=int, default=1080, metavar="HEIGHT",
                        help="maximum video resolution, e.g. 480, 720, 1080 (default: 1080). "
                             "H.264 on YouTube tops out at 1080")
    parser.add_argument("-p", "--playlist", action="store_true",
                        help="if the link is part of a playlist, download the whole playlist")
    parser.add_argument("-o", "--output", type=Path, default=None,
                        help="output folder (default: ~/Downloads/YouTube)")
    parser.add_argument("-c", "--cookies-from-browser", metavar="BROWSER",
                        choices=["chrome", "firefox", "safari", "edge", "brave",
                                 "chromium", "opera", "vivaldi"],
                        help="use your logged-in session from this browser "
                             "(helps with Instagram, Facebook, private or age-restricted videos)")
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

    opts = build_options(out_dir, audio, args.quality, args.playlist,
                         args.cookies_from_browser)

    failed = []
    with yt_dlp.YoutubeDL(opts) as ydl:
        if not audio and shutil.which("ffmpeg") and shutil.which("ffprobe"):
            ydl.add_post_processor(QuickTimeFix(), when="post_process")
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
        if not args.cookies_from_browser:
            print("If the site asks you to log in (common with Instagram and Facebook),")
            print("retry with your browser session, for example:  --cookies-from-browser chrome")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
