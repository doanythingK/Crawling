# LIKMS Bill Crawler

국회 의안정보시스템 상세검색 페이지에서 의안 목록을 조회하고, 각 행의 `제안이유 및 주요내용` 팝업 내용을 함께 수집해 Excel 파일로 저장하는 Python 크롤러입니다.

## 설치

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 실행 예시

Windows 배치파일 실행:

- `install_python.bat`: Windows에 Python 3가 없으면 설치합니다. `winget`이 없으면 Python 설치 파일을 `installers/`에 내려받아 실행합니다.
- `install_dependencies.bat`: Windows Python으로 `.venv` 가상환경을 만들고 Python 의존성을 설치합니다.
- `start_server.bat`: 서버를 시작하고 `http://127.0.0.1:5000`을 브라우저로 엽니다.
- `stop_server.bat`: 실행 중인 로컬 서버를 종료합니다.

WSL은 필요하지 않습니다. Windows에 Python만 있으면 실행할 수 있습니다.

로컬 웹 화면:

```bash
python3 src/web_app.py
```

브라우저에서 `http://127.0.0.1:5000`을 열고 검색어를 입력하면 Excel 파일을 생성하고 다운로드할 수 있습니다.

## 웹 화면 사용법

1. `검색어`에 찾을 단어를 입력합니다. 예: `노동조합`
2. `검색 대상`을 선택합니다.
   - `의안명`: 의안 제목에서 검색합니다.
   - `대표발의자`: 대표발의자 또는 제안자 이름으로 검색합니다.
   - `의안번호`: 정확한 의안번호로 검색합니다.
3. `페이지`에 가져올 검색 결과 페이지 수를 입력합니다.
   - 이 값은 사이트 검색 결과의 1페이지, 2페이지, 3페이지를 몇 페이지까지 크롤링할지 뜻합니다.
   - 예: `페이지=5`, `페이지당=10건`이면 최대 50건을 수집합니다.
4. `페이지당`에서 한 페이지에 가져올 의안 수를 선택합니다.
5. 필요한 경우 `제안일 시작`, `제안일 종료`로 기간을 제한합니다.
6. `팝업 주요내용 포함`을 체크하면 각 의안의 작은 창인 `제안이유 및 주요내용`까지 함께 수집합니다. 더 오래 걸릴 수 있습니다.
7. `검색 및 Excel 생성` 버튼을 누릅니다.
8. 결과가 나오면 `Excel 다운로드` 버튼으로 파일을 받습니다.

명령줄 실행:

```bash
python3 src/likms_crawler.py --pages 2 --output output/likms_bills.xlsx
```

검색 조건 예시:

```bash
python3 src/likms_crawler.py --bill-name "노동조합" --from-prop-date 2026-01-01 --to-prop-date 2026-06-30 --pages 3
```

기본값은 첫 페이지만 수집하며, 서버 부하를 줄이기 위해 페이지와 팝업 요청 사이에 짧은 대기 시간이 있습니다.
