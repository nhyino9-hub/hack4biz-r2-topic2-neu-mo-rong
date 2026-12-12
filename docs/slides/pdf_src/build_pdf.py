"""Print the workshop deck with Edge and render one review image per page."""
from pathlib import Path
import subprocess
import os
import tempfile

import pymupdf


SOURCE = Path(__file__).resolve().parent
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
PDF = SOURCE.parent / "workshop_mentor.pdf"


def main():
    with tempfile.TemporaryDirectory(dir=SOURCE, ignore_cleanup_errors=True) as directory:
        work = Path(directory)
        draft = work / PDF.name
        subprocess.run(
            [str(EDGE), "--headless", "--disable-gpu", "--no-first-run",
             "--disable-extensions", "--no-pdf-header-footer",
             f"--user-data-dir={work / 'profile'}", f"--print-to-pdf={draft}",
             (SOURCE / "index.html").as_uri()],
            check=True, timeout=90,
        )
        previews = SOURCE / "preview"
        previews.mkdir(exist_ok=True)
        with pymupdf.open(draft) as document:
            assert len(document) == int(os.environ.get("SLIDES", "18")), "Unexpected page count"
            for number, page in enumerate(document, start=1):
                assert abs(page.rect.width - 960) < .1 and abs(page.rect.height - 540) < .1
                assert len(page.get_text()) > 150, "Expected selectable text"
                assert not page.get_images(), "Unexpected raster image"
                page.get_pixmap(dpi=96).save(previews / f"slide-{number:02}.png")
        draft.replace(PDF)
    print(PDF)


if __name__ == "__main__":
    main()
