"""Configuration constants for card layout processing."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PageConfig:
    """A4 page configuration."""

    # A4 dimensions in millimeters
    WIDTH_MM: float = 210.0
    HEIGHT_MM: float = 297.0

    # Default DPI for output
    DPI: int = 300

    # Margins in millimeters
    MARGIN_MM: float = 10.0

    @property
    def width_px(self) -> int:
        """Page width in pixels at configured DPI."""
        return int(self.WIDTH_MM * self.DPI / 25.4)

    @property
    def height_px(self) -> int:
        """Page height in pixels at configured DPI."""
        return int(self.HEIGHT_MM * self.DPI / 25.4)

    @property
    def margin_px(self) -> int:
        """Margin in pixels at configured DPI."""
        return int(self.MARGIN_MM * self.DPI / 25.4)


@dataclass(frozen=True)
class GridConfig:
    """Grid layout configuration."""

    ROWS: int = 3
    COLS: int = 3

    # Gap between cards in millimeters
    GAP_MM: float = 2.0

    @property
    def cards_per_page(self) -> int:
        """Total cards per page."""
        return self.ROWS * self.COLS

    def gap_px(self, dpi: int) -> int:
        """Gap in pixels at given DPI."""
        return int(self.GAP_MM * dpi / 25.4)


@dataclass(frozen=True)
class PathConfig:
    """Path configuration."""

    INPUT_DIR: Path = Path("input")
    OUTPUT_DIR: Path = Path("output")

    # Supported image extensions
    EXTENSIONS: tuple[str, ...] = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff")


# Default configurations
PAGE = PageConfig()
GRID = GridConfig()
PATHS = PathConfig()
