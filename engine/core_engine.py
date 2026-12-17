import logging
import os
import threading
from typing import Optional
from engine.source import CaptureProvider
from engine.pipe import ProcessingChain
from engine.sink import EncodingAggregator

logger = logging.getLogger("AG-SR.Engine")

class RecordingEngine:
    def __init__(self):
        self.source = CaptureProvider(fps=60)
        self.pipe = ProcessingChain()
        self.sink: Optional[EncodingAggregator] = None
        self.is_running = False
        self._thread: Optional[threading.Thread] = None
        self.target_display_id: Optional[int] = None
        self.output_path: str = ""

    def start_recording(self, target_display_id: Optional[int], output_path: str):
        if self.is_running:
            return
            
        self.target_display_id = target_display_id
        self.output_path = output_path
        self.is_running = True
        
        self._thread = threading.Thread(target=self._recording_loop, daemon=True)
        self._thread.start()
        
    def _recording_loop(self):
        try:
            self.source.setup(self.target_display_id)
            
            w = self.source.target_monitor["width"]
            h = self.source.target_monitor["height"]
            
            # Crop bounds to strictly even pixels to satisfy FFmpeg codec limitations
            w = w if w % 2 == 0 else w - 1
            h = h if h % 2 == 0 else h - 1
                
            self.sink = EncodingAggregator(
                output_path=self.output_path,
                width=w,
                height=h,
                fps=self.source.fps,
                codec="libx264" 
            )
            # Safe default fallback for broad container compatibility
            self.sink.pix_fmt = 'yuv420p'

            logger.info("錄影引擎啟動：解析度 %dx%d @ %d fps，輸出：%s", w, h, self.source.fps, self.output_path)
            self.source.start()
            self.pipe.start()
            self.sink.start()
            
            while self.is_running:
                frame = self.source.get_latest_frame()
                if frame is not None and len(frame) > 0:
                    # Truncate frame vertically/horizontally to perfectly fit the encoder size 
                    frame = frame[:h, :w]
                    processed_frame, pts = self.pipe.process(frame)
                    self.sink.write_frame(processed_frame)
                
                self.pipe.clock.sync_frame(self.source.fps, self.pipe.frame_count)
                
        except Exception as e:
            import traceback
            logger.exception("錄影引擎發生未預期錯誤：%s", e)
            crash_dir = os.path.join(os.path.expanduser("~"), "Videos", "AG-SR")
            os.makedirs(crash_dir, exist_ok=True)
            crash_path = os.path.join(crash_dir, "AG_SR_Critical_Crash.txt")
            with open(crash_path, "w", encoding="utf-8") as f:
                f.write(traceback.format_exc())
        finally:
            # THIS finally block guarantees the files are saved correctly EVEN IF an error occurs
            self.source.stop()
            self.pipe.stop()
            if hasattr(self, 'sink') and self.sink:
                self.sink.stop()
            logger.info("錄影引擎已停止並完成資源釋放。")
            
    def stop_recording(self):
        # Simply unset the condition; the thread gracefully hits the finally block to save the MKV
        self.is_running = False
