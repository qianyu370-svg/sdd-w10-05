"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------

@pytest.mark.parametrize("ai_reply, user_text, expected_field, expected_value", [
    ("【登記】|【雨傘】|圖書館。", "我在圖書館撿到雨傘", "action", "登記"),  # 測試 1：AI多了符號，動作仍是登記
    ("認領|未知|未知", "我要認領3號", "item_id", 3),                 # 測試 2：編號從原話抓
    ("查詢|耳機|教室", "有人撿到耳機嗎", "category", "耳機"),            # 測試 3：正常的類別
    ("查詢|耳機|月球", "有人在月球撿到耳機嗎", "location", "未知"),         # 測試 4：地點不在清單
])
def test_parse_reply_cases(ai_reply, user_text, expected_field, expected_value):
    result = ai_parser.parse_reply(ai_reply, user_text)
    assert result[expected_field] == expected_value

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 針對沒抓到的 P-A1：物品編號必須從使用者的原話抓，不能從 AI 回覆抓
def test_item_id_from_user_not_ai():
    # 故意讓 AI 回覆裡有不同的數字（例如 9），使用者說的是 3 號
    result = ai_parser.parse_reply("認領|9號|未知", "我要認領3號")
    assert result["item_id"] == 3

# 針對沒抓到的 P-A2：回覆裡有兩個類別時，必須取最早出現的那個
def test_multiple_categories_takes_first():
    # AI 回覆裡同時出現「雨傘」和「水壺」，程式應該抓第一個出現的「雨傘」
    result = ai_parser.parse_reply("查詢|雨傘水壺|未知", "有人撿到雨傘或水壺嗎")
    assert result["category"] == "雨傘"

# 來自手冊「想一想」：AI 少回一欄
def test_missing_column_in_reply():
    result = ai_parser.parse_reply("查詢|耳機", "我的耳機不見了")
    # 少一欄時，location 應該要是預設的 "未知"
    assert result["location"] == "未知"

# 來自手冊「想一想」：兩位數編號
def test_two_digit_item_id():
    result = ai_parser.parse_reply("認領|未知|未知", "我要認領12號")
    assert result["item_id"] == 12

# ===== W12 第一輪 =====
@pytest.mark.parametrize("text, expected", [
    ("我要認領3號", "我要認領3號"),
    ("認領12號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# ---------------- W14 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
    ("有人撿到學生卡嗎", "查詢|學生證|未知"),
    ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
])
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected