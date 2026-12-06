"""Run from the repository root with python -m examples.profile_streaming."""

import argparse
import csv
from collections.abc import Callable
from contextlib import closing
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import tracemalloc

from budget_app.service import CSV_COLUMNS, Ledger
from budget_app.storage import LedgerStore


def measure(label: str, operation: Callable[[], int]) -> None:
    started = perf_counter()
    count = operation()
    elapsed = perf_counter() - started

    tracemalloc.start()
    try:
        operation()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    print(f"{label:10} {count:>8,}건  {elapsed:7.3f}초  {peak / 1024**2:6.2f} MiB")


def main() -> None:
    parser = argparse.ArgumentParser(description="거래 스트리밍 프로파일")
    parser.add_argument("--rows", type=int, default=100_000)
    args = parser.parse_args()
    if args.rows < 1:
        parser.error("--rows는 양의 정수여야 합니다.")

    with TemporaryDirectory() as directory:
        folder = Path(directory)
        source = folder / "input.csv"
        with source.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(CSV_COLUMNS)
            writer.writerows(
                ("2026-01-15", "expense", "food", 15000, "점심", "meal,school")
                for _ in range(args.rows)
            )

        store = LedgerStore(folder / "ledger")
        ledger = Ledger(store)
        with store.session():
            # 두 번의 가져오기를 각각 빈 장부에서 시작한다.
            def import_rows() -> int:
                store.save_transactions(())
                return ledger.import_csv(source)

            def list_rows() -> int:
                with closing(store.transactions()) as rows:
                    return sum(1 for _ in islice(rows, 10))

            measure("import", import_rows)
            measure("list", list_rows)
            measure("search", lambda: sum(1 for _ in ledger.matching(category="food")))
            measure("export", lambda: ledger.export_csv(folder / "output.csv", "", "", "2026-01"))
            print(f"CSV {source.stat().st_size:,} B / JSONL {store.transactions_path.stat().st_size:,} B")


if __name__ == "__main__":
    main()
