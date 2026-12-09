# yt-downloader

A small Python script that downloads YouTube videos (or just the audio as MP3) into your Downloads folder. It is a simple wrapper around [yt-dlp](https://github.com/yt-dlp/yt-dlp).
<img width="1032" height="548" alt="image" src="https://github.com/user-attachments/assets/93819193-9ff8-4085-abf5-92ac28f04ede" />

## Features

- Paste links interactively, or pass them on the command line
- Video as MP4 (H.264 + AAC, so it plays in QuickTime, on iPhones and on TVs)
- Audio-only mode (MP3)
- Quality cap (`-q 720`), playlist support, custom output folder
- Saves to `~/Downloads/YouTube` by default (change `SUBFOLDER` at the top of the script)
- Tested on macOS; written to work on Windows and Linux too

## Setup

1. Install Python 3 and yt-dlp:

   ```
   python3 -m pip install -U yt-dlp
   ```

   (or `pip install -r requirements.txt`). On Windows, use `python` or `py` instead of `python3` in every command below.

   If pip shows `externally-managed-environment` (common with Homebrew Python), use a virtual environment:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -U yt-dlp
   ```

2. Install [ffmpeg](https://ffmpeg.org/) (needed for 1080p and MP3):

   | System  | Command                  |
   |---------|--------------------------|
   | macOS   | `brew install ffmpeg`    |
   | Windows | `winget install ffmpeg`  |
   | Linux   | `sudo apt install ffmpeg`|

   The script still works without ffmpeg, but video is limited to about 720p and there is no MP3 conversion.

## Usage

```
python3 yt_download.py                    # interactive: paste links when asked
python3 yt_download.py URL                # one video (up to 1080p)
python3 yt_download.py URL1 URL2          # several videos
python3 yt_download.py URL --audio        # MP3 only
python3 yt_download.py URL -q 720         # cap quality at 720p
python3 yt_download.py URL --playlist     # whole playlist
python3 yt_download.py URL -o ~/Videos    # different folder
```

Put links that contain `&` in quotes when passing them on the command line.

## Troubleshooting

- **`yt-dlp is not installed`**: redo the setup step (and activate your virtual environment if you used one).
- **Downloads suddenly fail**: YouTube changes often. Update with `python3 -m pip install -U yt-dlp`.
- **Video won't open in QuickTime**: use the default quality (1080 or lower). YouTube only offers H.264 up to 1080p; higher qualities use VP9/AV1, which QuickTime can't play.

## Disclaimer

Only download videos you own, that are licensed for reuse (for example Creative Commons), or that you otherwise have the right to save. Downloading content may violate YouTube's Terms of Service or copyright law where you live. You are responsible for how you use this tool.

## License

MIT, see [LICENSE](LICENSE).
