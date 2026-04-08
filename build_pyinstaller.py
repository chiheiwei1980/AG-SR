import os
import subprocess
import customtkinter
import sys

try:
    ctk_path = os.path.dirname(customtkinter.__file__)
except Exception as e:
    print(f"Error finding customtkinter path: {e}")
    sys.exit(1)

# PyInstaller 打包參數
pyinstaller_args = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm",                      # 覆寫輸出目錄
    "--onedir",                         # 雖然單檔很方便，但目錄模式執行較快且較少被防毒軟體誤判為惡意解壓縮行為
    "--windowed",                       # 隱藏終端機背景視窗，符合 GUI 應用程式體驗
    "--name=AG-SR",                     # 指定執行檔名稱
    "--manifest=app.manifest",          # 嵌入 Manifest 降低企業防毒 (Trend Micro) 誤判率
    f"--add-data={ctk_path};customtkinter/", # 將 customtkinter 靜態資源打包
    "main.py"
]

print("==================================================")
print("開始使用 PyInstaller 將 AG-SR 打包為 .exe 執行檔...")
print("為符合企業安全規範，已加入 app.manifest 聲明權限 (asInvoker)。")
print("使用 --onedir (目錄模式)以降低防毒啟發式掃描之疑慮。")
print("==================================================")
print("執行指令：", " ".join(pyinstaller_args))
print("==================================================")

subprocess.run(pyinstaller_args)

print("\n打包完成！如果發生 ModuleNotFoundError，請確保所需套件已安裝。")
print("執行檔位於：dist/AG-SR/AG-SR.exe")
