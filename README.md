# 나만의 용돈 기입장

터미널에서 용돈과 지출을 기록하고, 월별로 얼마를 썼는지 확인하는 Python 프로그램입니다.

## 실행 방법

Python 3.10 이상에서 동작합니다. Python 표준 라이브러리만 사용합니다. 저장소 폴더에서 다음 명령을 실행하세요.

```bash
python --version
python -m budget_app --help
python -m budget_app add
python -m budget_app list --limit 5
```

`add`를 실행하면 날짜, 유형, 카테고리, 금액, 메모, 태그 순서로 입력합니다. 예를 들어 `2026-01-15`, `expense`, `food`, `15000`, `점심`, `meal,school`을 한 줄씩 입력합니다. 메모와 태그는 엔터로 건너뛸 수 있습니다. 저장 후 표시되는 거래 ID는 수정과 삭제에 사용합니다.

모든 명령에 `--help`를 붙일 수 있습니다. 예를 들어 `python -m budget_app budget set --help`로 예산 설정 방법을 확인할 수 있습니다.

## 주요 명령

| 기능 | 명령 |
| --- | --- |
| 거래 추가 | `python -m budget_app add` |
| 최신 거래 조회 | `python -m budget_app list --limit 5` |
| 거래 검색 | `python -m budget_app search --from 2026-01-01 --to 2026-01-31 --category food --type expense --q 점심 --tag meal` |
| 월별 요약 | `python -m budget_app summary --month 2026-01 --top 3` |
| 예산 설정 | `python -m budget_app budget set --month 2026-01 --amount 100000` |
| 예산 조회 | `python -m budget_app budget get --month 2026-01` |
| 카테고리 목록 | `python -m budget_app category list` |
| 카테고리 추가 | `python -m budget_app category add` |
| 카테고리 삭제 | `python -m budget_app category remove` |
| 거래 수정 | `python -m budget_app update --id 거래ID --amount 12000 --memo "점심 할인"` |
| 거래 삭제 | `python -m budget_app delete --id 거래ID` |
| 월별 내보내기 | `python -m budget_app export --out january.csv --month 2026-01` |
| 기간 내보내기 | `python -m budget_app export --out period.csv --from 2026-01-01 --to 2026-02-15` |
| CSV 가져오기 | `python -m budget_app import --from january.csv` |

`list`의 기본 조회 개수는 10건입니다. 최신순의 기준은 거래 날짜이며 같은 날짜에 추가한 거래는 새로 저장한 항목이 먼저 나옵니다. 검색 조건은 필요한 것만 입력하면 됩니다. 입력한 조건을 모두 만족하는 거래를 찾습니다. 날짜 범위는 시작일과 종료일을 포함합니다. 메모 검색은 대소문자 구분 없이 부분 일치하고 태그는 값 전체가 일치해야 합니다.

`update`는 옵션 방식입니다. `--id`와 바꿀 항목을 한 가지 이상 지정합니다. 수정 옵션은 `--date`, `--type`, `--category`, `--amount`, `--memo`, `--tags`입니다. 메모나 태그를 지우려면 `--memo ""` 또는 `--tags ""`를 사용합니다. 태그를 새로 입력하면 해당 거래의 태그 목록을 바꿉니다.

카테고리를 추가하거나 삭제할 때는 명령 실행 후 이름을 입력합니다. 해당 카테고리를 사용 중인 거래가 있으면 삭제를 막습니다. 월별 요약에서 지출 순위는 기본 3개까지 표시하고, 예산을 설정한 달에는 사용률과 초과 경고도 확인할 수 있습니다.

## 저장 파일

저장 위치는 명령을 실행한 폴더 기준 `./data`입니다. `--data-dir`은 명령 앞에 붙입니다.

```bash
python -m budget_app --data-dir demo-data list
```

| 파일 | 형식과 예시 |
| --- | --- |
| `transactions.jsonl` | 거래 한 건을 JSON 한 줄로 저장. `{"id":"...","date":"2026-01-15","type":"expense","category":"food","amount":15000,"memo":"점심","tags":["meal"]}` |
| `categories.jsonl` | 카테고리 이름을 한 줄씩 저장. `{"name":"food"}` |
| `budgets.jsonl` | 월과 예산을 한 줄씩 저장. `{"month":"2026-01","amount":100000}` |

