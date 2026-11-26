import hashlib
import os
import re
import tempfile
import unittest

import parse_mock

EXPORT = """# 演習1

- 問題数: 2

---

## 演習1 問題1（正解）

問題1：Cloud SQL に接続するには何をすべきですか？

### 選択肢

- **A.** A. Auth Proxy を使う 【正解・自分の回答】
- **B.** B. パブリック IP を使う

- 正解: A
- 自分の回答: A

---

## 演習1 問題2（不正解）

問題2：次の要件を満たすデータベースが必要です。
- トランザクションで動作し、強整合性を提供する
- グローバルに複数のリージョンへスケールする

あなたは何をすべきですか？

### 選択肢

- **A.** A. Cloud SQL を使う 【自分の回答】
- **B.** B. Spanner を使う 【正解】

- 正解: B
- 自分の回答: A

### 全体的な説明

Spanner が正解。
"""


class ParseQuestionText(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(EXPORT)
        self.qs = {q["n"]: q for q in parse_mock.parse(self.path)["questions"]}

    def tearDown(self):
        os.remove(self.path)

    def test_multiline_question_keeps_bullets_and_final_ask(self):
        self.assertEqual(
            self.qs[2]["question"],
            "次の要件を満たすデータベースが必要です。\n"
            "- トランザクションで動作し、強整合性を提供する\n"
            "- グローバルに複数のリージョンへスケールする\n"
            "\n"
            "あなたは何をすべきですか？",
        )

    def test_single_line_question_stops_before_options(self):
        self.assertEqual(self.qs[1]["question"], "Cloud SQL に接続するには何をすべきですか？")

    def test_hash_stays_on_first_line_so_embedded_sheets_still_match(self):
        first = "次の要件を満たすデータベースが必要です。"
        want = hashlib.sha1(re.sub(r"\s+", "", first).encode("utf-8")).hexdigest()[:8]
        self.assertEqual(self.qs[2]["h"], want)


if __name__ == "__main__":
    unittest.main()
