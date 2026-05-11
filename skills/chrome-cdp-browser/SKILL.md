# Chrome CDP Browser Automation

## What
用 Chrome DevTools Protocol (CDP) 遙控本機 Chrome 瀏覽器，執行自動化操作（搜尋、過濾、截圖、資料抓取）。適用於 PChome 24h、Yahoo 購物等動態 JS 渲染網站。

## Prerequisites
- macOS（Mac mini）
- Google Chrome 已安裝
- Node.js + ws 模組

```bash
# 安裝 ws（如果還沒有）
cd ~/.hermes && npm install ws
# 或全域：npm install -g ws
```

## Setup

### 1. 啟動 Chrome（攜帶 CDP port）
```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --remote-debugging-port=9222 \
  --user-data-dir=/tmp/chrome-debug-cdp \
  "https://..."  # 可選：直接開指定 URL
```

**⚠️ 注意：絕對不要加 `--no-sandbox`**，那會破壞 CDP WS 连接（Chrome 147+ 的環境問題，詳見坑 1）。

### 2. 取得分頁 WebSocket URL
```bash
# 列出所有分頁
curl -s http://localhost:9222/json | python3 -c "
import sys,json
d=json.load(sys.stdin)
for t in d:
  if t['type']=='page':
    print('URL:', t['url'])
    print('WS:', t['webSocketDebuggerUrl'])
"
```

### 3. Node.js 連線腳本（最小範例）
```javascript
const WebSocket = require('ws');
const fetch = require('fetch').default; // Node 18+內建

const PORT = 9222;
let id = 0;
const pending = new Map();
let ws = null;

async function connect() {
  const jres = await fetch(`http://localhost:${PORT}/json`);
  const targets = await jres.json();
  const page = targets.find(t => t.type === 'page');
  ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.on('open', res); ws.on('error', rej); });
  ws.on('message', (raw) => {
    const msg = JSON.parse(raw.toString());
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    }
  });
}

async function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const cid = ++id;
    pending.set(cid, resolve);
    ws.send(JSON.stringify({ id: cid, method, params }));
    setTimeout(() => {
      if (pending.has(cid)) {
        pending.delete(cid);
        reject(new Error(`[${method}] Timeout`));
      }
    }, 30000);
  });
}

// 使用
await connect();
await send('Page.enable');
await send('Runtime.enable');
const r = await send('Runtime.evaluate', { expression: '1+1' });
console.log(r.result.result.value); // 2
ws.close();
```

---

## 核心陷阱（必讀）

### 坑 1：`ws.once` 只消費第一個訊息（Chrome 147+）
**症狀：** 所有 `Page.*` 指令（navigate、captureScreenshot）30 秒超時。

**根因：** 許多網路上的 CDP 教學用 `ws.once('message', ...)` 接收回應。但 `ws.once` 只取第一個抵達的訊息。Chrome 在 `Page.navigate` 回應之前，會先送 `Page.frameNavigated` 之類的**事件訊息**，所以 navigate 的回應永遠等不到。

**修復：** 用 `ws.on` + `Map{id→resolve}` 配對訊息：
```javascript
// ❌ 錯誤（網路教學常見）
ws.once('message', (data) => resolve(JSON.parse(data)));

ws.send(JSON.stringify({ id: 1, method: 'Page.navigate', params: {...} }));
// 第一個訊息如果是事件，resolve 被提前呼叫，navigate 回應永遠被忽略

// ✅ 正確（已驗證可行）
const pending = new Map();
ws.on('message', (raw) => {
  const msg = JSON.parse(raw.toString());
  if (msg.id && pending.has(msg.id)) {
    pending.get(msg.id)(msg);
    pending.delete(msg.id);
  }
});
async function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const cid = ++id;
    pending.set(cid, resolve);
    ws.send(JSON.stringify({ id: cid, method, params }));
    setTimeout(() => { if (pending.has(cid)) { pending.delete(cid); reject(new Error(`[${method}] Timeout`)); } }, 30000);
  });
}
```

**不需要 `Target.attachToTarget` + `flatten:true`** — 直接用 `/json` 取得的 page-level WS URL 就能送 `Page.*` 指令。

---

### 坑 2：分頁全部關閉時 `/json` 回傳空陣列
**症狀：** `curl -s http://localhost:9222/json` 回 `[]`，無法取得 page WS URL。

