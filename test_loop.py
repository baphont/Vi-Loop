"""Offline regression checks for the two Vi-Loop programs."""
import os
import runpy
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PIL import Image
from PySide6.QtWidgets import QApplication
from vi_runtime import encode, process

ROOT = Path(__file__).resolve().parent
photos = runpy.run_path(str(ROOT / "Vi-iLoop.py"))["SimpleVideoCreator"]
video = runpy.run_path(str(ROOT / "Vi-VLoop.py"))


class LoopTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def frames(self, file):
        r = process(["-loglevel", "error", "-i", file, "-an", "-vf", "scale=1:1",
                     "-pix_fmt", "rgb24", "-fps_mode", "passthrough",
                     "-f", "framemd5", "-"])
        self.assertEqual(r.returncode, 0, r.stderr)
        return [s.split(",")[-1] for s in r.stdout.splitlines() if s and s[0] != "#"]

    def test_windows(self):
        app = QApplication.instance() or QApplication([])
        for cls in (photos, video["ViVLoop"]):
            win = cls()
            win.show()
            app.processEvents()
            self.assertFalse(win.windowIcon().isNull())
            win.close()

    def test_partial_slide_and_existing_output(self):
        files = []
        for color in ["red", "lime", "blue"]:
            path = self.folder / (color + ".png")
            Image.new("RGB", (320, 180), color).save(path)
            files.append(str(path))
        dest = self.folder / "輪播 12 秒.mp4"
        photos.render(files, 5, 12, None, False, dest, 1)
        frames = self.frames(dest)
        self.assertEqual(len(frames), 288)
        self.assertEqual(len(set(frames)), 3)
        self.assertEqual([frames.count(frames[k]) for k in [0, 120, 240]], [120, 120, 48])
        old = dest.read_bytes()
        with self.assertRaises(FileExistsError):
            photos.render(files, 5, 2, None, False, dest, 1)
        self.assertEqual(dest.read_bytes(), old)
        short = self.folder / "short.mp4"
        photos.render(files, 5, 2, None, False, short, 1)
        self.assertEqual(len(self.frames(short)), 48)

    def test_video_with_audio(self):
        src = self.folder / "測試 1 秒.mp4"
        encode(["-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=1",
                "-f", "lavfi", "-i", "sine=duration=1:frequency=440",
                "-c:v", "libx264", "-c:a", "aac"], src)
        three = self.folder / "three.mp4"
        video["render"](src, three, 3, False, 1)
        self.assertEqual(self.frames(three), self.frames(src) * 3)
        self.assertAlmostEqual(video["get_video_info"](three)[0], 3., delta=.02)
        for native, seconds in [(True, 6), (False, 5)]:
            dest = self.folder / f"loop-{seconds}.mp4"
            video["render"](three, dest, 5, native, 1)
            self.assertEqual(len(self.frames(dest)), 24 * seconds)
            duration, audio, _, _ = video["get_video_info"](dest)
            self.assertTrue(audio)
            self.assertAlmostEqual(duration, seconds, delta=.03)


if __name__ == "__main__":
    unittest.main()
