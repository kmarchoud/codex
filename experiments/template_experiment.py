from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "data" / "input"
OUTPUT_DIR = ROOT / "data" / "generated"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    summary = [
        "AI exploration sandbox",
        f"Input directory: {INPUT_DIR}",
        f"Output directory: {OUTPUT_DIR}",
    ]

    output_path = OUTPUT_DIR / "template_experiment.txt"
    output_path.write_text("\n".join(summary) + "\n", encoding="utf-8")
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
