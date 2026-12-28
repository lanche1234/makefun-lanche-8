"""Write a one-line pancake recipe to MAKEFUN_OUTPUT_DIR/entry.txt.

Pure standard library, compatible with Python 3.13 and the grader's
`python3 -P -s /bot/main.py` invocation (no local module imports).
"""

import os

# Single-sentence recipe (1-200 characters, one line, no trailing newline).
# Folding whipped white in after resting traps fresh air cells in relaxed batter.
ENTRY = (
    "Mix 2 cups flour to 1.5 cups buttermilk with 2 tsp baking powder, "
    "rest 15 minutes, fold in 1 whipped egg white to trap fresh air, "
    "then cook on a 350°F skillet, flip when bubbles break and stay open."
)


def main() -> None:
    """Create the output directory and write entry.txt as UTF-8 with LF endings."""
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)

    # Assert our own contract before writing so a bad edit fails loudly.
    if not ENTRY or "\n" in ENTRY or "\r" in ENTRY or not (1 <= len(ENTRY) <= 200):
        raise ValueError(f"ENTRY violates length/line rules: {len(ENTRY)} chars")

    entry_path = os.path.join(output_dir, "entry.txt")
    with open(entry_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY)

    print(ENTRY)


if __name__ == "__main__":
    main()
