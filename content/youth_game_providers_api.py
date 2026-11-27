import os
import json
import time
import requests
from dotenv import load_dotenv

# ==========================================
# 1. 기본 설정
# ==========================================

load_dotenv()

url = "https://apis.data.go.kr/1741000/youth_game_providers/info"
service_key = os.getenv("DATA_API_SERVICE_KEY")

if not service_key:
    raise ValueError("API 인증키가 설정되지 않았습니다.")

num_of_rows = 100
page_no = 1

# 기존 파일과 구분하기 위해 새로운 파일명 사용 (어디서 실행해도 content/data/에 저장)
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
save_file = os.path.join(DATA_DIR, "youth_game_providers_new.json")
checkpoint_file = os.path.join(DATA_DIR, "youth_game_providers_checkpoint.json")

all_items = []
last_completed_page = 0
total_count = None

# 검색할 키워드
keywords = [
    "인형뽑기",
    "인형",
    "뽑기",
    "가챠",
    "가차",
    "캡슐토이",
    "캡슐",
    "크레인게임",
    "크레인",
    "토이뽑기",
]

# ==========================================
# 2. 체크포인트 불러오기
# ==========================================

if os.path.exists(checkpoint_file):

    with open(checkpoint_file, "r", encoding="utf-8") as file:
        checkpoint = json.load(file)

    all_items = checkpoint["items"]
    last_completed_page = checkpoint["last_completed_page"]

    page_no = last_completed_page + 1

    print("기존 수집 기록을 불러왔습니다.")
    print(f"저장된 데이터: {len(all_items)}개")
    print(f"마지막 완료 페이지: {last_completed_page}페이지")
    print(f"다음 수집 페이지: {page_no}페이지")

else:
    print("새로운 수집을 시작합니다.")

# ==========================================
# 3. 중복 확인용 함수
# ==========================================

def get_item_key(item):

    management_no = str(item.get("MNG_NO", ""))
    authority_code = str(item.get("OPN_ATMY_GRP_CD", ""))

    if management_no and authority_code:
        return management_no + "_" + authority_code

    # 고유번호가 없는 경우 전체 데이터 내용을 기준으로 구분
    return json.dumps(
        item,
        ensure_ascii=False,
        sort_keys=True
    )


# 기존 데이터의 중복 방지
existing_keys = {
    get_item_key(item)
    for item in all_items
}

# ==========================================
# 4. 체크포인트 저장 함수
# ==========================================

def save_checkpoint():

    checkpoint = {
        "last_completed_page": last_completed_page,
        "items": all_items
    }

    temp_file = checkpoint_file + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(
            checkpoint,
            file,
            ensure_ascii=False,
            indent=4
        )

    os.replace(temp_file, checkpoint_file)


# ==========================================
# 5. API 데이터 수집
# ==========================================

while True:

    params = {
        "serviceKey": service_key,
        "pageNo": page_no,
        "numOfRows": num_of_rows,
        "type": "json"
    }

    data = None

    # 최대 5회 재시도
    for attempt in range(5):

        try:

            response = requests.get(
                url,
                params=params,
                timeout=(10, 90)
            )

            response.raise_for_status()

            data = response.json()

            break

        except (requests.exceptions.RequestException, ValueError) as e:

            print(
                f"{page_no}페이지 요청 실패 "
                f"({attempt + 1}/5)"
            )

            print(e)

            if attempt < 4:
                time.sleep(3 * (attempt + 1))

    # 재시도 실패
    if data is None:

        print("재시도 횟수를 초과했습니다.")
        print("현재까지의 데이터를 저장합니다.")

        save_checkpoint()
        break

    # ======================================
    # 6. 응답 데이터 확인
    # ======================================

    try:

        body = data["response"]["body"]

        total_count = int(body["totalCount"])

        items = body.get("items", {}).get("item", [])

        if isinstance(items, dict):
            items = [items]

    except (KeyError, TypeError, ValueError) as e:

        print("API 응답 구조를 확인할 수 없습니다.")
        print(e)

        print(json.dumps(data, ensure_ascii=False, indent=4))

        save_checkpoint()
        break

    # ======================================
    # 7. 데이터가 비어 있는 경우
    # ======================================

    if not items:

        print(f"{page_no}페이지에서 데이터가 비어 있습니다.")
        print("API 응답 내용:")

        print(json.dumps(data, ensure_ascii=False, indent=4))

        print("현재까지의 수집 결과를 저장합니다.")

        save_checkpoint()
        break

    # ======================================
    # 8. 키워드 필터링
    # ======================================

    filtered_items = []

    for item in items:

        search_text = (
            str(item.get("BPLC_NM", "")) + " " +
            str(item.get("FBCTN_HNDL_ITEM_CN", ""))
        )

        if any(keyword in search_text for keyword in keywords):

            item_key = get_item_key(item)

            # 이미 저장된 데이터인지 확인
            if item_key not in existing_keys:

                filtered_items.append(item)
                existing_keys.add(item_key)

    # 필터링된 데이터 추가
    all_items.extend(filtered_items)

    print(
        f"{page_no}페이지: "
        f"전체 {len(items)}개 중 "
        f"키워드 일치 {len(filtered_items)}개"
    )

    print(
        f"현재까지 추출된 데이터: "
        f"{len(all_items)}개"
    )

    # ======================================
    # 9. 페이지 수집 완료 및 중간 저장
    # ======================================

    last_completed_page = page_no

    save_checkpoint()

    print(f"{page_no}페이지 저장 완료!")

    # API 전체 데이터 수집 완료 확인
    if page_no * num_of_rows >= total_count:

        print("API 전체 페이지 수집이 완료되었습니다.")
        break

    page_no += 1

    time.sleep(0.3)


# ==========================================
# 10. 최종 JSON 파일 저장
# ==========================================

with open(save_file, "w", encoding="utf-8") as file:

    json.dump(
        all_items,
        file,
        ensure_ascii=False,
        indent=4
    )

print("\n================================")
print("데이터 수집 종료")
print("================================")

print(f"추출된 데이터: {len(all_items)}개")
print(f"마지막 완료 페이지: {last_completed_page}페이지")
print(f"API 전체 데이터 수: {total_count}")
print(f"결과 파일: {save_file}")
print(f"체크포인트 파일: {checkpoint_file}")