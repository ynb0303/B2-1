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

거래 파일은 날짜 내림차순으로 유지합니다. `list`는 필요한 건수까지만 읽고, `search`는 한 줄씩 검사해 조건에 맞으면 출력합니다. 거래를 바꿀 때는 새 내용을 같은 폴더의 임시 파일에 쓴 뒤 교체합니다. 명령 실행 중 저장 폴더에 `.lock`이 생기며 정상 종료 시 자동으로 지워집니다. 강제 종료 후 남았다면 실행 중인 가계부 명령이 없는 것을 확인한 뒤 빈 `.lock` 폴더를 지우면 됩니다. 정상 종료 코드는 0이며 오류가 나면 원인과 해결 힌트를 출력하고 0이 아닌 코드로 종료합니다.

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
| `budget_app/cli.py` | 명령어와 입력 처리, 결과 출력, 오류 처리 데코레이터 |
| `budget_app/models.py` | 거래 데이터 클래스와 날짜·금액 등 입력 검증 |
| `budget_app/storage.py` | JSONL 스트리밍 읽기와 임시 파일 교체 |
| `budget_app/service.py` | 거래 추가·검색·수정·삭제, 월별 집계, 카테고리, CSV 처리 |

[30분 발표 대본](PRESENTATION.md) · [미션 완료 체크리스트](CHECKLIST.md)
