import os
import subprocess
import customtkinter
import sys

try:
    ctk_path = os.path.dirname(customtkinter.__file__)
except Exception as e:
    print(f"Error finding customtkinter path: {e}")
    sys.exit(1)

nuitka_args = [
    sys.executable, "-m", "nuitka",
    "--standalone",                     # 獨立執行檔資料夾模式
    "--windows-console-mode=disable",   # 隱藏終端機
    "--plugin-enable=tk-inter",         # 啟用 tkinter 支援
    "--plugin-enable=numpy",            # 啟用 numpy 支援
    f"--include-data-dir={ctk_path}=customtkinter",
    "--assume-yes-for-downloads",       # 自動下載 C 編譯器
    "--output-dir=dist_nuitka",         # 獨立輸出目錄
    "main.py"
]

print("==================================================")
print("開始使用 Nuitka 進行 C 語言原生機器碼編譯...")
print("Nuitka 能徹底解決 PyInstaller 找不到特定 Python DLL 的問題，")
print("並將程式碼轉譯為 C++，能避開大多數防毒軟體的啟發式掃描。")
print("注意：編譯過程將需要 5 - 15 分鐘，請耐心等候。")
print("==================================================")
print("執行指令：", " ".join(nuitka_args))
print("==================================================")

subprocess.run(nuitka_args)

print("\n打包完成！如果發生執行錯誤，請檢查 Nuitka 命令提示字元輸出。")
print("您的應用程式位於：dist_nuitka/main.dist/main.exe")
