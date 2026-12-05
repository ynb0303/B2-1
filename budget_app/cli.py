import argparse
import csv
import sys
from collections.abc import Callable, Iterable
from contextlib import closing
from functools import wraps
from itertools import islice
from pathlib import Path

from .models import LedgerError, Transaction, check_date, check_month, positive_int
from .service import Ledger
from .storage import LedgerStore

FIELDS = ("date", "type", "category", "amount", "memo", "tags")


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise LedgerError(message, f"{self.prog} --help로 사용법을 확인하세요.")


def handle_errors(command: Callable[[], int]) -> Callable[[], int]:
    @wraps(command)
    def run() -> int:
        try:
            return command()
        except LedgerError as error:
            print(f"[오류] {error}\n[힌트] {error.hint}", file=sys.stderr)
        except (OSError, csv.Error, UnicodeError, KeyError, TypeError, ValueError) as error:
            print(f"[오류] {error}\n[힌트] 파일 경로, 접근 권한, 저장 형식을 확인하세요.", file=sys.stderr)
        except (EOFError, KeyboardInterrupt):
            print("\n[오류] 입력이 중단되었습니다.\n[힌트] 명령을 다시 실행하세요.", file=sys.stderr)
        return 1

    return run


def build_parser() -> Parser:
    parser = Parser(description="나만의 용돈 기입장", allow_abbrev=False)
    parser.add_argument("--data-dir", type=Path, default=Path("data"), help="저장 폴더 (기본값 data)")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("add", help="거래 추가")
    listing = commands.add_parser("list", help="최신 거래 목록", allow_abbrev=False)
    listing.add_argument("--limit", default="10")

    search = commands.add_parser("search", help="거래 검색", allow_abbrev=False)
    search.add_argument("--from", dest="start", default="")
    search.add_argument("--to", dest="end", default="")
    search.add_argument("--category", default="")
    search.add_argument("--type", choices=("income", "expense"), default="")
    search.add_argument("--q", default="")
    search.add_argument("--tag", default="")

    update = commands.add_parser("update", help="옵션으로 거래 수정", allow_abbrev=False)
    update.add_argument("--id", required=True)
    for field in FIELDS:
        update.add_argument("--" + field)
    delete = commands.add_parser("delete", help="거래 삭제", allow_abbrev=False)
    delete.add_argument("--id", required=True)

    summary = commands.add_parser("summary", help="월별 요약", allow_abbrev=False)
    summary.add_argument("--month", required=True)
    summary.add_argument("--top", default="3")

    budget = commands.add_parser("budget", help="월 예산 설정과 조회")
    budget_commands = budget.add_subparsers(dest="action", required=True)
    setting = budget_commands.add_parser("set", help="월 예산 저장", allow_abbrev=False)
    setting.add_argument("--month", required=True)
    setting.add_argument("--amount", required=True)
    getting = budget_commands.add_parser("get", help="월 예산 조회", allow_abbrev=False)
    getting.add_argument("--month", required=True)

    category = commands.add_parser("category", help="카테고리 관리")
    category_commands = category.add_subparsers(dest="action", required=True)
    category_commands.add_parser("add", help="카테고리 추가")
    category_commands.add_parser("list", help="카테고리 목록")
    category_commands.add_parser("remove", help="카테고리 삭제")

    importing = commands.add_parser("import", help="CSV에서 가져오기", allow_abbrev=False)
    importing.add_argument("--from", dest="path", type=Path, required=True)
    exporting = commands.add_parser("export", help="월 또는 기간을 골라 CSV 저장", allow_abbrev=False)
    exporting.add_argument("--out", type=Path, required=True)
    exporting.add_argument("--month", default="")
    exporting.add_argument("--from", dest="start", default="")
    exporting.add_argument("--to", dest="end", default="")
    return parser


def check_range(start: str, end: str) -> None:
    if start:
        check_date(start)
    if end:
        check_date(end)
    if start and end and start > end:
        raise LedgerError("시작일이 종료일보다 늦습니다.", "--from과 --to 날짜를 확인하세요.")


def print_transactions(transactions: Iterable[Transaction]) -> None:
    found = False
    for item in transactions:
        if not found:
            print(f"{'ID':32} | {'DATE':10} | {'TYPE':7} | {'CATEGORY':12} | {'AMOUNT':>10} | MEMO | TAGS")
            found = True
        memo = item.memo.replace("\r", "\\r").replace("\n", "\\n")
        print(f"{item.id:32} | {item.date:10} | {item.type:7} | {item.category:12} | {item.amount:>10,} | {memo} | {', '.join(item.tags)}")
    if not found:
        print("거래 데이터 없음")


