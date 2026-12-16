"""Render the SVG at four times its declared pixel size, including the bottom legend."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET


def render(source, executable=None):
    from PIL import Image
    drawing = ET.parse(source).getroot()
    width, height = int(drawing.get("width")), int(drawing.get("height"))
    chrome = executable or next((p for p in (
        shutil.which("chromium"), shutil.which("google-chrome"), shutil.which("chrome"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        if p and Path(p).is_file()), None)
    if not chrome:
        raise SystemExit("Use --chrome PATH to supply a Chrome or Chromium executable.")
    with tempfile.TemporaryDirectory() as temp:
        shot = Path(temp)/"proof.png"
        preview = Path(temp)/"workflow.svg"
        shutil.copyfile(source, preview)
        subprocess.run([chrome,"--headless","--disable-background-networking","--no-first-run",
                        f"--user-data-dir={temp}/profile", "--hide-scrollbars","--force-device-scale-factor=4",
                        f"--window-size={width},{height}",f"--screenshot={shot}", preview.as_uri()],check=True,timeout=45)
        with Image.open(shot) as im:
            if im.size != (4*width,4*height):
                raise ValueError(f"Unexpected render size {im.size}")
            im.convert("RGB").save(source.with_suffix(".png"),dpi=(384,384), optimize=True)
