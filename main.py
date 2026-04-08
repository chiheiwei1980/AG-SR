import customtkinter as ctk
import os
import time
import threading
from core.display import DisplayDiscovery
from engine.core_engine import RecordingEngine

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
            self.engine.start_recording(target_id, output_file)
        else:
            # Stop Recording Logic
            self.btn_record.configure(text="Start Recording", fg_color="#CC0000", hover_color="#880000")
            self.status_var.set("Ready to record. Last saved to Videos/AG-SR folder.")
            self.is_recording = False
            
            # Stop Engine (sets flag, internal thread cleanly exits)
            self.engine.stop_recording()

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = App()
    app.mainloop()
