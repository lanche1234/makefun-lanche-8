"""Write entry.txt for "The Song on Repeat in Your Headphones the Longest"."""

import os
from pathlib import Path

# Radiohead - "Let Down" (OK Computer, 1997).
# Replay detail: the chorus line "One day I am gonna grow wings" and the high
# harmony vocal lifting over the circling guitar arpeggios underneath it.
ENTRY_LINE = (
    'Radiohead\'s "Let Down": headphones on, night bus home last winter, replaying '
    'the chorus where "One day I am gonna grow wings" lifts into the high second '
    "voice above the circling guitar."
)


def main() -> None:
    """Create MAKEFUN_OUTPUT_DIR (default /output) and write entry.txt as UTF-8."""
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.txt"

    # Encode directly to bytes so there is never a BOM, with one trailing LF.
    target.write_bytes(ENTRY_LINE.encode("utf-8") + b"\n")


if __name__ == "__main__":
    main()
