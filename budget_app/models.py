from dataclasses import dataclass
from datetime import date
from uuid import uuid4


class LedgerError(ValueError):
    def __init__(self, message: str, hint: str) -> None:
        super().__init__(message)
        self.hint = hint


def check_date(value: str) -> str:
    try:
        if date.fromisoformat(value).isoformat() == value:
            return value
    except ValueError:
        pass
    raise LedgerError("날짜가 올바르지 않습니다.", "YYYY-MM-DD 형식으로 입력하세요. 예: 2026-01-15")


def check_month(value: str) -> str:
    try:
        check_date(value + "-01")
    except LedgerError:
        raise LedgerError("월이 올바르지 않습니다.", "YYYY-MM 형식으로 입력하세요. 예: 2026-01") from None
    return value


def positive_int(value: str) -> int:
    try:
        if value.isascii() and value.isdecimal() and int(value) > 0:
            return int(value)
    except ValueError:
        pass
    raise LedgerError("양의 정수가 필요합니다.", "1 이상의 정수를 입력하세요. 예: 15000")


@dataclass
class Transaction:
    id: str
    date: str
    type: str
    category: str
    amount: int
    memo: str
    tags: list[str]

    @classmethod
    def from_input(
        cls, values: dict[str, str], categories: set[str], transaction_id: str = ""
    ) -> "Transaction":
        transaction_date = check_date(values["date"])
        kind = values["type"]
        category = values["category"]
        if kind not in ("income", "expense"):
            raise LedgerError("거래 유형이 올바르지 않습니다.", "income 또는 expense를 입력하세요.")
        if category not in categories:
            raise LedgerError(f"등록되지 않은 카테고리입니다: {category}", "category list 또는 category add를 실행하세요.")
        return cls(
            id=transaction_id or uuid4().hex,
            date=transaction_date,
            type=kind,
            category=category,
            amount=positive_int(values["amount"]),
            memo=values.get("memo", ""),
            tags=[tag.strip() for tag in values.get("tags", "").split(",") if tag.strip()],
        )

    def csv_row(self) -> dict[str, str]:
        return {
            "date": self.date,
            "type": self.type,
            "category": self.category,
            "amount": str(self.amount),
            "memo": self.memo,
            "tags": ",".join(self.tags),
        }
