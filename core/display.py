from screeninfo import get_monitors
from dataclasses import dataclass
from typing import List

@dataclass
class DisplayInfo:
    id: int
    name: str
    is_primary: bool
    x: int
    y: int
    width: int
    height: int
    refresh_rate: float = 60.0  # Default to 60 as screeninfo fallback
    
    @property
    def resolution(self):
        return (self.width, self.height)

class DisplayDiscovery:
    @staticmethod
    def get_all_displays() -> List[DisplayInfo]:
        displays = []
        try:
            monitors = get_monitors()
            for idx, m in enumerate(monitors):
                displays.append(DisplayInfo(
                    id=idx,
                    name=m.name if m.name else f"Monitor_{idx}",
                    is_primary=m.is_primary,
                    x=m.x,
                    y=m.y,
                    width=m.width,
                    height=m.height
                ))
        except Exception as e:
            print(f"Error enumerating monitors: {e}")
        return displays
    
    @staticmethod
    def get_global_workspace() -> tuple[int, int, int, int]:
        """Returns the bounding box (left, top, right, bottom) of all monitors"""
        displays = DisplayDiscovery.get_all_displays()
        if not displays:
            return (0, 0, 1920, 1080)
        
        left = min(d.x for d in displays)
        top = min(d.y for d in displays)
        right = max(d.x + d.width for d in displays)
        bottom = max(d.y + d.height for d in displays)
        return (left, top, right, bottom)
