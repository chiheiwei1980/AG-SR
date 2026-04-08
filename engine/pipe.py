import numpy as np
from core.clock import HighResClock

class ProcessingChain:
    """
    Antigravity Processing Chain (Pipe).
    Handles format tagging, frame alignment, and metadata binding.
    """
    def __init__(self):
        self.clock = HighResClock()
        self.frame_count = 0
        
    def start(self):
        self.clock.start()
        self.frame_count = 0
        
    def stop(self):
        self.clock.stop()
        
    def process(self, frame: np.ndarray) -> tuple[np.ndarray, float]:
        """
        Process a raw frame and bind its presentation timestamp (PTS).
        Returns the processed frame and its timestamp in seconds.
        """
        pts = self.clock.get_elapsed_s()
        self.frame_count += 1
        
        # For now, color space conversion (RGB->YUV) is deferred to the EncodingAggregator 
        # (FFmpeg Hardware Encoding) for zero-copy efficiency.
        
        return frame, pts
