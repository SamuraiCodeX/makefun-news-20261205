"""make.fun news-image entry: deterministic, no network.

Draws a 1024x1024 newspaper front page summarising world news on
5 December 2026 and writes it to /output/entry.png and /output/entry.jpg.

No network, no randomness, no timestamps: running twice writes
identical bytes. Uses only Pillow and the bundled DejaVu fonts.
Output is validated after writing: both files must be 1024x1024
and at most 1 MiB, otherwise the program exits non-zero.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1024, 1024

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR / "DejaVuSans.ttf"
SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(str(path), size)


# (headline, summary) in priority order, 5 December 2026.
NEWS = [
    ("US F-16 CRASHES NEAR STRAIT OF HORMUZ",
     "Fighter jet goes down; the pilot is rescued by a US unmanned drone boat off Oman."),
    ("RUSSIAN MISSILE HITS KYIV SHOPPING CENTRE",
     "Strike on the Oasis centre kills at least 4 people and wounds 12."),
    ("TUNNEL TRUCK FIRE KILLS 26 IN FUJIAN, CHINA",
     "Blaze in a highway tunnel leaves 26 people dead."),
    ("HOSTAGES SEIZED AT REKO DIQ MINE IN PAKISTAN",
     "Militants take about 30 hostages, including at least 2 Australians; 5 killed."),
    ("BLAST AT RUSSIAN NUCLEAR CENTRE IN SAROV",
     "Explosion at a nuclear research centre kills 5 people."),
    ("ABU DHABI PEACE TALKS END WITHOUT BREAKTHROUGH",
     "US-Russia-Ukraine talks stall; the US envoy heads on to Moscow and Dublin."),
    ("LAGARDE TO LEAVE ECB FOR WORLD ECONOMIC FORUM",
     "Christine Lagarde is to chair the World Economic Forum."),
    ("EU TO CURB SCRAP AND CRITICAL MINERALS EXPORTS",
     "Brussels prepares export curbs to cut dependence on China."),
    ("JOHN BOLTON SENTENCED TO 6 MONTHS IN PRISON",
     "Former US national security adviser jailed for retaining classified documents."),
    ("NVIDIA DELAYS QUARTERLY FILING",
     "Board investigates CEO Jensen Huang; the quarterly filing is postponed."),
]


def wrap(draw, text, fnt, max_width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def main():
    img = Image.new("RGB", (W, H), "#fdf6e3")
    d = ImageDraw.Draw(img)

    navy = "#1b2a4a"
    red = "#b91c1c"
    ink = "#1a1a1a"
    grey = "#555555"

    # Masthead
    d.rectangle([0, 0, W, 118], fill=navy)
    d.text((32, 14), "WORLD NEWS", font=font(SERIF_BOLD, 58), fill="white")
    d.text((32, 76), "SATURDAY 5 DECEMBER 2026  |  ONE IMAGE, TEN STORIES",
           font=font(SANS_BOLD, 20), fill="#ffd166")
    d.rectangle([0, 118, W, 124], fill=red)

    y = 140
    # Lead story, boxed
    d.rectangle([24, y, W - 24, y + 138], outline=red, width=4)
    d.text((40, y + 10), "1  LEAD STORY", font=font(SANS_BOLD, 20), fill=red)
    head, summ = NEWS[0]
    d.text((40, y + 38), head, font=font(SANS_BOLD, 27), fill=ink)
    for i, line in enumerate(wrap(d, summ, font(SANS, 20), W - 80)):
        d.text((40, y + 76 + i * 26), line, font=font(SANS, 20), fill=grey)

    y += 154
    # Remaining stories, numbered list
    for idx, (head, summ) in enumerate(NEWS[1:], start=2):
        # number badge
        d.ellipse([32, y + 4, 64, y + 36], fill=navy)
        label = str(idx)
        tw = d.textlength(label, font=font(SANS_BOLD, 20))
        d.text((48 - tw / 2, y + 8), label, font=font(SANS_BOLD, 20), fill="white")
        d.text((80, y), head, font=font(SANS_BOLD, 21), fill=ink)
        lines = wrap(d, summ, font(SANS, 18), W - 80 - 24)
        for i, line in enumerate(lines):
            d.text((80, y + 28 + i * 24), line, font=font(SANS, 18), fill=grey)
        y += 28 + len(lines) * 24 + 14
        d.line([80, y - 6, W - 32, y - 6], fill="#d8cdb4", width=1)

    # The day in numbers, filling the space below the list
    d.rectangle([24, y + 6, W - 24, y + 62], fill="#f3e9c8", outline="#d8cdb4")
    d.text((40, y + 14), "THE DAY IN NUMBERS",
           font=font(SANS_BOLD, 19), fill=red)
    d.text((40, y + 38),
           "26 killed in Fujian  |  ~30 hostages in Pakistan  |  5 killed in Sarov  |  4 killed in Kyiv  |  6 months for Bolton",
           font=font(SANS, 17), fill=ink)

    # Footer
    d.rectangle([0, H - 44, W, H], fill=navy)
    d.text((32, H - 34), "Sources: multiple wire and news reports, 5 December 2026.",
           font=font(SANS, 17), fill="white")

    out_dir = Path("/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    img.save(out_dir / "entry.png", format="PNG")
    img.save(out_dir / "entry.jpg", format="JPEG", quality=88)
    # NOTE (2026-12-05 fix): do NOT save a copy next to main.py — in the
    # grader the repository is mounted read-only at /bot, so writing there
    # fails and the whole run exits 1. Output goes to /output only.

    # Validate the output, like the 3 December v2 revision did.
    for name in ("entry.png", "entry.jpg"):
        path = out_dir / name
        data = path.read_bytes()
        if len(data) > 1 * 1024 * 1024:
            sys.exit(f"error: {name} is {len(data)} bytes, over the 1 MiB limit")
        with Image.open(path) as check:
            if check.size != (W, H):
                sys.exit(f"error: {name} is {check.size}, expected {(W, H)}")
        print(f"{name}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
