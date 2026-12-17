import customtkinter as ctk
import logging
import os
import time
import threading
from core.display import DisplayDiscovery
from engine.core_engine import RecordingEngine


def setup_logging() -> str:
    """設定透明的系統行為日誌，輸出至使用者影片目錄下的 AG-SR 資料夾。"""
    log_dir = os.path.join(os.path.expanduser("~"), "Videos", "AG-SR")
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "ag_sr_app.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.FileHandler(log_path, encoding="utf-8")],
    )
    return log_path


logger = logging.getLogger("AG-SR.App")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Antigravity Screen Rec (AG-SR)")
        self.geometry("600x400")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.engine = RecordingEngine()
        self.setup_ui()
        self.load_displays()
        logger.info("AG-SR 主視窗初始化完成。")
        
    def setup_ui(self):
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        self.lbl_title = ctk.CTkLabel(self.main_frame, text="Antigravity Pipeline", font=("Arial", 24, "bold"))
        self.lbl_title.grid(row=0, column=0, pady=10)
        
        self.display_var = ctk.StringVar(value="Global (All Monitors)")
        self.display_dropdown = ctk.CTkOptionMenu(
            self.main_frame, 
            variable=self.display_var, 
            values=["Global (All Monitors)"]
        )
        self.display_dropdown.grid(row=1, column=0, pady=10)
        
        self.btn_record = ctk.CTkButton(
            self.main_frame, 
            text="Start Recording", 
            fg_color="#CC0000", 
            hover_color="#880000",
            command=self.toggle_record
        )
        self.btn_record.grid(row=2, column=0, pady=30)
        
        self.status_var = ctk.StringVar(value="Ready to record.")
        self.lbl_status = ctk.CTkLabel(self.main_frame, textvariable=self.status_var, font=("Arial", 12), text_color="gray")
        self.lbl_status.grid(row=3, column=0, pady=10)
        
        self.is_recording = False
        
    def load_displays(self):
        displays = DisplayDiscovery.get_all_displays()
        options = ["Global (All Monitors)"]
        for d in displays:
            options.append(f"Monitor {d.id} ({d.width}x{d.height}) - {d.name}")
        
        self.display_dropdown.configure(values=options)
        logger.info("偵測到 %d 個顯示器：%s", len(displays), [f"{d.id}:{d.width}x{d.height}" for d in displays])

    def toggle_record(self):
        if not self.is_recording:
            # Parse Target Monitor Selection
            selection = self.display_var.get()
            target_id = None
            if selection != "Global (All Monitors)":
                try:
                    parts = selection.split(" ")
                    target_id = int(parts[1])
                except:
                    target_id = None
                    
            # Output format
            videos_dir = os.path.join(os.path.expanduser("~"), "Videos", "AG-SR")
            os.makedirs(videos_dir, exist_ok=True)
            output_file = os.path.join(videos_dir, f"Record_{int(time.time())}.mkv")
            
            # Update UI
            self.btn_record.configure(text="Stop Recording", fg_color="gray", hover_color="dark gray")
            self.status_var.set(f"Recording [{selection}]...\nSaving to: {output_file}")
            self.is_recording = True
            
            # Start Engine directly (it manages its own dedicated thread internally)
            logger.info("開始錄影，目標顯示器：%s (ID=%s)，輸出檔案：%s", selection, target_id, output_file)
            self.engine.start_recording(target_id, output_file)
        else:
            # Stop Recording Logic
            self.btn_record.configure(text="Start Recording", fg_color="#CC0000", hover_color="#880000")
            self.status_var.set("Ready to record. Last saved to Videos/AG-SR folder.")
            self.is_recording = False
            
            # Stop Engine (sets flag, internal thread cleanly exits)
            logger.info("使用者請求停止錄影。")
            self.engine.stop_recording()

if __name__ == "__main__":
    log_path = setup_logging()
    logger.info("AG-SR 應用程式啟動，日誌檔案：%s", log_path)
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = App()
    app.mainloop()
    logger.info("AG-SR 應用程式已關閉。")
