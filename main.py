"""Write the single line spoken to an alarm clock to entry.txt."""

import os

LINE = "Give me four more minutes. Nine feels like quitting; four is a decision."


def main() -> None:
    if not (1 <= len(LINE) <= 160) or LINE != LINE.strip():
        raise ValueError("LINE must be 1..160 non-padded characters")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(LINE)

    print(LINE)


if __name__ == "__main__":
    main()
