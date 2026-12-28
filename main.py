"""Entry point for the make.fun one-line grilled cheese recipe bounty.

Writes a single, self-contained grilled cheese recipe sentence to
entry.txt inside MAKEFUN_OUTPUT_DIR (default: /output) as UTF-8 text.
"""

import os

ENTRY = (
    "Spread 1 tbsp butter outside two 1/2-inch sourdough slices, "
    "add 1 oz each grated sharp cheddar and Gruyere, and toast in a medium-low "
    "pan (300°F) 3 minutes covered, flipping 3 minutes uncovered."
)


def output_directory() -> str:
    """Return the configured output directory, falling back to /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main() -> None:
    """Create the output directory and write the exact recipe sentence."""
    out_dir = output_directory()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    # newline="\n" keeps LF line endings on every platform; no trailing newline.
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY)
    print(ENTRY)


if __name__ == "__main__":
    main()
