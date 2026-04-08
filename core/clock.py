import time

class HighResClock:
    """
    Antigravity.Core High Resolution Clock
    Provides synchronized timing using time.perf_counter_ns() for sub-millisecond precision.
    """
    def __init__(self):
        self._start_time = 0
        self._is_running = False

    def start(self):
        self._start_time = time.perf_counter_ns()
        self._is_running = True

    def stop(self):
        self._is_running = False

    def get_elapsed_ns(self) -> int:
        if not self._is_running:
            return 0
        return time.perf_counter_ns() - self._start_time
        
    def get_elapsed_ms(self) -> float:
        return self.get_elapsed_ns() / 1_000_000.0

    def get_elapsed_s(self) -> float:
        return self.get_elapsed_ns() / 1_000_000_000.0

    def sync_frame(self, target_fps: int, frame_index: int):
        """
        Sleeps/spins until it is time for the specific frame.
        Useful for syncing a specific frame rate to avoid overworking the CPU.
        """
        if target_fps <= 0:
            return
            
        target_time_s = frame_index / target_fps
        while self.get_elapsed_s() < target_time_s:
            # Yield remaining time
            remaining = target_time_s - self.get_elapsed_s()
            if remaining > 0.002: # 2ms threshold
                time.sleep(0.001)
            else:
                pass # Spin lock for the last fraction of a millisecond for high precision
