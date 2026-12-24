"""
china_shopping_link_parser
Zero-dependency Python 3 URL parser and normalizer for Taobao, Tmall, Weidian,
1688, and cross-border shopping agent URLs.

Maintained by GoodsQC (https://www.goodsqc.com/)
License: MIT
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import parse_qs, unquote, urlparse

PLATFORM_ALIASES = {
    "weidian": "weidian",
    "wd": "weidian",
    "micro": "weidian",
    "koudai": "weidian",
    "1688": "1688",
    "ali_1688": "1688",
    "ali1688": "1688",
    "alibaba1688": "1688",
    "taobao": "taobao",
    "tmall": "taobao",
    "tb": "taobao",
    "taobaodirect": "taobao",
}

NUMERIC_ID_RE = re.compile(r"^\d{6,}$")
PATH_SEGMENT_RE = re.compile(
    r"/(?:product|item|goods)/(weidian|taobao|tmall|1688|wd|tb|ali_1688|ali1688)/(\d{6,})",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ParsedItem:
    platform: str
    item_id: str
    marketplace_url: str
    goodsqc_url: str


def normalize_platform(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    cleaned = value.strip().lower()
    if cleaned in PLATFORM_ALIASES:
        return PLATFORM_ALIASES[cleaned]
    if "weidian" in cleaned:
        return "weidian"
    if "1688" in cleaned:
        return "1688"
    if "taobao" in cleaned or "tmall" in cleaned:
        return "taobao"
    return None


def build_canonical_marketplace_url(platform: str, item_id: str) -> str:
    if platform == "weidian":
        return f"https://weidian.com/item.html?itemID={item_id}"
    if platform == "1688":
        return f"https://detail.1688.com/offer/{item_id}.html"
    if platform == "taobao":
        return f"https://item.taobao.com/item.htm?id={item_id}"
    raise ValueError(f"Unsupported platform: {platform}")


def build_goodsqc_url(platform: str, item_id: str) -> str:
    return f"https://www.goodsqc.com/product/{platform}/{item_id}"


def _first_param(qs: dict[str, list[str]], *keys: str) -> Optional[str]:
    for key in keys:
        vals = qs.get(key)
        if vals and vals[0]:
            return vals[0]
    return None


def parse_shopping_url(raw_url: str, depth: int = 0) -> Optional[ParsedItem]:
    """Parse a direct Chinese marketplace or shopping-agent URL into canonical IDs."""
    if not raw_url or depth > 3:
        return None
    parsed = urlparse(raw_url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None

    host = parsed.hostname.lower() if parsed.hostname else ""
    qs = parse_qs(parsed.query)

    # 1. Unwrap nested URL parameters commonly used by shopping agents
    for key in ("url", "link", "productLink", "itemUrl", "target"):
        nested = _first_param(qs, key)
        if nested:
            decoded = unquote(nested)
            if decoded.startswith(("http://", "https://")):
                inner = parse_shopping_url(decoded, depth + 1)
                if inner:
                    return inner

    platform: Optional[str] = None
    item_id: Optional[str] = None

    # 2. Direct marketplace domains
    if "weidian.com" in host:
        platform = "weidian"
        m = re.search(r"(\d{6,})", parsed.path)
        item_id = _first_param(qs, "itemID", "itemId", "id") or (m.group(1) if m else None)
    elif "1688.com" in host:
        platform = "1688"
        m = re.search(r"offer/(\d{6,})", parsed.path, re.IGNORECASE)
        item_id = (m.group(1) if m else None) or _first_param(qs, "offerId", "id")
    elif "taobao.com" in host or "tmall.com" in host:
        platform = "taobao"
        m = re.search(r"i(\d{6,})\.htm", parsed.path, re.IGNORECASE)
        item_id = _first_param(qs, "id", "itemId") or (m.group(1) if m else None)
    else:
        # 3. Shopping-agent & aggregator wrapper URLs
        raw_plat = _first_param(qs, "shop_type", "platform", "source", "channel", "type")
        raw_id = _first_param(qs, "id", "itemId", "itemID", "spuNo", "goodsId")
        if raw_plat and raw_id:
            platform = normalize_platform(raw_plat)
            item_id = raw_id
        if not platform or not item_id:
            seg = PATH_SEGMENT_RE.search(parsed.path)
            if seg:
                platform = normalize_platform(seg.group(1))
                item_id = seg.group(2)

    if not platform or not item_id or not NUMERIC_ID_RE.match(item_id):
        return None

    return ParsedItem(
        platform=platform,
        item_id=item_id,
        marketplace_url=build_canonical_marketplace_url(platform, item_id),
        goodsqc_url=build_goodsqc_url(platform, item_id),
    )
