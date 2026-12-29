"""Fetch the workbook and descriptors, or check a local workbook without training."""
import argparse
import hashlib
from pathlib import Path
import shutil
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
BOOK = DATA / "Dreher_and_Doyle_input_data.xlsx"
BOOK_URL = "https://raw.githubusercontent.com/rxn4chemistry/rxn_yields/master/data/Buchwald-Hartwig/" + BOOK.name
DFT_URL = "https://raw.githubusercontent.com/doylelab/rxnpredict/master"
ORIGINAL_SHA256 = "d7f318abfbb42eaadca482b1e9aa54540eeed60e0089b6a0eb4e75366c31ee2e"
TRAIN = {"FullCV_01": 2767, "FullCV_02": 2767, "FullCV_03": 2767,
         "Test1": 3057, "Test2": 3055, "Test3": 3058, "Test4": 3055}
COLUMNS = ["Ligand", "Additive", "Base", "Aryl halide", "Output"]


def fetch(url, target):
    if target.is_file():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(target.suffix + ".part")
    try:
        print("Getting", target.name)
        with urlopen(url, timeout=90) as response, partial.open("wb") as stream:
            shutil.copyfileobj(response, stream)
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)


def check(path):
    import pandas as pd
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print("SHA-256:", digest)
    if digest != ORIGINAL_SHA256:
        print("Notice: workbook bytes differ from the original run. Verify the source and row order.")
    with pd.ExcelFile(path, engine="openpyxl") as book:
        for name, cut in TRAIN.items():
            df = book.parse(name)[COLUMNS]
            if len(df) != 3955 or df.isna().any().any() or not df.Output.between(0, 100).all():
                raise ValueError(f"{name}: inspect row count, missing values or yield units")
            train, test = set(df.Additive[:cut]), set(df.Additive[cut:])
            expected = (17, 5, 0) if name.startswith("Test") else (22, 22, 22)
            if (len(train), len(test), len(train & test)) != expected:
                raise ValueError(f"{name}: unexpected additive split; preserve the workbook row order")
            print(f"{name:10} train {cut}, test {len(df)-cut}, shared additives {len(train & test)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="Skip all downloads")
    parser.add_argument("--workbook", type=Path, default=BOOK, help="Path for --check-only")
    args = parser.parse_args()
    if args.check_only:
        check(args.workbook)
        return
    if args.workbook != BOOK:
        parser.error("--workbook requires --check-only")
    fetch(BOOK_URL, BOOK)
    check(BOOK)
    for key in ("ligand", "additive", "base", "aryl_halide"):
        for rel in (f"R/{key}.csv", f"smiles/{key}-list.csv"):
            fetch(f"{DFT_URL}/{rel}", DATA / "dft" / rel)
    print("Next: prepare the trusted mol2vec model as described in README.md.")


if __name__ == "__main__":
    main()
