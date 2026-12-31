// 在 cursor-ide-browser 的 browser_cdp(Runtime.evaluate) 中执行。
// 作用：检测抖音搜索页是否被登录墙/验证码拦截；优先从综合页瀑布流卡片的 React Fiber
// 提取完整视频/图文元数据（含精确四维互动与作者 secUid），未命中时回退至 DOM 链接提取。
(() => {
  const bodyText = (document.body && document.body.innerText) || "";
  const url = location.href;
  const title = document.title || "";

  // 1. 检测验证码与登录拦截
  const captchaSignals = [
    "请完成下列验证",
    "拖动滑块",
    "验证中心",
    "安全验证",
    "点击两个形状相同",
  ];
  if (title.includes("验证码")) {
    return { status: "captcha_required", url, reason: "title:" + title, items: [] };
  }
  for (const sig of captchaSignals) {
    if (bodyText.includes(sig)) {
      return { status: "captcha_required", url, reason: sig, items: [] };
    }
  }

  const loginSignals = [
    "登录后即可搜索更多精彩视频",
    "登录后查看更多精彩内容",
    "打开「抖音APP」点击左上角扫一扫",
  ];
  const hasLoginWall = loginSignals.some((sig) => bodyText.includes(sig));

  const seen = new Set();
  const items = [];

  // 2. 优先通道：综合搜索页（?type=general）瀑布流卡片 React Fiber 提取
  const waterfallCards = Array.from(document.querySelectorAll('[id^="waterfall_item_"]'));
  for (const el of waterfallCards) {
    const k = Object.keys(el).find((x) => x.startsWith("__reactFiber"));
    let node = k ? el[k] : null;
    let info = null;
    for (let d = 0; d < 8 && node; d++) {
      const p = node.memoizedProps || {};
      const cand =
        p.awemeInfo || p.data?.awemeInfo || p.item?.awemeInfo || p.data || p.item;
      if (cand && (cand.awemeInfo || cand.awemeId || cand.stats)) {
        info = cand.awemeInfo || cand;
        break;
      }
      node = node.return;
    }

    const idFromDom = (el.id || "").replace(/^waterfall_item_/, "");
    const videoId = String(info?.awemeId || idFromDom || "");
    if (!/^\d{16,22}$/.test(videoId) || seen.has(videoId)) continue;
    seen.add(videoId);

    const stats = info?.stats || {};
    const author = info?.authorInfo || {};
    items.push({
      video_id: videoId,
      url: "https://www.douyin.com/video/" + videoId,
      aweme_type: info?.awemeType ?? null,
      desc: info?.desc || "",
      create_time: info?.createTime || 0,
      duration_sec: info?.video?.duration ? Math.round(info.video.duration / 1000) : 0,
      digg_count: stats.diggCount ?? null,
      comment_count: stats.commentCount ?? null,
      collect_count: stats.collectCount ?? null,
      share_count: stats.shareCount ?? null,
      author_name: author.nickname || "",
      author_sec_uid: author.secUid || "",
      card_title: (info?.desc || "").slice(0, 120),
      card_author: author.nickname || "",
    });
  }

  // 3. 兜底通道：直接解析 DOM 中的 /video/<id> 链接
  if (items.length === 0) {
    const anchors = Array.from(document.querySelectorAll('a[href*="/video/"]'));
    const extractLike = (text) => {
      const lines = text.split("\n").map((s) => s.trim()).filter(Boolean);
      for (const line of lines) {
        if (/^\d+(?:\.\d+)?[万亿wW]?$/.test(line)) return line;
      }
      return "";
    };
    const extractTime = (text) => {
      const m = text.match(
        /(\d+\s*(?:分钟|小时|天|周|个月|月|年)前|\d{4}[-./年]\d{1,2}[-./月]\d{1,2}日?|昨天|刚刚)/
      );
      return m ? m[1] : "";
    };

    for (const a of anchors) {
      const href = a.getAttribute("href") || "";
      const m = href.match(/\/video\/(\d{16,22})/);
      if (!m) continue;
      const videoId = m[1];
      if (seen.has(videoId)) continue;
      seen.add(videoId);

      let card = a.closest("li") || a.parentElement;
      const cardText = ((card && card.innerText) || a.innerText || "").trim();
      if (href.includes("Baiduspider") || cardText.includes("京ICP备")) continue;
      const lines = cardText.split("\n").map((s) => s.trim()).filter(Boolean);
      const cardAuthor = (lines.find((l) => l.startsWith("@")) || "").replace(/^@/, "").trim();
      const cardLikeText = extractLike(cardText);
      const cardTimeText = extractTime(cardText);
      const cardTitle = (
        lines.find(
          (l) =>
            l !== cardLikeText &&
            l !== cardTimeText &&
            !l.startsWith("@") &&
            !/^\d{1,2}:\d{2}$/.test(l) &&
            l !== cardAuthor &&
            l.length >= 4
        ) || ""
      ).slice(0, 120);

      items.push({
        video_id: videoId,
        url: "https://www.douyin.com/video/" + videoId,
        card_title: cardTitle,
        card_author: cardAuthor,
        card_like_text: cardLikeText,
        card_time_text: cardTimeText,
      });
    }
  }

  if (items.length === 0 && hasLoginWall) {
    return { status: "login_required", url, reason: "抖音站内搜索需要扫码登录", items: [] };
  }
  if (items.length === 0) {
    return {
      status: "empty_or_loading",
      url,
      has_login_wall: hasLoginWall,
      snippet: bodyText.slice(0, 300),
      items: [],
    };
  }

  return {
    status: "ok",
    url,
    has_login_wall: hasLoginWall,
    extraction_mode: waterfallCards.length > 0 ? "react_fiber" : "dom_links",
    count: items.length,
    items,
  };
})();