처음 실행하면 세 파일을 생성합니다. 카테고리 파일을 처음 만들 때 `food`, `transport`, `rent`, `salary`, `other`를 넣습니다. 모든 카테고리를 삭제해 목록이 비어 있으면 `category add`로 먼저 등록합니다.

거래 파일은 날짜 내림차순으로 유지합니다. `list`는 필요한 건수까지만 읽고, `search`는 한 줄씩 검사해 조건에 맞으면 출력합니다. 거래를 바꿀 때는 새 내용을 같은 폴더의 임시 파일에 쓴 뒤 교체합니다. 명령 실행 중 저장 폴더에 `.lock`이 생기며 정상 종료 시 자동으로 지워집니다. 강제 종료 후 남았다면 실행 중인 가계부 명령이 없는 것을 확인한 뒤 빈 `.lock` 폴더를 지우면 됩니다. 정상 종료 코드는 0이며 처리된 오류는 원인과 해결 힌트를 표준 오류에 출력하고 코드 1로 종료합니다.

## CSV 가져오기와 내보내기

CSV 파일은 UTF-8로 저장하고 첫 줄에 헤더를 넣습니다. 기본 카테고리 외의 이름을 가져오려면 미리 등록합니다.

| 열 | 필수 | 값 |
| --- | --- | --- |
| `date` | 예 | YYYY-MM-DD |
| `type` | 예 | income 또는 expense |
| `category` | 예 | 등록된 카테고리 이름 |
| `amount` | 예 | 쉼표 없는 양의 정수 |
| `memo` | 선택 | 메모 |
| `tags` | 선택 | 쉼표로 구분한 태그 |

```csv
date,type,category,amount,memo,tags
2026-01-15,expense,food,15000,점심,"meal,school"
2026-01-05,income,salary,50000,1월 용돈,
```

쉼표가 들어간 메모나 태그는 큰따옴표로 감쌉니다. `import`는 CSV 안의 모든 행을 검증한 뒤 반영하며, 오류가 있으면 해당 파일의 거래를 전부 취소합니다. 같은 파일을 다시 가져오면 새 ID가 붙은 거래가 추가됩니다. `export`는 `--month` 또는 `--from`과 `--to` 쌍을 요구합니다. 두 조건을 같이 쓰면 교집합만 내보냅니다. 명령은 처리 건수를 출력합니다.

## 코드 구성

| 파일 | 역할 |
| --- | --- |
| `budget_app/__main__.py` | `python -m budget_app` 진입점 |
| `budget_app/cli.py` | 명령어와 입력 처리, 결과 출력 |
| `budget_app/decorators.py` | 공통 오류 처리, 실행 로그, 시간 계측 |
| `budget_app/models.py` | 거래 데이터 클래스와 날짜·금액 등 입력 검증 |
| `budget_app/storage.py` | JSONL 스트리밍 읽기와 임시 파일 교체 |
| `budget_app/service.py` | 거래 추가·검색·수정·삭제, 월별 집계, 카테고리, CSV 처리 |

[30분 발표 대본](PRESENTATION.md) · [미션 완료 체크리스트](CHECKLIST.md)

## 평가 항목별 보충 설명

### 01. CLI 명령과 출력 예시

빈 저장 폴더에서 [예제 CSV](examples/transactions.csv)를 가져오고 점심 거래를 하나 더 추가한 뒤의 실행 예시입니다. 거래 ID는 실행마다 달라지므로 화면에 나온 값을 사용합니다.

