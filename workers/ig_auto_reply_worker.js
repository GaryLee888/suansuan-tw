/**
 * 《算算日子 SuanSuan》24 小時全自動 IG 留言回覆 ＋ 自動私訊導購機器人 (Cloudflare Worker 免費版)
 *
 * 功能：
 * 1. 當讀者在 IG 貼文底下留言包含「薪水」「補助」「育兒」「房貸」（或「試算」「+1」）：
 *    - 自動在該則留言下方公開回覆（衝高貼文互動率，觸發 IG 演算法免費推流！）
 *    - 同步自動私訊（Private Reply）把對應的一鍵計算機與高轉換省錢排行榜傳進讀者小盒子！
 * 2. 當讀者直接私訊 IG 小盒子輸入關鍵字：
 *    - 1 秒自動回覆對應工具與導購連結，全年無休免人工客服！
 *
 * 所需環境變數 (Cloudflare Worker Settings -> Variables and Secrets)：
 * - VERIFY_TOKEN: 您自訂的一組驗證密碼（例如 suansuan_verify_2026，填在 Meta Webhook 後台）
 * - IG_ACCESS_TOKEN: Meta Instagram Graph API 權杖
 * - IG_USER_ID: 您的 Instagram 專業帳號 ID
 * - SITE_BASE_URL: 您的網站網址（例如 https://suansuan-tw.pages.dev）
 */

const KEYWORD_FLOWS = [
  {
    triggers: ["薪水", "薪資", "勞保", "健保", "勞退", "實領"],
    publicReply: "阿算已經把【2026-2027 薪資實領＆勞退節稅計算機】傳到你的私訊小盒子囉！記得去收信 🧮✨",
    buildDm: (base) =>
      `嗨！我是阿算 🧮 這是你剛才索取的免費薪資精算工具：\n\n` +
      `💰 【2026-2027 薪資實領＆勞退省稅計算機】\n👉 ${base}/tools/salary-calculator/\n\n` +
      `🏦 【限時領 $500+ 開戶禮：台新 Richart($300)・永豐大戶($200)・王道銀行排行】\n👉 ${base}/guides/digital-banks/\n\n` +
      `隨時輸入「補助」「育兒」或「房貸」也能自動領取其他試算機喔！`
  },
  {
    triggers: ["補助", "租屋", "租金", "房租"],
    publicReply: "阿算已經把【全台 22 縣市租金補貼＆新婚育兒加碼試算機】私訊給你囉！快去小盒子看看 🏠✨",
    buildDm: (base) =>
      `嗨！我是阿算 🧮 這是你索取的租屋補助資格試算機（免房東同意）：\n\n` +
      `🏠 【300億租金補貼・22縣市門檻與新婚 1.5 倍試算】\n👉 ${base}/tools/rent-subsidy/\n\n` +
      `💳 【水電瓦斯・生活帳單最高 3.8%~5% 回饋神卡整理】\n👉 ${base}/guides/cashback-cards/`
  },
  {
    triggers: ["育兒", "托育", "保母", "公托", "留停", "寶寶"],
    publicReply: "爸媽辛苦了！阿算已經把【育兒津貼・托育補助＆以日育嬰留停計算機】傳到你私訊囉 👶✨",
    buildDm: (base) =>
      `嗨！爸媽辛苦了 🧮 這是幫你整理好的育兒補助一鍵試算：\n\n` +
      `👶 【0-6歲育兒津貼 vs 準公共＆單日彈性育嬰留停計算機】\n👉 ${base}/tools/childcare-calculator/\n\n` +
      `📦 【尿布奶粉官方旗艦箱購省 20% 領券清單】\n👉 ${base}/guides/family-shopping/`
  },
  {
    triggers: ["房貸", "買房", "青安", "寬限期", "貸款", "省息"],
    publicReply: "阿算已經把【房貸 20/30/40 年期＆提前還款省息試算機】傳進你的私訊小盒子囉 🏡✨",
    buildDm: (base) =>
      `嗨！我是阿算 🧮 快來算算怎麼幫家裡省下幾十萬利息：\n\n` +
      `🏡 【房貸月付金＆每月順手多還 3,000 元省息計算機】\n👉 ${base}/tools/mortgage-calculator/\n\n` +
      `📉 【低利信貸整合＆新青安減壓指南】\n👉 ${base}/guides/loan-rates/`
  }
];

