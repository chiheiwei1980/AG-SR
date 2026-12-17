import os
import subprocess
import sys

# 確保工作目錄為腳本所在資料夾
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

# PyInstaller 打包參數（資料夾模式 + 企業安全規範設定）
pyinstaller_args = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm",                      # 覆寫輸出目錄
    "--clean",                          # 清除快取避免殘留舊檔
    "--onedir",                         # 資料夾模式：免暫存解壓、啟動快且大幅降低企業防毒誤判
    "--windowed",                       # 隱藏終端機視窗，符合 GUI 應用程式體驗
    "--noupx",                          # 停用 UPX 加殼壓縮，避免觸發防毒啟發式掃描
    "--name=AG-SR",                     # 指定輸出名稱與執行檔名稱
    "--manifest=app.manifest",          # 嵌入標準 asInvoker Manifest 降低防毒警覺
    "--version-file=version_info.txt",  # 嵌入 Windows 版本中繼資料
    "--collect-all=customtkinter",      # 完整收錄 customtkinter 主題與字型資源
    "--collect-all=imageio_ffmpeg",     # 完整收錄 imageio_ffmpeg 與內建 ffmpeg 執行檔
    "main.py"
]

print("==================================================")
print("開始使用 PyInstaller 以資料夾模式 (--onedir) 打包 AG-SR...")
print("安全合規設定：asInvoker Manifest、版本資訊、停用 UPX。")
print("==================================================")
print("執行指令：", " ".join(pyinstaller_args))
print("==================================================")

subprocess.run(pyinstaller_args, check=True)

print("\n打包完成！")
print("執行檔位於：dist/AG-SR/AG-SR.exe")
