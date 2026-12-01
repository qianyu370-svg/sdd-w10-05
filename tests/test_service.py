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