**修復：** 從 browser-level WS（`/json/version` 的 `webSocketDebuggerUrl`）建立新分頁：
```javascript
const vres = await fetch(`http://localhost:${PORT}/json/version`);
const vdata = await vres.json();
const browserWs = new WebSocket(vdata.webSocketDebuggerUrl);
// 或直接用 /json 的第一個 target（type=page 或 service-worker）
// 然後用 Target.createTarget 建立新分頁
const newTab = await sendFromBrowserWs(browserWs, 'Target.createTarget', {
  url: 'about:blank'
});
const newWsUrl = newTab.result.targetId;
// 用 newWsUrl 連上新分頁
```

**實際有效做法：** 直接重啟 Chrome 並在命令列附上目標 URL（見上方「啟動 Chrome」），就不用處理這個。

---

### 坑 3：PChome 24h 的 Next.js SSR + Shadow DOM
**問題：**
1. 商品資料藏在 `self.__next_f.push([1,"..."])` 格式的 SCRIPT 標籤中，是雙重轉義的 JSON，無法用正規直接解析。
2. 左側過濾器是 Web Component，無法用 `document.querySelector` 直接查到內部文字。
3. `document.body.innerText` **可以**抓到過濾器的可見文字。

**觀察到的關鍵：**
- PChome 的品牌 URL 參數是 `brands=1_391`（代碼動態產生，點了連結才知道）
- 價格 URL 參數是 `price=60000-80000`
- **直接用 URL 參數導航最可靠：** `https://24h.pchome.com.tw/search/?q=電競筆電&brands=1_391&price=60000-80000`

---

### 坑 4：Yahoo 購物中心搜尋框不支援 Enter 鍵
**問題：** Yahoo 首頁的搜尋框在按下 Enter 後不會觸發搜尋（可能是 JS 事件監聽特定按鍵或按鈕）。

**修復：** 直接用 URL 導航到搜尋結果頁：
```
https://tw.buy.yahoo.com/search/product?p=電競筆電
```
繞過搜尋框。

---

### 坑 5：`innerText` 抓到的是搜尋框 placeholder（母親節）
**問題：** Yahoo 首頁有多個 input，`innerText` 抓到的是 `placeholder="母親節"` 之類的干擾文字。

**修復：** 以 `window.location.href` 和 `document.title` 確認 URL，用 `innerText` 確認商品內容，**不要**靠 `innerText` 確認搜尋框狀態。

---

## 電商網站操作流程

### PChome 24h
```javascript
// 1. 直接 URL 導航（含品牌+價格參數）
await send('Page.navigate', {
  url: 'https://24h.pchome.com.tw/search/?q=%E9%9B%BB%E7%AB%B6%E7%AD%86%E9%9B%BB&brand=ASUS&price=60000-80000'
});
// brand=ASUS 是無效的（PChome 用 brands= 代碼），需點擊左側「華碩」連結

// 2. 點擊左側「華碩」品牌文字（LI 或 A 元素）
const clickAsus = await send('Runtime.evaluate', {
  expression: `(function() {
    const allEls = document.querySelectorAll('*');
    for (const el of allEls) {
      const text = el.textContent?.trim() || '';
      const inSidebar = !!el.closest('aside, [class*="sidebar"]');
      const rect = el.getBoundingClientRect();
      const visible = rect.width > 0;
      if (inSidebar && visible && (text === '華碩' || text === 'ASUS 華碩')) {
        el.scrollIntoView({ behavior: 'instant', block: 'center' });
        el.click();
        return 'OK: clicked [' + text + ']';
      }
    }
    return 'NOT FOUND';
  })()`
});

// 3. 價格 input（最低價/最高價）
const priceResult = await send('Runtime.evaluate', {
  expression: `(function() {
    const inputs = document.querySelectorAll('input');
    let min, max, confirm;
    inputs.forEach(inp => {
      const ph = (inp.placeholder || '').toLowerCase();
      if (ph.includes('最低')) min = inp;
      if (ph.includes('最高')) max = inp;
    });
    if (min) { min.value = '60000'; min.dispatchEvent(new Event('input', {bubbles:true})); }
    if (max) { max.value = '80000'; max.dispatchEvent(new Event('input', {bubbles:true})); }
    const btns = document.querySelectorAll('button');
    btns.forEach(b => { if (b.textContent.trim() === '確定') b.click(); });
    return 'done';
  })()`
});

// 4. 截圖
const ss = await send('Page.captureScreenshot');
fs.writeFileSync('/tmp/pchome.png', Buffer.from(ss.result.data, 'base64'));
```

