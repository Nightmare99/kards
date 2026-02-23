"""Card layout and grid positioning logic."""

from dataclasses import dataclass
from typing import Iterator

from PIL import Image

from .config import GRID, PAGE, GridConfig, PageConfig
from .image_utils import create_canvas, resize_to_fit


@dataclass
class CardSlot:
    """A slot position in the grid for placing a card."""

    row: int
    col: int
    x: int
    y: int
    width: int
    height: int


class GridLayout:
    """Manages card placement in a grid layout on an A4 page."""

    def __init__(
        self,
        page_config: PageConfig = PAGE,
        grid_config: GridConfig = GRID,
    ) -> None:
        """Initialize grid layout calculator.

        Args:
            page_config: Page dimension configuration.
            grid_config: Grid layout configuration.
        """
        self.page = page_config
        self.grid = grid_config
        self._calculate_dimensions()

    def _calculate_dimensions(self) -> None:
        """Calculate card dimensions and positions based on page size."""
        # Available space after margins
        available_width = self.page.width_px - (2 * self.page.margin_px)
        available_height = self.page.height_px - (2 * self.page.margin_px)

        # Account for gaps between cards
        gap = self.grid.gap_px(self.page.DPI)
        total_gap_width = gap * (self.grid.COLS - 1)
        total_gap_height = gap * (self.grid.ROWS - 1)

        # Calculate card dimensions
        self.card_width = (available_width - total_gap_width) // self.grid.COLS
        self.card_height = (available_height - total_gap_height) // self.grid.ROWS
        self.gap = gap

    def get_slots(self) -> Iterator[CardSlot]:
        """Generate all card slots in the grid.

        Yields:
            CardSlot for each position in row-major order.
        """
        for row in range(self.grid.ROWS):
            for col in range(self.grid.COLS):
                x = self.page.margin_px + col * (self.card_width + self.gap)
                y = self.page.margin_px + row * (self.card_height + self.gap)

                yield CardSlot(
                    row=row,
                    col=col,
                    x=x,
                    y=y,
                    width=self.card_width,
                    height=self.card_height,
                )

    def create_page(self, cards: list[Image.Image]) -> Image.Image:
        """Create a page with cards arranged in the grid.

        Args:
            cards: List of card images to place (up to 9 for 3x3).

        Returns:
            A4-sized image with cards arranged in grid.
        """
        canvas = create_canvas(
            self.page.width_px,
            self.page.height_px,
            dpi=self.page.DPI,
        )

        for card, slot in zip(cards, self.get_slots()):
            # Resize card to fit slot while preserving aspect ratio
            resized = resize_to_fit(card, slot.width, slot.height)

            # Center the card within the slot
            offset_x = slot.x + (slot.width - resized.width) // 2
            offset_y = slot.y + (slot.height - resized.height) // 2

            canvas.paste(resized, (offset_x, offset_y))

        return canvas


def batch_cards(cards: list[Image.Image], batch_size: int) -> Iterator[list[Image.Image]]:
    """Split cards into batches for multi-page output.

    Args:
        cards: List of all card images.
        batch_size: Number of cards per page.

    Yields:
        Lists of cards, each containing up to batch_size cards.
    """
    for i in range(0, len(cards), batch_size):
        yield cards[i : i + batch_size]
