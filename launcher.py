import os
import sys
import traceback

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=== Antigravity Screen Rec Launcher ===")
try:
    import customtkinter as ctk
    import main
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = main.App()
    app.mainloop()
except Exception as e:
    print("\n[程式崩潰] 抓到錯誤訊息了:\n")
    traceback.print_exc()

input("\n請將上面的紅字/錯誤訊息拍照給我，然後按下 Enter 鍵關閉視窗...")
