"""Step 0.1 / 0.2 check: python -m packtwin.check_setup

Reports package versions and whether the four NASA files are in data/raw/.
"""
from importlib import import_module
from pathlib import Path

PACKAGES = ["numpy", "scipy", "pandas", "matplotlib", "sklearn", "pymoo", "streamlit"]
CELLS = ["B0005", "B0006", "B0007", "B0018"]


def main() -> int:
    ok = True
    print("Packages")
    for name in PACKAGES:
        try:
            mod = import_module(name)
            print(f"  ok       {name} {getattr(mod, '__version__', '')}")
        except ImportError:
            print(f"  MISSING  {name}   -> pip install -r requirements.txt")
            ok = False

    raw = Path(__file__).resolve().parents[2] / "data" / "raw"
    print(f"\nNASA files in {raw}")
    for cell in CELLS:
        found = list(raw.rglob(f"{cell}.mat"))
        if found:
            print(f"  ok       {found[0].relative_to(raw)}")
        else:
            print(f"  MISSING  {cell}.mat  (step 0.2: unzip the NASA battery data here)")
            ok = False

    print("\nAll set." if ok else "\nFix the items marked MISSING, then run this again.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
