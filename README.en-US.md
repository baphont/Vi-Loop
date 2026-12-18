[繁體中文（台灣）](README.md) · **English (US)** · [日本語](README.ja-JP.md)

# Vi-Loop｜JC.WAAKU

Turn stills into a slideshow or loop a clip to fit a soundtrack.

The app follows your system display language. It supports Traditional Chinese (Taiwan), US English, and Japanese. Other languages default to English.

![Vi-Loop](docs/vi-banner.svg)

[Download the source code](https://github.com/baphont/Vi-Loop/archive/refs/heads/main.zip) · [More tools](https://link.jc-factory.net/)

| Input | Script | How it fills the requested duration |
| --- | --- | --- |
| One or more images | `Vi-iLoop.py` | Repeat the sequence, shortening the last slide if necessary. |
| One video | `Vi-VLoop.py` | Repeat the entire clip at its original speed or adjust the speed to fit. |

> [!NOTE]
> **The EXE takes longer to start the first time.** On first launch and after each update, the app extracts the required components to `%LOCALAPPDATA%\JC.WORK\Runtime`. Later launches reuse those local files without extracting them again.
>
> The single-file Windows x64 EXE runs without a separate installation of Python or FreeCAD. Only follow the Python and dependency setup instructions below if you run from source.

## Window controls

Drag the empty space at the top to move the window. Double-click there to maximize or restore it, or right-click for the window menu. Use × to close the app and the buttons at the bottom left to change themes.

| Dark · Original | Light · Hojicha |
| --- | --- |
| ![Vi-Loop dark](docs/en-US/preview-dark.png) | ![Vi-Loop light](docs/en-US/preview-light.png) |
| ![Vi-iLoop dark](docs/en-US/vi-iloop-dark.png) | ![Vi-iLoop light](docs/en-US/vi-iloop-light.png) |

## Run from source

Extract the project, open Windows PowerShell in the project folder, and use Python 3.11 to create a virtual environment. Run this once.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

Start the slideshow tool with `.\.venv\Scripts\python.exe Vi-iLoop.py` or the video looper with `.\.venv\Scripts\python.exe Vi-VLoop.py`.

## Vi-iLoop · Slideshows

Set the time per slide and the total duration. Six photos at five seconds each will play twice in a one-minute video.

- Move images up or down, or reverse the entire sequence.
- Choose 16:9, 9:16, 1:1, 4:3, 21:9, or the original aspect ratio.
- Transparent PNGs are composited over the background before conversion to JPEG for encoding.
- Fit the entire image with black bars to keep text near the edges visible. Choose a centered crop to fill the frame.

> [!TIP]
> At five seconds per image, a 12-second video shows the first three slides for 5, 5, and 2 seconds. A two-second video uses only the first slide. Output runs at 24 fps.

## Vi-Loop · Video loops

Choose a clip, enter the target duration in seconds, and export the loop. Vi-Loop keeps the beginning and end of every pass.

For a three-second source and a five-second target, matching the duration plays two full passes at 1.2× speed. Keeping the original speed produces two passes totaling six seconds. Use the latter when the original rhythm matters.

## Output and limitations

- At the original speed, the app copies compatible H.264 video directly when possible. It aligns repeated audio tracks and re-encodes them as AAC to reduce drift at the joins.
- Select CPU or NVIDIA for re-encoding. Automatic mode tests NVENC before using it. To specify an FFmpeg 7.1 executable, set `VI_FFMPEG` to its full path.
- Choose a new MP4 filename. Existing files are preserved.
- Short, constant-frame-rate clips are recommended. The app uses the first video and audio tracks. Variable frame rates, HDR, long videos, and multichannel audio have limited test coverage.

Run the synthetic tests to check frame counts and overwrite protection.

~~~powershell
.\.venv\Scripts\python.exe test_loop.py
~~~

[Tori Kira · More tools](https://link.jc-factory.net/)

To build a Windows x64 EXE, install the dependencies above and run

```powershell
python -m pip install "pyinstaller>=6,<7" Pillow
python build.py
```
