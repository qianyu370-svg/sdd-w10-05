"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest

import service
from config import MAX_CLAIMS_PER_PERSON

# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_report_found_returns_id(db):
    result = service.report_found(db, "雨傘", "圖書館", "黑色折疊傘")

    assert result["ok"] is True
    assert result["data"]["id"] == 1  # 空資料庫的第一筆


# 查詢：有符合的物品（sample_db 有 2 把雨傘）
def test_search_finds_matching_items(sample_db):
    result = service.search(sample_db, category="雨傘")

    assert result["ok"] is True
    assert len(result["data"]["items"]) == 2


# 查詢：沒有符合的物品，不算錯誤，回傳空清單
def test_search_no_match_returns_empty_list(sample_db):
    result = service.search(sample_db, category="水壺", location="教室")

    assert result["ok"] is True
    assert result["data"]["items"] == []

# ---------------- 第二輪：邊界與錯誤情況 ----------------
import pytest
from service import claim, report_found

# 針對 P-S1：每人上限少算一件（同一個人認領第 3 件會怎樣？）
def test_claim_limit_exceeded(sample_db):
    # 王小明已經認領了 1 號和 2 號（達上限 2 件）
    claim(sample_db, 1, "王小明")
    claim(sample_db, 2, "王小明")
    # 他想認領第 3 件（3號）應該要失敗
    result = claim(sample_db, 3, "王小明")
    assert result["ok"] is False

# 針對 P-S2：描述的長度限制從 50 字變成 80 字（剛好 50 字與多於 50 字）
def test_report_description_length(db):
    # 剛好 50 字：應該成功
    exact_50 = "藍" * 50
    res_50 = report_found(db, "雨傘", "圖書館", exact_50)
    assert res_50["ok"] is True
    
    # 51 字：應該失敗
    over_50 = "藍" * 51
    res_over = report_found(db, "水壺", "餐廳", over_50)
    assert res_over["ok"] is False

# 針對 P-S3：登記時不再檢查地點是否在清單內（地點不在清單應該失敗）
def test_report_invalid_location(db):
    # 登記一個不在合法清單裡的地點（例如：月球）
    result = report_found(db, "耳機", "月球", "黑色")
    assert result["ok"] is False

# ===== W12 第一輪 =====
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3

def test_w14_report_message_has_office_hours(db):
    result = service.report_found(db, "雨傘", "圖書館")
    assert result["ok"] is True
    assert "9:00" in result["message"]
