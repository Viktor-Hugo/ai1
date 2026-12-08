import unittest

from news_tool import parse_results

CARD = '<div class="news-card" data-title="{title}" data-author="{press}" data-url="{link}"></div>'


class SearchResponseTests(unittest.TestCase):
    def test_cards_keep_page_order(self):
        html = CARD.format(title=" 첫 기사 ", press="가 신문", link="https://a.example") + \
               CARD.format(title="둘째 기사", press="나 방송", link="https://b.example")
        response = parse_results(html, "ssafy")
        self.assertEqual(response["status"], "ok")
        self.assertEqual(response["titles"], ["첫 기사", "둘째 기사"])
        self.assertEqual(response["articles"][1]["press"], "나 방송")

    def test_no_result_page_is_empty(self):
        response = parse_results('<div class="no-result-message">결과 없음</div>', "zz")
        self.assertEqual((response["status"], response["titles"]), ("empty", []))

    def test_unknown_page_is_error_not_empty(self):
        response = parse_results("<main>확인 화면</main>", "ssafy")
        self.assertEqual(response["status"], "error")
        self.assertIn("detail", response)


if __name__ == "__main__":
    unittest.main()
