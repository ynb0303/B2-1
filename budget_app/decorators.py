import csv
import os
import sys
from collections.abc import Callable
from functools import wraps
from time import perf_counter

from .models import LedgerError

Command = Callable[[], int]


def handle_errors(command: Command) -> Command:
    @wraps(command)
    def run() -> int:
        try:
            return command()
        except LedgerError as error:
            print(f"[오류] {error}\n[힌트] {error.hint}", file=sys.stderr)
        except PermissionError as error:
            print(f"[오류] {error}\n[힌트] 저장 폴더와 대상 파일의 접근 권한을 확인하세요.", file=sys.stderr)
        except OSError as error:
            print(f"[오류] {error}\n[힌트] 파일 경로와 디스크 상태를 확인하세요.", file=sys.stderr)
        except (csv.Error, UnicodeError) as error:
            print(f"[오류] {error}\n[힌트] 파일 인코딩(UTF-8)과 형식을 확인하세요.", file=sys.stderr)
        except (KeyError, TypeError, ValueError) as error:
            print(f"[오류] {error}\n[힌트] 저장 데이터의 필드와 값 형식을 확인하세요.", file=sys.stderr)
        except (EOFError, KeyboardInterrupt):
            print("\n[오류] 입력이 중단되었습니다.\n[힌트] 명령을 다시 실행하세요.", file=sys.stderr)
        return 1

    return run


def log_execution(command: Command) -> Command:
    @wraps(command)
    def run() -> int:
        if os.getenv("BUDGET_APP_TRACE") != "1":
            return command()

        print("[로그] 명령 시작", file=sys.stderr)
        try:
            code = command()
        except SystemExit as error:
            print(f"[로그] 명령 종료 (코드 {error.code})", file=sys.stderr)
            raise
        except BaseException:
            print("[로그] 명령 중단", file=sys.stderr)
            raise
        print(f"[로그] 명령 종료 (코드 {code})", file=sys.stderr)
        return code

    return run


def measure_execution_time(command: Command) -> Command:
    @wraps(command)
    def run() -> int:
        if os.getenv("BUDGET_APP_TRACE") != "1":
            return command()

        started = perf_counter()
        try:
            return command()
        finally:
            elapsed = perf_counter() - started
            print(f"[시간] {elapsed:.3f}초", file=sys.stderr)

    return run
