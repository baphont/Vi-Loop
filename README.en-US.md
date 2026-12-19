# Vi-Loop and Vi-iLoop | Video loops and slideshows

Vi-Loop calculates how many times to repeat a clip for a target duration. It can keep the original speed or adjust it to fit. Vi-iLoop turns a sequence of images into a slideshow using the display time you set. Both tools export MP4 videos.

[繁體中文（台灣）](README.md) · **English (US)** · [日本語](README.ja-JP.md)

![Vi-Loop](docs/vi-banner.svg)

## Windows x64 downloads

v1.2.3　·　[Vi-Loop.exe](https://github.com/baphont/Vi-Loop/releases/download/v1.2.3/Vi-Loop.exe)　·　[Vi-iLoop.exe](https://github.com/baphont/Vi-Loop/releases/download/v1.2.3/Vi-iLoop.exe)

## Vi-Loop · Repeat a video

1. Click **Choose video** and enter the total duration in seconds.
2. **Adjust speed to match duration** changes playback speed. **Whole loops at original speed** keeps the speed and uses the nearest whole number of plays. The result can be longer or shorter than requested.
3. Click **Export loop** and choose a new MP4 filename.

## Vi-iLoop · Make a slideshow

1. Click **Add images**. Move individual images up or down, or reverse the entire list.
2. Set the time per image and the total duration. The list repeats as needed. The last slide uses only the time left.
3. Choose **Fit with black bars** to keep every edge or **Crop to fill** to trim the edges. Check the aspect ratio and click **Export video**.

Keep the original aspect ratio or choose 16:9, 9:16, 1:1, 4:3 or 21:9. Transparent areas appear black. The output is a 24 fps MP4.

## Output and limits

Choose a new name. Existing files are preserved. Vi-Loop uses the first video and audio tracks. Short clips with a constant frame rate work best. Variable frame rates, HDR, long videos and multichannel audio have limited testing.

At original speed the app tries to copy compatible H.264 video directly. It aligns repeated audio and encodes it as AAC. Re-encoding supports CPU and NVIDIA NVENC. Auto tests the encoder first. Set `VI_FFMPEG` to the path of FFmpeg 7.1 to use a specific copy.

## Window controls and previews

At startup, the app uses your Windows display language. It supports Traditional Chinese, English and Japanese. Other languages default to English.

Drag the top bar to move the window, double-click to maximize or restore it, or right-click for the window menu. Click × to close. Switch themes at the bottom left.

| Dark | Light · Hojicha |
| --- | --- |
| ![Vi-Loop dark](docs/en-US/preview-dark.png) | ![Vi-Loop light](docs/en-US/preview-light.png) |
| ![Vi-iLoop dark](docs/en-US/vi-iloop-dark.png) | ![Vi-iLoop light](docs/en-US/vi-iloop-light.png) |

## First launch on Windows

Open the Windows x64 EXE directly. It includes Python. The first launch after each download or update can take a moment while the app unpacks its files to `%LOCALAPPDATA%\JC.WORK\Runtime`. Later launches reuse those files.

## Interface font

[WAAKU Fold](fonts/README.md) SemiBold 600 is bundled with the app. It works offline without a separate font installation. Keep the copyright notice and [SIL OFL 1.1 license](fonts/OFL.txt) with the font when redistributing it.

## Run from source

[Download source ZIP](https://github.com/baphont/Vi-Loop/archive/refs/heads/main.zip)

The ZIP contains source files. Extract it, open PowerShell in the project folder and use Python 3.11 to install the dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Vi-Loop · `.\.venv\Scripts\python.exe Vi-VLoop.py`

Vi-iLoop · `.\.venv\Scripts\python.exe Vi-iLoop.py`

Check frame counts and overwrite protection · `.\.venv\Scripts\python.exe test_loop.py`

## Build the Windows x64 EXE

```powershell
.\.venv\Scripts\python.exe -m pip install "pyinstaller>=6,<7" Pillow
.\.venv\Scripts\python.exe build.py
```

[Tori Kira · JC.WAAKU](https://link.jc-factory.net/)
