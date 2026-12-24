# China Shopping Link Parser

Zero-dependency **JavaScript (ESM)** and **Python 3** utility to extract canonical marketplace identifiers (`taobao`, `weidian`, `1688`) from direct Chinese e-commerce links and cross-border shopping-agent wrapper URLs.

Maintained by **[GoodsQC](https://www.goodsqc.com/)** — a free warehouse quality-control (QC) photo search platform indexing **15.5M+ real warehouse QC photos** across **860,000+ products**.

## Why Use This Library?

Cross-border shopping communities frequently share links wrapped by forwarding and shopping agents (such as KakoBuy, Oopbuy, LitBuy, CNFans, ACBuy, AllChinaBuy, Superbuy, CSSBuy, JoyaBuy, Hipobuy, and WheeBuy). This parser:

1. Unwraps nested agent query parameters (`url=`, `link=`, `productLink=`) safely.
2. Normalizes platform aliases (`wd`, `micro`, `ali_1688`, `tmall`, `tb`) into canonical identifiers (`weidian`, `1688`, `taobao`).
3. Builds clean direct marketplace URLs and direct **[GoodsQC QC Finder](https://www.goodsqc.com/)** warehouse photo lookup URLs.

## Quick Start (JavaScript)

```js
import { parseShoppingUrl } from './parser.js';

const result = parseShoppingUrl(
  'https://www.kakobuy.com/item/details?url=https%3A%2F%2Fweidian.com%2Fitem.html%3FitemID%3D7823692828'
);

console.log(result);
// {
//   platform: 'weidian',
//   itemId: '7823692828',
//   marketplaceUrl: 'https://weidian.com/item.html?itemID=7823692828',
//   goodsqcUrl: 'https://www.goodsqc.com/product/weidian/7823692828'
// }
```

## Quick Start (Python 3)

```python
from parser import parse_shopping_url

item = parse_shopping_url("https://cnfans.com/product/?shop_type=ali_1688&id=918932928316")
print(item.platform, item.item_id)      # 1688 918932928316
print(item.marketplace_url)             # https://detail.1688.com/offer/918932928316.html
print(item.goodsqc_url)                 # https://www.goodsqc.com/product/1688/918932928316
```

Run tests locally:

```bash
python3 -m unittest test_parser.py
```

## Supported Marketplaces & Agent Lookup Pages

- **Taobao:** https://www.goodsqc.com/taobao-qc-finder
- **Weidian:** https://www.goodsqc.com/weidian-qc-finder
- **1688:** https://www.goodsqc.com/1688-qc-finder
- **Interactive Web Demo:** https://goodsqc.github.io/
- **Discord QC Bot:** https://www.goodsqc.com/discord-bot

## License

MIT License — see [LICENSE](./LICENSE).
