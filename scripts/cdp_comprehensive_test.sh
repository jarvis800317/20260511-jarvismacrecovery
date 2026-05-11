#!/bin/bash
# CDP 問題全面測試腳本
# 嘗試多種方案，找到 macOS 上穩定的 Chrome CDP 操控方式

LOG="/Users/handsome/.hermes/scripts/cdp_test_log_$(date +%H%M%S).txt"
echo "測試開始：$(date)" > "$LOG"

cleanup() {
    pkill -f "Google Chrome" 2>/dev/null
    pkill -f "Chrome Helper" 2>/dev/null
    sleep 2
}
cleanup

echo "=== 測試 1: 一般啟動（無 --no-sandbox）===" >> "$LOG"
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/cdp-test1 2>/dev/null &
sleep 5
curl -s --connect-timeout 5 http://localhost:9222/json/version >> "$LOG" 2>&1
RESULT1=$?
echo "連線結果: $RESULT1" >> "$LOG"
lsof -i :9222 >> "$LOG" 2>&1
cleanup

echo "" >> "$LOG"
echo "=== 測試 2: 移除 --disable-gpu-sandbox ===" >> "$LOG"
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/cdp-test2 --no-sandbox 2>/dev/null &
sleep 5
curl -s --connect-timeout 5 http://localhost:9222/json/version >> "$LOG" 2>&1
RESULT2=$?
echo "連線結果: $RESULT2" >> "$LOG"
lsof -i :9222 >> "$LOG" 2>&1
cleanup

echo "" >> "$LOG"
echo "=== 測試 3: 使用 --remote-debugging-pipe ===" >> "$LOG"
rm -f /tmp/chrome-debug-pipe
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-pipe --user-data-dir=/tmp/cdp-test3 --no-sandbox 2>/dev/null &
sleep 5
# pipe 模式需要用 stdin/stdout 通訊，Node.js 無法直接用
# 只確認程序有啟動
ps aux | grep "Chrome.*pipe" | grep -v grep | head -2 >> "$LOG" 2>&1
cleanup

echo "" >> "$LOG"
echo "=== 測試 4: 單一分頁 WS 測試（縮小范圍）===" >> "$LOG"
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/cdp-test4 --no-sandbox 2>/dev/null &
sleep 6
TAB_JSON=$(curl -s --connect-timeout 5 http://localhost:9222/json 2>&1)
echo "分頁資料: $TAB_JSON" >> "$LOG"
TAB_COUNT=$(echo "$TAB_JSON" | python3 -c "import sys,json; print(len(json.load(sys.stdin)))" 2>&1)
echo "分頁數量: $TAB_COUNT" >> "$LOG"

# 嘗試 CDP 指令
WS_URL=$(echo "$TAB_JSON" | python3 -c "import sys,json; tabs=json.load(sys.stdin); print(tabs[0]['webSocketDebuggerUrl'])" 2>&1)
echo "WS URL: $WS_URL" >> "$LOG"

# 用 node 測試簡單 CDP（5秒超時）
NODE_PATH=~/.hermes/node/lib/node_modules node -e "
const WebSocket = require('ws');
const ws = new WebSocket('$WS_URL');
const results = [];
ws.on('open', () => {
    // 測試 Runtime.evaluate
    ws.send(JSON.stringify({id:1,method:'Runtime.evaluate',params:{expression:'1+1'}}));
    setTimeout(()=>{
        if(results.length===0) { console.log('TIMEOUT_5s'); ws.close(); }
    }, 5000);
});
ws.on('message', msg => {
    results.push(msg.toString());
    const r = JSON.parse(msg.toString());
    if(r.id===1) {
        console.log('Runtime.evaluate 回應:', JSON.stringify(r.result));
        ws.close();
    }
});
ws.on('error', e => console.log('WS error:', e.message));
" >> "$LOG" 2>&1

cleanup

echo "" >> "$LOG"
echo "=== 測試 5: Playwright 測試 ===" >> "$LOG"
# 用 playwright 啟動 Chrome 並測試
NODE_PATH=~/.hermes/node/lib/node_modules node -e "
const { chromium } = require('playwright');
(async () => {
    const browser = await chromium.launch({
        args: ['--no-sandbox', '--disable-setuid-sandbox', '--remote-debugging-port=9223']
    });
    const page = await browser.newPage();
    await page.goto('https://tw.buy.yahoo.com/');
    await page.waitForTimeout(5000);
    const title = await page.title();
    console.log('Playwright 標題:', title);
    const url = page.url();
    console.log('Playwright URL:', url);
    // 嘗試填入搜尋
    try {
        await page.fill('input[type=search], searchbox', '電競電腦');
        await page.keyboard.press('Enter');
        await page.waitForTimeout(5000);
        console.log('搜尋後 URL:', page.url());
    } catch(e) {
        console.log('Playwright 填入失敗:', e.message);
    }
    await browser.close();
    console.log('Playwright 測試完成');
})().catch(e => console.log('Playwright 錯誤:', e.message));
" >> "$LOG" 2>&1

# 檢查 playwright 是否監聽 9223
lsof -i :9223 >> "$LOG" 2>&1
cleanup

echo "" >> "$LOG"
echo "=== 測試 6: 檢查 Chrome Remote Desktop 是否干擾 ===" >> "$LOG"
ps aux | grep "remoting_me2me" | grep -v grep >> "$LOG" 2>&1
cleanup

echo "測試結束：$(date)" >> "$LOG"
echo "完成" >> "$LOG"