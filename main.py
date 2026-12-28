"""Offline entry generator for the broken umbrella excuse bounty."""

import os

ENTRY = "My tag promised rain protection, not wind resistance, so flipping inside out on the way to your nine o'clock was just me respecting the label."


def main() -> None:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")
    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY)
    print(ENTRY)


if __name__ == "__main__":
    main()
