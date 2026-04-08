@echo off
chcp 65001 > nul
cd /d "e:\AI編碼\AG-SR"
echo 正在啟動 Antigravity Screen Rec...
"e:\AI編碼\.venv\Scripts\python.exe" "main.py"
echo.
echo ========================================
echo 若程式發生錯誤（閃退），錯誤訊息會顯示在上方。
echo 請將上方的錯誤訊息複製貼給我，幫助排除問題！
echo ========================================
pause
