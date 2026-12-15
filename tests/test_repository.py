"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository
from config import CATEGORIES


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_find_items_excludes_claimed(sample_db):
    """案例 5：已認領的物品不能再出現在搜尋結果裡。"""
    repository.mark_claimed(sample_db, 1, "小明")

    assert [i["id"] for i in repository.find_items(sample_db, category="雨傘")] == [3]
    assert [i["id"] for i in repository.find_items(sample_db)] == [2, 3]

def test_mark_claimed_twice_keeps_first_claimer(sample_db):
    """案例 6：已認領的物品不能被第二個人覆蓋。"""
    assert repository.mark_claimed(sample_db, 1, "小明") is True
    assert repository.mark_claimed(sample_db, 1, "小華") is False

    item = repository.get_item(sample_db, 1)
    assert item["claimer"] == "小明"
    assert item["status"] == "已認領"
# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_mark_claimed_nonexistent_id_returns_false(sample_db):
    """案例 7：編號不存在時回傳 False，且資料庫沒有任何變動。"""
    assert repository.mark_claimed(sample_db, 99, "小明") is False

    assert [i["id"] for i in repository.find_items(sample_db)] == [1, 2, 3]
    assert repository.get_item(sample_db, 99) is None


def test_category_stats_lists_all_categories_when_db_empty(db):
    """案例 8 補充：完全沒有物品時，每個類別仍要列出且都是 0（會抓到 JOIN 變異）。"""
    stats = repository.category_stats(db)

    assert [row["類別"] for row in stats] == list(CATEGORIES)
    for row in stats:
        assert row["總件數"] == 0
        assert row["待認領"] == 0
        assert row["已認領"] == 0


def test_category_stats_splits_claimed_and_pending(sample_db):
    """案例 8：總件數、待認領、已認領要拆分正確，空類別也要列出。"""
    repository.mark_claimed(sample_db, 1, "小明")

    stats = {row["類別"]: row for row in repository.category_stats(sample_db)}

    # 每個類別都要出現（包含沒有物品的）
    assert set(stats) == set(CATEGORIES)

    assert stats["雨傘"] == {"類別": "雨傘", "總件數": 2, "待認領": 1, "已認領": 1}
    assert stats["水壺"] == {"類別": "水壺", "總件數": 1, "待認領": 1, "已認領": 0}

    # 沒有任何物品的類別，三個數字都是 0
    for name in CATEGORIES:
        if name not in ("雨傘", "水壺"):
            assert stats[name]["總件數"] == 0
            assert stats[name]["待認領"] == 0
            assert stats[name]["已認領"] == 0 
            
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1             

    # W14 第一輪
def test_w14_stats_has_raincoat(sample_db):
    names = [s["類別"] for s in repository.category_stats(sample_db)]
    assert "雨衣" in names