# yt-downloader

A small Python script that downloads YouTube videos (or just the audio as MP3) into your Downloads folder. It is a simple wrapper around [yt-dlp](https://github.com/yt-dlp/yt-dlp), so it also works with other sites that yt-dlp supports, such as X (Twitter), Instagram, Facebook, TikTok and Vimeo.
<img width="1032" height="548" alt="image" src="https://github.com/user-attachments/assets/93819193-9ff8-4085-abf5-92ac28f04ede" />
## Features

- Paste links interactively, or pass them on the command line
- Video as MP4 (H.264 + AAC, so it plays in QuickTime, on iPhones and on TVs). If a site only offers other formats, the script converts the file after downloading (needs ffmpeg)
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
python3 yt_download.py URL -c chrome      # use your logged-in browser session
```

Put links that contain `&` in quotes when passing them on the command line.

## Other sites (X, Instagram, Facebook, TikTok, Vimeo)

Paste a link from any of these sites the same way you would a YouTube link. Public videos often work with no extra setup. Instagram and Facebook often ask you to log in, and some posts only work that way. In that case, tell the script to use your logged-in browser session:

```
python3 yt_download.py --cookies-from-browser chrome
```

Supported browsers: chrome, firefox, safari, edge, brave, chromium, opera, vivaldi. Log in to the site in that browser first. The cookies stay on your computer and are only sent to the site you are downloading from. On macOS, Chrome may ask for Keychain access (click Allow), and Safari needs Full Disk Access for Terminal (System Settings → Privacy & Security).

Sites change often, so if a link stops working, update yt-dlp first.

## Troubleshooting

- **`yt-dlp is not installed`**: redo the setup step (and activate your virtual environment if you used one).
- **Downloads suddenly fail**: YouTube changes often. Update with `python3 -m pip install -U yt-dlp`.
- **"Login required" or a rate-limit message on Instagram or Facebook**: add `--cookies-from-browser chrome` (or your browser) and make sure you are logged in to the site in that browser.
- **Video won't open in QuickTime**: update to the latest version of this script and make sure ffmpeg is installed (`ffmpeg -version`). The script converts anything that isn't H.264/AAC after downloading. YouTube only offers H.264 up to 1080p, so quality stays at 1080p or lower.

## Disclaimer

Only download videos you own, that are licensed for reuse (for example Creative Commons), or that you otherwise have the right to save. Downloading content may violate the terms of YouTube or other platforms, or copyright law where you live. You are responsible for how you use this tool.

## License

MIT, see [LICENSE](LICENSE).
