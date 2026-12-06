import json
import os
from collections.abc import Generator, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, IO

from .models import LedgerError, Transaction

DEFAULT_CATEGORIES = ("food", "transport", "rent", "salary", "other")


@contextmanager
def atomic_writer(path: Path) -> Iterator[IO[str]]:
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
            yield temporary.file
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def read_rows(path: Path) -> Iterator[dict[str, Any]]:
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, 1):
            if line.strip():
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError("JSON 객체가 필요합니다.")
                except ValueError as error:
                    raise LedgerError(f"{path.name} {line_number}행을 읽을 수 없습니다.", "저장 파일의 JSONL 형식을 확인하세요.") from error
                yield row


def write_rows(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    with atomic_writer(path) as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")


class LedgerStore:
    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.transactions_path = folder / "transactions.jsonl"
        self.categories_path = folder / "categories.jsonl"
        self.budgets_path = folder / "budgets.jsonl"

    @contextmanager
    def session(self) -> Iterator[None]:
        self.folder.mkdir(parents=True, exist_ok=True)
        lock = self.folder / ".lock"
        try:
            lock.mkdir()
        except FileExistsError:
            raise LedgerError("저장 폴더를 다른 명령이 사용 중입니다.", "명령이 끝나면 다시 시도하세요. 강제 종료 후에는 실행 중인 명령이 없는지 확인한 뒤 .lock 폴더를 지우세요.") from None
        try:
            if not self.transactions_path.exists():
                write_rows(self.transactions_path, ())
            if not self.categories_path.exists():
                self.save_categories(set(DEFAULT_CATEGORIES))
            if not self.budgets_path.exists():
                self.save_budgets({})
            yield
        finally:
            lock.rmdir()

    def transactions(self) -> Generator[Transaction, None, None]:
        for row in read_rows(self.transactions_path):
            yield Transaction(**row)

    def save_transactions(self, transactions: Iterable[Transaction]) -> None:
        write_rows(self.transactions_path, (asdict(item) for item in transactions))

    def categories(self) -> set[str]:
        return {row["name"] for row in read_rows(self.categories_path)}

    def save_categories(self, categories: set[str]) -> None:
        write_rows(self.categories_path, ({"name": name} for name in sorted(categories)))

    def budgets(self) -> dict[str, int]:
        return {row["month"]: row["amount"] for row in read_rows(self.budgets_path)}

    def save_budgets(self, budgets: dict[str, int]) -> None:
        write_rows(self.budgets_path, (
            {"month": month, "amount": amount} for month, amount in sorted(budgets.items())
        ))