```console
$ python -m budget_app --data-dir demo-data import --from examples/transactions.csv
[완료] 가져온 거래 2건
$ echo $?
0

$ python -m budget_app --data-dir demo-data add  # 날짜, 유형, 카테고리, 금액, 메모, 태그 입력
날짜 (YYYY-MM-DD): 유형 (income/expense): 카테고리 (food, other, rent, salary, transport): 금액 (양의 정수): 메모 (선택): 태그 (쉼표로 구분, 선택): [저장 완료] id=<거래ID1>

$ python -m budget_app --data-dir demo-data list --limit 1
ID                               | DATE       | TYPE    | CATEGORY     |     AMOUNT | MEMO | TAGS
<거래ID1> | 2026-01-15 | expense | food         |     15,000 | 점심 | meal

$ python -m budget_app --data-dir demo-data search --category food --tag school
ID                               | DATE       | TYPE    | CATEGORY     |     AMOUNT | MEMO | TAGS
<거래ID2> | 2026-01-15 | expense | food         |     15,000 | 점심 | meal, school

$ python -m budget_app --data-dir demo-data update --id "<거래ID1>" --amount 9000
[수정 완료] id=<거래ID1>

$ python -m budget_app --data-dir demo-data budget set --month 2026-01 --amount 10000
[저장 완료] 2026-01 예산 10,000원

$ python -m budget_app --data-dir demo-data budget get --month 2026-01
2026-01 예산: 10,000원

$ python -m budget_app --data-dir demo-data summary --month 2026-01
총 수입: 50,000원
총 지출: 24,000원
잔액: 26,000원
예산: 10,000원 (사용률 240.0%)
[경고] 월 예산을 14,000원 초과했습니다.
카테고리별 지출 TOP 3
1) food 24,000원

$ python -m budget_app --data-dir demo-data category add  # study 입력
카테고리명: [저장 완료] category=study

$ python -m budget_app --data-dir demo-data category list
- food
- other
- rent
- salary
- study
- transport

$ python -m budget_app --data-dir demo-data category remove  # study 입력
카테고리명: [삭제 완료] category=study

$ python -m budget_app --data-dir demo-data export --out january.csv --month 2026-01
[완료] january.csv에 거래 3건 저장

$ python -m budget_app --data-dir demo-data delete --id "<거래ID1>"
[삭제 완료] id=<거래ID1>
$ echo $?
0

$ python -m budget_app --data-dir demo-data delete --id "<거래ID1>"
[오류] 거래 ID를 찾을 수 없습니다: <거래ID1>
[힌트] list에서 ID를 확인하세요.
$ echo $?
1

```

### 02. 영구 저장과 파일 권한

기본 경로는 현재 작업 디렉터리의 `data/`이고, `--data-dir`으로 다른 장부를 지정할 수 있습니다. 거래, 카테고리, 예산은 각 JSONL 파일에 남습니다. 조회 명령도 초기 파일 생성과 `.lock` 획득을 위해 폴더 쓰기 권한이 필요합니다. 읽기 전용 폴더에서 권한 오류가 나면 권한을 확인하거나 세 파일의 복사본을 쓰기 가능한 폴더에 두고 `--data-dir`을 지정합니다.

### 03. 사용 중인 카테고리 옮기기

`category list`로 대체 이름을 고르거나 `category add`로 새 이름을 만듭니다. `search --category food`로 기존 거래 ID를 확인하고, 각 거래에 `update --id 거래ID --category other`를 실행합니다. 검색 결과가 비면 `category remove`에서 `food`를 입력합니다. 현재 CLI에서는 거래별로 옮깁니다.

### 04. 월 예산과 금액 검증

월은 `YYYY-MM`으로 입력합니다. 금액은 원 단위의 양의 정수이며 0, 음수, 소수, 쉼표가 포함된 금액은 거절합니다. 같은 달에 `budget set`을 다시 실행하면 최신 금액으로 덮어씁니다. 예산 파일에는 월별 현재 값이 들어갑니다. `summary`는 지출 ÷ 예산을 사용률로 표시하고 지출이 예산보다 클 때 초과액을 경고합니다.

### 05. CSV 스키마와 왕복 예제

가져오기는 UTF-8과 UTF-8 BOM을 지원합니다. `date,type,category,amount`는 필수이며 `memo,tags`는 선택입니다. 필수 열 누락과 중복 헤더, 행의 열 수 불일치를 검사합니다. 내보내기는 여섯 열을 고정 순서로 씁니다. [예제 CSV](examples/transactions.csv)를 빈 장부에 가져오고 다시 내보내면 값과 태그 표기를 확인할 수 있습니다.

```bash
python -m budget_app --data-dir demo-copy import --from examples/transactions.csv
python -m budget_app --data-dir demo-copy export --out demo-export.csv --from 2026-01-01 --to 2026-01-31
```

### 06. 오류 원인과 해결 힌트

