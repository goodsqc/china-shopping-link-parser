/**
 * china-shopping-link-parser
 * Zero-dependency URL parser & normalizer for Taobao, Tmall, Weidian, 1688,
 * and cross-border shopping agent product URLs.
 *
 * Maintained by GoodsQC (https://www.goodsqc.com/)
 * License: MIT
 */

const PLATFORM_ALIASES = new Map([
  ['weidian', 'weidian'],
  ['wd', 'weidian'],
  ['micro', 'weidian'],
  ['koudai', 'weidian'],
  ['1688', '1688'],
  ['ali_1688', '1688'],
  ['ali1688', '1688'],
  ['alibaba1688', '1688'],
  ['taobao', 'taobao'],
  ['tmall', 'taobao'],
  ['tb', 'taobao'],
  ['taobaodirect', 'taobao'],
]);

/**
 * Normalize raw marketplace or agent platform codes to canonical GoodsQC slugs.
 * @param {string | null | undefined} value
 * @returns {'taobao' | 'weidian' | '1688' | null}
 */
export function normalizePlatform(value) {
  if (!value) return null;
  const cleaned = String(value).trim().toLowerCase();
  if (PLATFORM_ALIASES.has(cleaned)) return PLATFORM_ALIASES.get(cleaned);
  if (cleaned.includes('weidian')) return 'weidian';
  if (cleaned.includes('1688')) return '1688';
  if (cleaned.includes('taobao') || cleaned.includes('tmall')) return 'taobao';
  return null;
}

/**
 * Build canonical marketplace URL from platform and numeric item ID.
 * @param {'taobao' | 'weidian' | '1688'} platform
 * @param {string} itemId
 * @returns {string}
 */
export function buildCanonicalMarketplaceUrl(platform, itemId) {
  switch (platform) {
    case 'weidian':
      return `https://weidian.com/item.html?itemID=${itemId}`;
    case '1688':
      return `https://detail.1688.com/offer/${itemId}.html`;
    case 'taobao':
      return `https://item.taobao.com/item.htm?id=${itemId}`;
    default:
      throw new Error(`Unsupported platform: ${platform}`);
  }
}

/**
 * Build direct GoodsQC warehouse QC photo lookup URL.
 * @param {'taobao' | 'weidian' | '1688'} platform
 * @param {string} itemId
 * @returns {string}
 */
export function buildGoodsQcUrl(platform, itemId) {
  return `https://www.goodsqc.com/product/${platform}/${itemId}`;
}

/**
 * Parse a direct Chinese marketplace URL or a shopping-agent wrapper URL.
 * Supports: Taobao, Tmall, Weidian, 1688, KakoBuy, Oopbuy, LitBuy, CNFans,
 * ACBuy, AllChinaBuy, Mulebuy, JoyaBuy/JoyaGoo, Superbuy, CSSBuy, Hipobuy,
 * WheeBuy, USFans, and GoodsQC links.
 *
 * @param {string} rawUrl
 * @param {number} [depth=0]
 * @returns {{ platform: 'taobao' | 'weidian' | '1688', itemId: string, marketplaceUrl: string, goodsqcUrl: string } | null}
 */
export function parseShoppingUrl(rawUrl, depth = 0) {
  if (!rawUrl || depth > 3) return null;
  let parsed;
  try {
    parsed = new URL(String(rawUrl).trim());
  } catch {
    return null;
  }

  const host = parsed.hostname.toLowerCase();
  const params = parsed.searchParams;

  // 1. Unwrap nested marketplace URLs embedded in agent query params
  for (const key of ['url', 'link', 'productLink', 'itemUrl', 'target']) {
    const nested = params.get(key);
    if (nested) {
      let decoded = nested;
      try {
        decoded = decodeURIComponent(nested);
      } catch {
        // keep original if malformed percent-encoding
      }
      if (/^https?:\/\//i.test(decoded)) {
        const inner = parseShoppingUrl(decoded, depth + 1);
        if (inner) return inner;
      }
    }
  }

  let platform = null;
  let itemId = null;

  // 2. Direct marketplace hosts
  if (host.includes('weidian.com')) {
    platform = 'weidian';
    itemId =
      params.get('itemID') ||
      params.get('itemId') ||
      params.get('id') ||
      (parsed.pathname.match(/(\d{6,})/) || [])[1];
  } else if (host.includes('1688.com')) {
    platform = '1688';
    itemId =
      (parsed.pathname.match(/offer\/(\d{6,})/i) || [])[1] ||
      params.get('offerId') ||
      params.get('id');
  } else if (host.includes('taobao.com') || host.includes('tmall.com')) {
    platform = 'taobao';
    itemId =
      params.get('id') ||
      params.get('itemId') ||
      (parsed.pathname.match(/i(\d{6,})\.htm/i) || [])[1];
  } else {
    // 3. Agent & QC aggregator wrapper formats (query params or path segments)
    const rawPlat =
      params.get('shop_type') ||
      params.get('platform') ||
      params.get('source') ||
      params.get('channel') ||
      params.get('type');
    const rawId =
      params.get('id') ||
      params.get('itemId') ||
      params.get('itemID') ||
      params.get('spuNo') ||
      params.get('goodsId');

    if (rawPlat && rawId) {
      platform = normalizePlatform(rawPlat);
      itemId = rawId;
    }

    if (!platform || !itemId) {
      const seg = parsed.pathname.match(
        /\/(?:product|item|goods)\/(weidian|taobao|tmall|1688|wd|tb|ali_1688|ali1688)\/(\d{6,})/i
      );
      if (seg) {
        platform = normalizePlatform(seg[1]);
        itemId = seg[2];
      }
    }
  }

  if (!platform || !itemId || !/^\d{6,}$/.test(String(itemId))) {
    return null;
  }

  const cleanId = String(itemId);
  return {
    platform,
    itemId: cleanId,
    marketplaceUrl: buildCanonicalMarketplaceUrl(platform, cleanId),
    goodsqcUrl: buildGoodsQcUrl(platform, cleanId),
  };
}
