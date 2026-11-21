"""Punto de entrada: ``uv run omnistay-synth --hotels 3 --days 540 --seed 42``."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera historial sintético de OmniStay")
    parser.add_argument("--hotels", type=int, default=3)
    parser.add_argument("--days", type=int, default=540)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="ml/data/synthetic")
    args = parser.parse_args()
    print(f"Pendiente: generar {args.hotels} hoteles x {args.days} días en {args.out}")


if __name__ == "__main__":
    main()