입력 검증 오류는 틀린 값과 허용 형식을 함께 알립니다. 예를 들어 예산 0원은 1 이상의 정수를 입력하라는 힌트를 표시합니다. 권한 오류는 접근 권한을, 그 밖의 OS 오류는 경로와 디스크 상태를 안내합니다. CSV 파싱이나 인코딩 오류는 파일 형식과 UTF-8 인코딩을 확인하도록 안내합니다.

### 07. 종료 코드

명령이 성공하거나 도움말을 표시하면 0, 공통 데코레이터에서 처리한 오류는 1입니다. Bash에서는 명령 직후 `echo $?`로 확인합니다. 01번 예에서 CSV 가져오기와 첫 삭제는 0, 같은 ID를 다시 삭제하면 1입니다.

### 08. 모듈 의존 관계

```mermaid
flowchart LR
    Entry[__main__.py] --> CLI[cli.py]
    CLI --> Decorators[decorators.py]
    CLI --> Service[service.py]
    CLI --> Storage[storage.py]
    CLI --> Models[models.py]
    Service --> Storage
    Service --> Models
    Storage --> Models
    Decorators --> Models
```

### 09. 클래스와 공개 메서드

| 클래스 | 책임 | 주요 공개 메서드 |
| --- | --- | --- |
| `Transaction` | ID, 날짜, 금액, 태그를 포함한 거래 한 건 | `from_input`으로 입력을 검증해 생성하고 `csv_row`로 CSV 열에 맞춰 변환 |
| `Ledger` | 거래, 집계, 카테고리, CSV를 처리하는 서비스 | `add`, `insert`, `matching`, `find`, `without`, `update`, `delete`, `summary`, `add_category`, `remove_category`, `import_csv`, `export_csv` |
| `LedgerStore` | 파일 경로와 저장 세션을 관리하고 JSONL을 읽고 씀 | `session`, `transactions`, `save_transactions`, `categories`, `save_categories`, `budgets`, `save_budgets` |
| `LedgerError` | 오류 메시지와 해결 힌트를 전달 | 생성자에서 메시지와 `hint` 설정 |

CLI가 명령마다 하나의 `LedgerStore`를 만들고 이를 `Ledger`에 전달합니다. 저장소는 JSON 객체를 `Transaction`으로 변환하고, 서비스는 이 거래 인스턴스로 검색과 집계를 수행합니다.

### 10. 원자적 파일 교체와 복구

대상과 같은 폴더에 임시 파일을 생성하고, 쓰기가 끝나면 `flush`와 `fsync`를 거쳐 `os.replace`로 교체합니다. 교체 이전의 실패에서는 원본으로 다시 시작할 수 있고, 예외가 처리되면 임시 파일을 정리합니다. 교체된 파일은 임시 파일의 권한과 소유권을 따릅니다. POSIX에서는 임시 파일이 일반적으로 실행 사용자 소유의 모드 `0600`으로 생성되며, 기존 파일의 모드나 소유권을 복사하는 단계는 없습니다.

강제 종료 후에는 실행 중인 명령이 없는지 확인하고 빈 `.lock`을 삭제합니다. 임시 파일이 남았다면 장부 경로의 원본을 먼저 확인하고, 해당 실행에서 생겼다고 확인된 임시 파일을 정리합니다. 파일 시스템 장애로 원본이 손상된 경우에는 별도 백업에서 복원합니다. 디렉터리 자체의 `fsync`는 수행하지 않으므로 파일 교체와 전원 장애 후의 지속성은 구분합니다.

### 11. 스트리밍 읽기와 프로파일링

`read_rows`, `transactions`, `matching`은 제너레이터로 한 건씩 넘깁니다. `list --limit 10`은 앞 10건까지만 읽고, 검색은 전체를 검사할 수 있지만 일치 결과를 한 건씩 출력합니다. 요약은 카테고리별 합계를 저장합니다.

```bash
python -m examples.profile_streaming --rows 100000
```

[프로파일링 스크립트](examples/profile_streaming.py)는 임시 장부를 사용해 가져오기, 10건 조회, 전체 검색, 내보내기의 시간과 Python 할당 피크를 보여줍니다. 시간과 메모리는 각 작업을 별도로 실행해 측정합니다. 검색·조회는 터미널 출력 비용을 제외하고, 메모리는 프로세스 전체 RSS 대신 `tracemalloc`의 Python 할당값을 사용합니다.

