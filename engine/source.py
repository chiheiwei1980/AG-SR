import mss
import numpy as np
from typing import Optional

class CaptureProvider:
    """
    Antigravity CaptureProvider (Source).
    Uses mss for highly reliable multi-monitor capture, effortlessly handling mixed GPUs,
    negative coordinates, and complex topological splicing.
    """
    def __init__(self, fps: int = 60):
        self.fps = fps
        self.sct = None
        self.is_running = False
        self.global_mode = True
        self.target_monitor: dict = {}
        
    def setup(self, target_display_id: Optional[int] = None):
        """
        Initializes the target regions.
        target_display_id=None -> Global recording (monitor 0).
        target_display_id=int -> target specific monitor (target_display_id + 1).
        """
        self.global_mode = (target_display_id is None)
        
        # VERY IMPORTANT: mss must be instantiated inside the thread that calls grab()
        # to prevent '_thread._local object has no attribute srcdc' errors!
        if self.sct is None:
            self.sct = mss.mss()
            
        if self.global_mode:
            # monitors[0] represents the bounding box of ALL monitors combined natively
            self.target_monitor = self.sct.monitors[0]
        else:
            # mss monitors are 1-indexed. screeninfo gave 0-indexed idx.
            try:
                self.target_monitor = self.sct.monitors[target_display_id + 1]
            except IndexError:
                # Fallback to primary if index is out of bounds
                self.target_monitor = self.sct.monitors[1]

    def start(self):
        if not self.target_monitor:
            self.setup(None)
        self.is_running = True
            
    def stop(self):
        self.is_running = False
        if self.sct:
            try:
                self.sct.close()
            except Exception:
                pass
            self.sct = None

    def get_latest_frame(self) -> Optional[np.ndarray]:
        if not self.is_running or not self.target_monitor or not self.sct:
            return None
            
        # Fast memory-mapped GDI bitblt capture
        sct_img = self.sct.grab(self.target_monitor)
        
        # Convert BGRA to RGB
        img = np.array(sct_img)
        # BGR (first 3), reversed to RGB
        return img[:, :, [2, 1, 0]]