def add_interactively(ledger: Ledger) -> None:
    categories = ledger.store.categories()
    if not categories:
        raise LedgerError("등록된 카테고리가 없습니다.", "category add로 먼저 카테고리를 등록하세요.")
    fields = {
        "date": input("날짜 (YYYY-MM-DD): ").strip(),
        "type": input("유형 (income/expense): ").strip(),
        "category": input(f"카테고리 ({', '.join(sorted(categories))}): ").strip(),
        "amount": input("금액 (양의 정수): ").strip(),
        "memo": input("메모 (선택): "),
        "tags": input("태그 (쉼표로 구분, 선택): "),
    }
    item = ledger.add(fields)
    print(f"[저장 완료] id={item.id}")


def print_summary(ledger: Ledger, month: str, top: int) -> None:
    income, expenses, categories = ledger.summary(month)
    if not income and not expenses:
        print(f"{month} 거래 데이터 없음")
    print(f"총 수입: {income:,}원\n총 지출: {expenses:,}원\n잔액: {income - expenses:,}원")
    budget = ledger.store.budgets().get(month)
    if budget is not None:
        print(f"예산: {budget:,}원 (사용률 {expenses / budget:.1%})")
        if expenses > budget:
            print(f"[경고] 월 예산을 {expenses - budget:,}원 초과했습니다.")
    print(f"카테고리별 지출 TOP {top}")
    ranking = sorted(categories.items(), key=lambda pair: (-pair[1], pair[0]))
    for rank, (name, amount) in enumerate(ranking[:top], 1):
        print(f"{rank}) {name} {amount:,}원")
    if not ranking:
        print("지출 데이터 없음")


def manage_category(ledger: Ledger, action: str) -> None:
    if action == "list":
        categories = sorted(ledger.store.categories())
        for name in categories:
            print(f"- {name}")
        if not categories:
            print("등록된 카테고리 없음")
    else:
        name = input("카테고리명: ").strip()
        if action == "add":
            ledger.add_category(name)
            print(f"[저장 완료] category={name}")
        else:
            ledger.remove_category(name)
            print(f"[삭제 완료] category={name}")


def manage_budget(ledger: Ledger, args: argparse.Namespace) -> None:
    month = check_month(args.month)
    budgets = ledger.store.budgets()
    if args.action == "set":
        budgets[month] = positive_int(args.amount)
        ledger.store.save_budgets(budgets)
        print(f"[저장 완료] {month} 예산 {budgets[month]:,}원")
    elif month in budgets:
        print(f"{month} 예산: {budgets[month]:,}원")
    else:
        print(f"{month} 설정된 예산 없음")


def run_command(ledger: Ledger, args: argparse.Namespace) -> None:
    if args.command == "add":
        add_interactively(ledger)
    elif args.command == "list":
        limit = positive_int(args.limit)
        with closing(ledger.store.transactions()) as transactions:
            print_transactions(islice(transactions, limit))
    elif args.command == "search":
        check_range(args.start, args.end)
        print_transactions(ledger.matching(args.start, args.end, category=args.category,
                                            kind=args.type, query=args.q, tag=args.tag))
    elif args.command == "summary":
        print_summary(ledger, check_month(args.month), positive_int(args.top))
    elif args.command == "budget":
        manage_budget(ledger, args)
    elif args.command == "category":
        manage_category(ledger, args.action)
    elif args.command == "update":
        changes = {field: getattr(args, field) for field in FIELDS if getattr(args, field) is not None}
        if not changes:
            raise LedgerError("수정할 항목이 없습니다.", "update --help로 수정 옵션을 확인하세요.")
        ledger.update(args.id, changes)
        print(f"[수정 완료] id={args.id}")
    elif args.command == "delete":
        ledger.delete(args.id)
        print(f"[삭제 완료] id={args.id}")
    elif args.command == "import":
        count = ledger.import_csv(args.path)
        print(f"[완료] 가져온 거래 {count}건")
    elif args.command == "export":
        check_range(args.start, args.end)
        if args.month:
            check_month(args.month)
        if bool(args.start) != bool(args.end) or not (args.month or args.start):
            raise LedgerError("내보낼 월 또는 기간이 필요합니다.", "--month 또는 --from과 --to를 함께 지정하세요.")
        count = ledger.export_csv(args.out, args.start, args.end, args.month)
        print(f"[완료] {args.out}에 거래 {count}건 저장")


@handle_errors
def main() -> int:
    args = build_parser().parse_args()
    store = LedgerStore(args.data_dir)
    with store.session():
        run_command(Ledger(store), args)
    return 0