이 저장소에서 10만 건을 실행한 예시입니다. CSV는 5,200,037바이트, 내부 JSONL은 16,700,000바이트였습니다. 시간은 실행 환경과 저장 장치에 따라 달라집니다. 가져오기는 빈 장부에서 측정했습니다.

| 작업 | 처리 건수 | 경과 시간 | Python 할당 피크 |
| --- | ---: | ---: | ---: |
| 가져오기 | 100,000 | 1.866초 | 60.57 MiB |
| 목록 | 10 | 1ms 미만 | 0.16 MiB |
| 검색 | 100,000 | 0.451초 | 0.17 MiB |
| 내보내기 | 100,000 | 0.907초 | 0.44 MiB |

### 12. 오류 처리, 로그, 시간 계측 데코레이터

`decorators.py`의 `handle_errors`, `log_execution`, `measure_execution_time`을 CLI의 `main`에 적용했습니다. 안쪽 오류 처리에서 반환한 종료 코드를 바깥쪽 실행 로그가 기록하고, 시간 계측은 `perf_counter`로 명령 전체의 경과 시간을 잽니다. 대화형 명령에서는 입력 대기도 포함합니다. 기본 실행은 일반 결과만 표시하며, 다음 예제에서는 로그와 시간을 표준 오류로 확인할 수 있습니다.

```bash
BUDGET_APP_TRACE=1 python -m budget_app --data-dir demo-data list
```

### 13. 타입 힌트와 서비스 반환값

| 공개 API | 반환값 |
| --- | --- |
| `positive_int` | 검증된 양의 정수 `int` |
| `Ledger.add`, `Ledger.find` | 저장하거나 조회한 `Transaction` 한 건 |
| `Ledger.matching`, `Ledger.without` | 조건에 맞거나 지정 ID가 제외된 `Generator[Transaction, None, None]` |
| `Ledger.summary` | `tuple[int, int, dict[str, int]]` 순서대로 수입 합계, 지출 합계, 카테고리별 지출 |
| `Ledger.import_csv`, `Ledger.export_csv` | 처리한 거래 수 `int` |
| `Ledger.insert`, `update`, `delete`, `add_category`, `remove_category` | 작업을 완료하면 `None` 반환 |

타입 힌트는 호출 규약을 표시합니다. 날짜, 금액, 거래 유형 등이 실제 조건을 만족하는지는 입력 검증 코드가 확인합니다. `mypy --strict budget_app examples/profile_streaming.py`로 코드의 타입을 검사할 수 있습니다. 예를 들어 `mypy -c 'from budget_app.models import positive_int; amount: str = positive_int("9000")'`는 함수가 반환한 정수를 문자열 변수에 대입한 오류를 잡습니다. mypy는 개발용 검사 도구입니다.

### 14. JSONL과 CSV의 선택 근거

| 비교 기준 | JSONL | CSV |
| --- | --- | --- |
| 데이터 표현 | 금액을 숫자로, 태그를 문자열 배열로 직접 저장 | 일정한 열 구조에 적합하며 금액 변환과 태그 분리가 필요 |
| 파일 읽기 | 한 줄마다 독립된 JSON 객체를 해석할 수 있음 | 헤더와 열 규약이 필요하며 따옴표 안의 줄바꿈은 여러 줄을 한 레코드로 읽음 |
| 파일 크기 | 행마다 필드명이 반복되어 같은 데이터에서 커질 수 있음 | 일반적으로 헤더 한 줄에만 필드명을 쓰므로 표 형태 데이터가 작아질 수 있음 |
| 도구 호환 | 텍스트 편집기와 JSON 도구로 확인하기 쉬움 | 스프레드시트와 교환하기 쉬우며 쉼표·따옴표·인코딩을 조심해야 함 |

내부 저장에는 거래 필드가 명시적이고 태그 배열을 그대로 담는 JSONL을 선택했습니다. 다른 프로그램으로 거래를 옮기거나 스프레드시트에서 확인할 때는 CSV를 사용합니다.

