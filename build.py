"""Writes cogore.ankiaddon, the file that AnkiWeb and Tools > Add-ons take."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parent
with ZipFile(root / "cogore.ankiaddon", "w", ZIP_DEFLATED) as package:
    for path in sorted((root / "addon").iterdir()):
        if path.is_file():
            package.write(path, path.name)
    package.write(root / "LICENSE", "LICENSE")
    print(*package.namelist(), sep="\n")
