import csv
from datetime import date as Date
from pathlib import Path

import httpx

ROOMS = {"さくら": 4, "もみじ": 8, "けやき": 20}  # 会議室名と定員
RESERVATIONS = Path(__file__).parent / "reservations.csv"
HOLIDAY_API = "https://holidays-jp.github.io/api/v1/date.json"


def find_free_rooms(date: str, slot: str, people: int) -> dict:
    """指定した日時に空いていて、人数が入る会議室を探す。予約はしない。

    Args:
        date: 利用日。YYYY-MM-DD形式（例: 2027-01-12）
        slot: 時間帯。「午前」または「午後」
        people: 利用人数
    """
    try:
        Date.fromisoformat(date)
    except ValueError:
        return {"status": "error", "message": "dateはYYYY-MM-DD形式で指定してください"}
    if slot not in ("午前", "午後"):
        return {"status": "error", "message": "slotは「午前」か「午後」で指定してください"}

    with RESERVATIONS.open(encoding="utf-8") as f:
        reserved = {
            row["room"]
            for row in csv.DictReader(f)
            if row["date"] == date and row["slot"] == slot
        }
    rooms = [
        {"room": room, "capacity": capacity}
        for room, capacity in ROOMS.items()
        if room not in reserved and capacity >= people
    ]
    return {"status": "success", "rooms": rooms}


def check_business_day(date: str) -> dict:
    """指定した日が営業日（土日祝日以外）かどうかを調べる。

    Args:
        date: 調べる日。YYYY-MM-DD形式（例: 2027-01-12）
    """
    try:
        day = Date.fromisoformat(date)
    except ValueError:
        return {"status": "error", "message": "dateはYYYY-MM-DD形式で指定してください"}

    try:
        response = httpx.get(HOLIDAY_API, timeout=10)
        response.raise_for_status()
        holidays = response.json()
    except (httpx.HTTPError, ValueError):
        return {"status": "error", "message": "祝日の情報を取得できませんでした"}

    # データのない年を「祝日ではない」と誤って判断しないようにする
    if not any(key.startswith(f"{day.year}-") for key in holidays):
        return {"status": "error", "message": f"{day.year}年の祝日データがありません"}

    holiday = holidays.get(date)
    return {
        "status": "success",
        "weekday": "月火水木金土日"[day.weekday()],
        "holiday": holiday,
        "is_business_day": day.weekday() < 5 and holiday is None,
    }