### Yahoo 購物中心
```javascript
// 1. 直接 URL 導航
await send('Page.navigate', {
  url: 'https://tw.buy.yahoo.com/search/product?p=%E9%9B%BB%E7%AB%B6%E7%AD%86%E9%9B%BB'
});
await new Promise(r => setTimeout(r, 5000));

// 2. 點擊「ASUS 華碩」（LI 元素，不在 aside 裡）
const clickAsus = await send('Runtime.evaluate', {
  expression: `(function() {
    const allEls = document.querySelectorAll('*');
    for (const el of allEls) {
      const text = el.textContent?.trim() || '';
      const rect = el.getBoundingClientRect();
      if (text === 'ASUS 華碩' && rect.width > 0) {
        el.scrollIntoView({ behavior: 'instant', block: 'center' });
        el.click();
        return 'OK';
      }
    }
    return 'NOT FOUND';
  })()`
});
await new Promise(r => setTimeout(r, 5000));

// 3. 展開價格區 + 填入
await send('Runtime.evaluate', {
  expression: `(function() {
    const allEls = document.querySelectorAll('*');
    for (const el of allEls) {
      const text = el.textContent?.trim() || '';
      if (text === '價格') {
        const btn = el.closest('div')?.querySelector('button, [role="button"]');
        if (btn) { btn.scrollIntoView(); btn.click(); }
        return 'expanded';
      }
    }
    return 'no price section';
  })()`
});
await new Promise(r => setTimeout(r, 1000));

// 4. 填價格 + 確定
await send('Runtime.evaluate', {
  expression: `(function() {
    const inputs = document.querySelectorAll('input');
    let min, max;
    inputs.forEach(inp => {
      const ph = (inp.placeholder || '').toLowerCase();
      if (ph.includes('最低')) min = inp;
      if (ph.includes('最高')) max = inp;
    });
    if (min) { min.value = '60000'; min.dispatchEvent(new Event('input', {bubbles:true})); }
    if (max) { max.value = '80000'; max.dispatchEvent(new Event('input', {bubbles:true})); }
    document.querySelectorAll('button').forEach(b => {
      if (b.textContent.trim() === '確定') b.click();
    });
    return 'done';
  })()`
});
await new Promise(r => setTimeout(r, 5000));

// 5. 截圖
const ss = await send('Page.captureScreenshot');
fs.writeFileSync('/tmp/yahoo.png', Buffer.from(ss.result.data, 'base64'));
```

---

## 常用 CDP 指令對照表

| 動作 | CDP 指令 |
|------|----------|
| 截圖 | `Page.captureScreenshot` |
| 導航 | `Page.navigate { url }` |
| 執行 JS | `Runtime.evaluate { expression }` |
| 讀取 DOM 文字 | `Runtime.evaluate { expression: "document.body.innerText.substring(0,3000)" }` |
| 讀取 URL | `Runtime.evaluate { expression: "window.location.href" }` |
| 讀取標題 | `Runtime.evaluate { expression: "document.title" }` |
| 啟用 DOM 事件 | `Page.enable` |

---

## 驗證腳本（每次操作前建議先跑）
```javascript
// cdp_verify.js - 確認 WS 連線正常
async function verify() {
  await connect();
  await send('Page.enable');
  await send('Runtime.enable');
  const r = await send('Runtime.evaluate', { expression: '1+1' });
  console.assert(r.result.result.value === 2, 'CDP 連線失敗');
  console.log('✅ CDP 正常, WS URL:', ws.url);
}
```

---

## 疑難排斷

| 問題 | 解法 |
|------|------|
| `ws.once` 導致 Timeout | 改用 `ws.on` + `Map{id→resolve}`（見坑 1）|
| `/json` 空陣列 | 重啟 Chrome 並附上目標 URL，或用 `Target.createTarget` |
| `--no-sandbox` 造成超時 | 移除該參數，問題是 client-side bug 不是 Chrome 問題 |
| 商品 DOM 抓不到 | PChome/Yahoo 都用 JS 動態渲染，用 `document.body.innerText` 代替 |
| SCRIPT 標籤內容無法正規解析 | 直接用 URL 參數導航，跳過 DOM 操作 |
| 價格過濾 URL 沒更新 | Yahoo/PChome 用 AJAX 更新結果，URL 可能不變但內容已過濾 |

---

## 腳本檔案位置
- `~/.hermes/scripts/cdp_pchome_v9.js` — PChome 完整流程
- `~/.hermes/scripts/cdp_yahoo2.js` — Yahoo 購物完整流程
- `~/.hermes/scripts/cdp_flat_session_v2.js` — CDP WS 底層修復（已驗證）