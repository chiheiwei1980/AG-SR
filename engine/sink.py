import logging
import subprocess
from typing import Optional
import numpy as np

logger = logging.getLogger("AG-SR.Sink")

class EncodingAggregator:
    def __init__(self, output_path: str, width: int, height: int, fps: int = 60, codec: str = "hevc_nvenc"):
        self.output_path = output_path
        self.width = width
        self.height = height
        self.fps = fps
        self.codec = codec 
        self.pix_fmt = 'yuv420p' 
        self.process: Optional[subprocess.Popen] = None
        self.is_recording = False
        self.log_file = None
        
    def start(self):
        import imageio_ffmpeg
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        logger.info("使用 FFmpeg 執行檔：%s", ffmpeg_exe)
        
        command = [
            ffmpeg_exe,
            '-y', # Overwrite exactly
            '-f', 'rawvideo',
            '-vcodec', 'rawvideo',
            '-s', f'{self.width}x{self.height}',
            '-pix_fmt', 'rgb24',
            '-r', str(self.fps),
            '-i', '-', # read from stdin pipe
            '-c:v', self.codec,
            '-pix_fmt', self.pix_fmt,
            '-preset', 'fast',
            '-f', 'matroska',
            self.output_path
        ]
        
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
        try:
            self.log_file = open(self.output_path + ".log", "w", encoding="utf-8")
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=self.log_file,
                stderr=subprocess.STDOUT,
                startupinfo=startupinfo
            )
            self.is_recording = True
            logger.info("FFmpeg 子程序已啟動 (PID=%s)，日誌：%s.log", self.process.pid, self.output_path)
        except Exception as e:
            logger.exception("啟動 FFmpeg 失敗：%s", e)
            print("ERROR launching FFmpeg:", e)
            self.is_recording = False
        
    def write_frame(self, frame: np.ndarray):
        if self.is_recording and self.process and self.process.stdin:
            try:
                # Force contiguous memory buffer and write immediately to unblock pipe
                # This guarantees FFmpeg doesn't choke on misaligned memory addresses
                buf = np.ascontiguousarray(frame).tobytes()
                self.process.stdin.write(buf)
                self.process.stdin.flush()
            except Exception as e:
                pass
                
    def stop(self):
        self.is_recording = False
        if self.process:
            if self.process.stdin:
                try:
                    self.process.stdin.close()
                except Exception:
                    pass
            # Guarantee graceful shutdown and file container closing
            try:
                returncode = self.process.wait(timeout=5)
                logger.info("FFmpeg 子程序正常結束，回傳碼：%s", returncode)
            except subprocess.TimeoutExpired:
                logger.warning("FFmpeg 子程序逾時未結束，強制終止。")
                self.process.kill()
            self.process = None
            if self.log_file:
                self.log_file.close()
