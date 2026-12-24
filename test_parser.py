import unittest
from parser import parse_shopping_url


class TestChinaShoppingLinkParser(unittest.TestCase):
    def test_direct_weidian(self):
        r = parse_shopping_url("https://weidian.com/item.html?itemID=7823692828")
        self.assertIsNotNone(r)
        self.assertEqual(r.platform, "weidian")
        self.assertEqual(r.item_id, "7823692828")
        self.assertEqual(r.goodsqc_url, "https://www.goodsqc.com/product/weidian/7823692828")

    def test_direct_1688(self):
        r = parse_shopping_url("https://detail.1688.com/offer/918932928316.html")
        self.assertIsNotNone(r)
        self.assertEqual(r.platform, "1688")
        self.assertEqual(r.item_id, "918932928316")
        self.assertEqual(r.goodsqc_url, "https://www.goodsqc.com/product/1688/918932928316")

    def test_direct_taobao(self):
        r = parse_shopping_url("https://item.taobao.com/item.htm?id=936170240075")
        self.assertIsNotNone(r)
        self.assertEqual(r.platform, "taobao")
        self.assertEqual(r.item_id, "936170240075")
        self.assertEqual(r.goodsqc_url, "https://www.goodsqc.com/product/taobao/936170240075")

    def test_nested_agent_url(self):
        r = parse_shopping_url(
            "https://www.kakobuy.com/item/details?url=https%3A%2F%2Fweidian.com%2Fitem.html%3FitemID%3D7823692828"
        )
        self.assertIsNotNone(r)
        self.assertEqual(r.platform, "weidian")
        self.assertEqual(r.item_id, "7823692828")

    def test_query_param_agent_url(self):
        r = parse_shopping_url("https://cnfans.com/product/?shop_type=ali_1688&id=918932928316")
        self.assertIsNotNone(r)
        self.assertEqual(r.platform, "1688")
        self.assertEqual(r.item_id, "918932928316")

    def test_path_segment_agent_url(self):
        r = parse_shopping_url("https://www.goodsqc.com/product/taobao/936170240075")
        self.assertIsNotNone(r)
        self.assertEqual(r.platform, "taobao")
        self.assertEqual(r.item_id, "936170240075")

    def test_invalid_url_returns_none(self):
        self.assertIsNone(parse_shopping_url("https://example.com/about"))
        self.assertIsNone(parse_shopping_url("not-a-url"))


if __name__ == "__main__":
    unittest.main()