const DEFAULT_FLOW = {
  publicReply: "阿算已經把【四大免費家庭精算機傳送門】私訊到你的小盒子囉！記得查看訊息 🧮✨",
  buildDm: (base) =>
    `嗨！我是阿算 🧮 歡迎來到《算算日子》家庭省錢精算室！\n\n` +
    `👇 點此打開全部 4 大免費計算機與省錢排行榜：\n👉 ${base}/links/\n\n` +
    `你也可以直接回覆關鍵字：【薪水】【補助】【育兒】或【房貸】索取單項工具！`
};

function matchFlow(text) {
  const clean = (text || "").trim().toLowerCase();
  for (const flow of KEYWORD_FLOWS) {
    if (flow.triggers.some((kw) => clean.includes(kw))) {
      return flow;
    }
  }
  if (clean.includes("+1") || clean.includes("試算") || clean.includes("連結") || clean.includes("選單")) {
    return DEFAULT_FLOW;
  }
  return null;
}

async function igGraphPost(path, bodyObj, token) {
  const url = `https://graph.facebook.com/v21.0/${path}?access_token=${encodeURIComponent(token)}`;
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(bodyObj)
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // 1. Meta Webhook 驗證握手 (GET)
    if (request.method === "GET") {
      const mode = url.searchParams.get("hub.mode");
      const token = url.searchParams.get("hub.verify_token");
      const challenge = url.searchParams.get("hub.challenge");
      if (mode === "subscribe" && token === env.VERIFY_TOKEN) {
        return new Response(challenge, { status: 200 });
      }
      return new Response("SuanSuan Auto-Reply Bot Active", { status: 200 });
    }

    // 2. 接收 IG 留言與私訊事件 (POST)
    if (request.method === "POST") {
      const payload = await request.json();
      const base = (env.SITE_BASE_URL || "https://garylee888.github.io/suansuan-tw").replace(/\/$/, "");
      const token = env.IG_ACCESS_TOKEN;
      const igUserId = env.IG_USER_ID;

      if (!token || !igUserId) {
        return new Response("Missing IG credentials", { status: 200 });
      }

      for (const entry of payload.entry || []) {
        // A. 處理貼文底下的公開留言 (Comments)
        for (const change of entry.changes || []) {
          if (change.field === "comments" && change.value) {
            const commentId = change.value.id;
            const commentText = change.value.text || "";
            const fromId = change.value.from && change.value.from.id;

            // 忽略帳號自己發出的留言，避免無限迴圈
            if (fromId && String(fromId) === String(igUserId)) continue;

            const flow = matchFlow(commentText);
            if (flow && commentId) {
              // 1) 公開回覆該留言
              await igGraphPost(`${commentId}/replies`, { message: flow.publicReply }, token);
              // 2) 私訊傳送試算與導購連結 (Private Reply)
              await igGraphPost(
                `${igUserId}/messages`,
                {
                  recipient: { comment_id: commentId },
                  message: { text: flow.buildDm(base) }
                },
                token
              );
            }
          }
        }

        // B. 處理小盒子直接私訊 (Direct Messages)
        for (const msgEvent of entry.messaging || []) {
          const senderId = msgEvent.sender && msgEvent.sender.id;
          const msgText = msgEvent.message && msgEvent.message.text;
          const isEcho = msgEvent.message && msgEvent.message.is_echo;

          if (isEcho || !senderId || String(senderId) === String(igUserId) || !msgText) continue;

          const flow = matchFlow(msgText) || DEFAULT_FLOW;
          await igGraphPost(
            `${igUserId}/messages`,
            {
              recipient: { id: senderId },
              message: { text: flow.buildDm(base) }
            },
            token
          );
        }
      }

      return new Response("EVENT_RECEIVED", { status: 200 });
    }

    return new Response("Method Not Allowed", { status: 405 });
  }
};
