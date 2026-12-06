import csv
from collections.abc import Generator
from contextlib import closing
from heapq import merge
from pathlib import Path

from .models import LedgerError, Transaction
from .storage import LedgerStore, atomic_writer

CSV_COLUMNS = ("date", "type", "category", "amount", "memo", "tags")


def transaction_date(transaction: Transaction) -> str:
    return transaction.date


class Ledger:
    def __init__(self, store: LedgerStore) -> None:
        self.store = store

    def add(self, fields: dict[str, str]) -> Transaction:
        item = Transaction.from_input(fields, self.store.categories())
        self.insert([item], self.store.transactions())
        return item

    def insert(self, items: list[Transaction], existing: Generator[Transaction, None, None]) -> None:
        # 날짜가 같은 경우 새 거래를 먼저 기록한다.
        items.sort(key=transaction_date, reverse=True)
        with closing(existing):
            self.store.save_transactions(merge(items, existing, key=transaction_date, reverse=True))

    def matching(
        self, start: str = "", end: str = "", month: str = "",
        category: str = "", kind: str = "", query: str = "", tag: str = "",
    ) -> Generator[Transaction, None, None]:
        with closing(self.store.transactions()) as transactions:
            for item in transactions:
                if start and item.date < start or end and item.date > end:
                    continue
                if month and not item.date.startswith(month + "-"):
                    continue
                if category and item.category != category or kind and item.type != kind:
                    continue
                if query and query.casefold() not in item.memo.casefold():
                    continue
                if tag and tag not in item.tags:
                    continue
                yield item

    def find(self, transaction_id: str) -> Transaction:
        with closing(self.store.transactions()) as transactions:
            for item in transactions:
                if item.id == transaction_id:
                    return item
        raise LedgerError(f"거래 ID를 찾을 수 없습니다: {transaction_id}", "list에서 ID를 확인하세요.")

    def without(self, transaction_id: str) -> Generator[Transaction, None, None]:
        with closing(self.store.transactions()) as transactions:
            for item in transactions:
                if item.id != transaction_id:
                    yield item

    def update(self, transaction_id: str, changes: dict[str, str]) -> None:
        fields = self.find(transaction_id).csv_row()
        fields.update(changes)
        item = Transaction.from_input(fields, self.store.categories(), transaction_id)
        self.insert([item], self.without(transaction_id))

    def delete(self, transaction_id: str) -> None:
        self.find(transaction_id)
        with closing(self.without(transaction_id)) as remaining:
            self.store.save_transactions(remaining)

    def summary(self, month: str) -> tuple[int, int, dict[str, int]]:
        income = 0
        expenses = 0
        by_category: dict[str, int] = {}
        for item in self.matching(month=month):
            if item.type == "income":
                income += item.amount
            else:
                expenses += item.amount
                by_category[item.category] = by_category.get(item.category, 0) + item.amount
        return income, expenses, by_category

    def add_category(self, name: str) -> None:
        categories = self.store.categories()
        if not name or name in categories:
            raise LedgerError("빈 이름이거나 이미 등록된 카테고리입니다.", "새 카테고리 이름을 입력하세요.")
        categories.add(name)
        self.store.save_categories(categories)

    def remove_category(self, name: str) -> None:
        categories = self.store.categories()
        if name not in categories:
            raise LedgerError("등록되지 않은 카테고리입니다.", "category list에서 이름을 확인하세요.")
        with closing(self.matching(category=name)) as matches:
            if next(matches, None) is not None:
                raise LedgerError("사용 중인 카테고리입니다.", "해당 거래의 카테고리를 수정하거나 거래를 삭제하세요.")
        categories.remove(name)
        self.store.save_categories(categories)

    def import_csv(self, path: Path) -> int:
        categories = self.store.categories()
        items = []
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, strict=True)
            try:
                headers = next(reader, [])
                if not set(CSV_COLUMNS[:4]).issubset(headers) or len(set(headers)) != len(headers):
                    raise LedgerError("CSV 헤더가 올바르지 않습니다.", "date,type,category,amount 열을 한 번씩 넣으세요.")
                for values in reader:
                    if not values:
                        continue
                    try:
                        if len(values) != len(headers):
                            raise LedgerError("열 개수가 헤더와 다릅니다.", "쉼표가 있는 값은 큰따옴표로 감싸세요.")
                        row = dict(zip(headers, values))
                        items.append(Transaction.from_input(row, categories))
                    except LedgerError as error:
                        raise LedgerError(f"CSV {reader.line_num}행: {error}", error.hint) from error
            except csv.Error as error:
                raise LedgerError(
                    f"CSV {reader.line_num}행까지 읽는 중 형식 오류가 발생했습니다: {error}",
                    "쉼표와 큰따옴표를 확인한 뒤 파일 전체를 다시 가져오세요.",
                ) from error
        if items:
            self.insert(items, self.store.transactions())
        return len(items)

    def export_csv(self, path: Path, start: str, end: str, month: str) -> int:
        protected = (self.store.transactions_path, self.store.categories_path, self.store.budgets_path)
        if path.resolve() in {item.resolve() for item in protected}:
            raise LedgerError("내부 저장 파일에 내보낼 수 없습니다.", "별도의 CSV 경로를 지정하세요.")
        count = 0
        with atomic_writer(path) as output:
            writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS)
            writer.writeheader()
            for item in self.matching(start=start, end=end, month=month):
                writer.writerow(item.csv_row())
                count += 1
        return count
