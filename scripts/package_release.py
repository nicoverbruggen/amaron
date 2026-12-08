"""Write reproducible release archives from a completed platform build."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
GROUPS = (
    ("Amaron", "ttf", "Amaron-", ".ttf"),
    ("Amaron_Text", "text", "AmaronText-", ".ttf"),
    ("Amaron_H", "hinted", "Amaron_H-", ".ttf"),
    ("Amaron_R", "relaxed", "Amaron_R-", ".ttf"),
    ("KF_Amaron", "kf", "KF_Amaron-", ".ttf"),
    ("Amaron_Web", "web", "Amaron-", ".woff2"),
)


def archive(name, entries):
    target = OUT / "release" / (name + ".zip")
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target.with_suffix(".tmp"), "w") as bundle:
        for path, dest in entries:
            info = zipfile.ZipInfo(dest)
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    target.with_suffix(".tmp").replace(target)


def main():
    license_entry = (ROOT / "LICENSE", "LICENSE.txt")
    for name, folder, prefix, extension in GROUPS:
        files = [OUT / folder / (prefix + style + extension)
                 for style in ("Regular", "Italic", "Bold", "BoldItalic")]
        archive(name, [(p, p.name) for p in files] + [license_entry])
    files = [OUT / "cpfont" / "Amaron" / f"Amaron_{size}.cpfont" for size in (12, 14, 16, 18)]
    archive("Amaron_CrossPoint", [(p, "Amaron/" + p.name) for p in files] +
            [license_entry])


if __name__ == "__main__":
    main()