### 15. 10만 건 이상에서의 비용과 개선안

`N`은 기존 거래 수, `M`은 가져올 행 수입니다. 수정·삭제는 한 건을 찾아 검증한 뒤 기존 파일을 다시 순회해 결과 파일을 씁니다. CSV 가져오기는 새 거래 `M`건을 리스트에 유지해 메모리가 증가하고, 날짜 정렬은 최악에 `O(M log M)`입니다. 병합 단계는 기존 파일과 신규 목록을 한 번씩 순회하고 결과 `N+M`건을 임시 파일에 씁니다. 교체 직전에는 원본과 새 파일이 동시에 디스크에 있으므로 결과 파일 크기만큼의 추가 공간이 필요합니다.

| 시나리오 | 메모리와 I/O 병목 | 개선안 |
| --- | --- | --- |
| 기존 10만 건에서 최신 10건 조회 | 거래 10건만 읽기 때문에 장부 전체 크기의 영향이 작음 | 최신순 스트리밍 유지 |
| 기존 10만 건 전체 검색·내보내기 | 전체 JSONL 읽기·파싱. 내보내기는 일치 행만큼 CSV 쓰기 추가 | 날짜순 범위의 하한을 지나면 탐색 종료. 카테고리 반복 조회가 많다면 인덱스 검토 |
| 기존 10만 건에서 한 건 수정·삭제 | 거래 수만큼 저장 파일을 다시 씀 | 갱신 빈도가 높은 경우 SQLite로 이전하고 ID와 날짜에 인덱스를 두어 행 단위 트랜잭션 처리 |
| 기존 10만 건에 CSV 10만 건 가져오기 | 신규 객체 10만 건 유지·정렬, 기존 파일 읽기와 20만 건 쓰기 | 5,000건씩 검증·정렬한 임시 묶음을 만들고 날짜와 원본 행 순서로 병합. 검증과 최종 쓰기가 끝난 뒤 한 번 교체 |

청크 방식은 메모리 사용을 줄이고 임시 묶음 쓰기·읽기를 추가합니다. 같은 날짜에서는 신규 거래가 기존 거래보다 앞서고, 신규 거래끼리는 CSV 순서를 유지하도록 병합 키를 정합니다. 검증 중 오류가 나면 임시 묶음을 폐기하고 기존 장부를 유지합니다. 디스크·정렬·검증 시간을 따로 잰 뒤 검증이 병목인 경우에만 병렬화를 검토합니다. SQLite로 바꾼다면 청크별로 INSERT하되 전체 가져오기를 하나의 트랜잭션으로 감싸 기존의 일괄 반영 규칙을 지킬 수 있습니다.

### 16. CSV 일괄 반영과 부분 허용 옵션 설계

현재는 행을 모두 검증한 뒤 한 번에 저장합니다. 값 검증이 실패한 경우 CSV 행 번호, 원인, 해결 힌트를 표시합니다. [깨진 CSV 예제](examples/invalid-transactions.csv)는 정상 행 다음에 닫히지 않은 따옴표가 있는 파일입니다. 가져오면 읽다가 멈춘 행 위치와 수정 힌트를 출력하고 코드 1을 반환합니다. 여러 줄짜리 필드에서는 표시된 위치가 읽기 중단 지점입니다. CSV 자체를 파싱할 수 없거나 저장이 실패해도 가져오기 중이던 거래가 일부 저장되지 않습니다.

부분 반영이 필요한 경우에는 향후 `--allow-partial --error-report 실패.csv` 형태로 명시적으로 선택할 수 있습니다. 유효한 행은 검증을 마친 뒤 한 번에 저장하고, 실패 리포트는 `line,field,message,hint` 네 열에 원본 행 번호와 사유를 기록합니다. 예를 들어 `3,amount,양의 정수가 필요합니다.,1 이상의 정수를 입력하세요.`입니다. 헤더 오류나 이후 행 경계를 신뢰할 수 없는 파싱 오류, 저장 오류는 전체 중단으로 처리하는 설계입니다. 부분 반영 모드에서는 성공·실패 건수를 별도로 표시하고, 실패 행이 있으면 자동화가 감지할 수 있도록 전용 종료 코드 2를 사용하는 방안을 제안합니다.
