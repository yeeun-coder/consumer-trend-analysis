# 소비자심리와 유행 소비 트렌드의 관계 분석

디저트·캐릭터·소소한 취향 소비의 온라인 검색 관심도가 소비자심리지수와 어떤 관계를 보이는지 분석한 데이터 분석 기말 대체 프로젝트입니다.

- **최종보고서:** [report/최종보고서_초안.md](report/최종보고서_초안.md)
- **핵심 결과:** 디저트 유행은 최고점의 50% 이상이 1~4개월만 지속된 반면 산리오는 13개월, 캡슐토이는 36개월 지속되었습니다. 다음 달 검색 관심도 변화 예측에서는 어떤 모델도 '변화 없음' 기준을 이기지 못했고, 소비자심리지수를 빼도 성능이 같았습니다.

## 데이터

| 데이터 | 출처 | 기간 | 파일 |
| --- | --- | --- | --- |
| 검색어 트렌드 (8개 검색어) | [네이버 데이터랩](https://datalab.naver.com/) | 2016-01 ~ 2026-10, 월간 | `content/data/raw/datalab/` |
| 소비자심리지수(CCSI) | 한국은행 소비자동향조사 ([KOSIS](https://kosis.kr/visual/nsportalStats/detailContents.do?listId=B&statJipyoId=3651&vStatJipyoId=5163)) | 2008-07 ~ 2026-11, 월간 | `content/data/raw/소비자심리지수_20260127002829.xlsx` |
| 청소년게임제공업 정보 | [공공데이터포털 Open API](https://www.data.go.kr/data/15154958/openapi.do) | 2026-11-20 수집 | `content/data/youth_game_providers_new.json` |

검색어: 두쫀쿠, 과일찹쌀떡, 두바이초콜릿, 탕후루(디저트) / 치이카와, 산리오(캐릭터) / 인형뽑기, 캡슐토이(소소한 취향 소비)

## 폴더 구조

```
.
├── content/
│   ├── youth_game_providers_api.py      # 사업장 데이터 API 수집
│   ├── notebooks/                       # 분석 노트북 (아래 순서대로 실행)
│   └── data/
│       ├── raw/                         # 원본: 데이터랩, 소비자심리지수 엑셀
│       ├── youth_game_providers_new.json  # API 수집 결과 (5,397건)
│       └── analysis_results/            # 노트북이 만든 중간 결과 CSV
├── report/
│   ├── 최종보고서_초안.md
│   └── figures/                         # 보고서 그림
├── doc/                                 # 과제 지침, 연구계획서, 참고 이미지
├── PROJECT_HANDOFF.md                   # 진행 기록
└── requirements.txt
```

## 노트북 실행 순서

| 순서 | 노트북 | 내용 |
| --- | --- | --- |
| 1 | `content/notebooks/youth_game_providers_eda.ipynb` | 인형뽑기·가챠 사업장 전처리, 결측치·중복 확인, 연도별·지역별 집계 (보조 분석) |
| 2 | `content/notebooks/monthly_merge.ipynb` | 검색 관심도와 소비자심리지수를 월 단위로 통합, 추이 그래프, 상관분석(p-value 포함) → `monthly_merged.csv` |
| 3 | `content/notebooks/trend_modeling.ipynb` | 유행 패턴 비교(상승·지속·하락 기간), 다음 달 검색 관심도 변화 예측(Linear Regression, Random Forest) |

노트북은 `content/notebooks/` 폴더 안에서 실행하는 것을 기준으로 상대 경로를 사용합니다. 2번을 먼저 실행해야 3번이 `monthly_merged.csv`를 읽을 수 있습니다.

## 실행 방법

```bash
pip install -r requirements.txt
jupyter notebook content/notebooks/
```

사업장 데이터를 다시 수집하려면 `.env.example`을 `.env`로 복사하고 공공데이터포털 서비스 키를 넣은 뒤 실행합니다. 수집 결과는 `content/data/`에 저장됩니다.

```bash
python content/youth_game_providers_api.py
```

## 사용 기술

Python, pandas, NumPy, scikit-learn, SciPy, Matplotlib, seaborn

## 생성형 AI 활용

ChatGPT(연구 주제 구체화, 연구계획서, API 수집 코드 보조)와 Claude(분석 노트북 코드, 보고서 작성 보조)를 사용했습니다. 자세한 내용은 보고서 5장에 적었습니다.
