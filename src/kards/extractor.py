"""Card extraction from composite images."""

from dataclasses import dataclass

from PIL import Image


@dataclass
class BoundingBox:
    """Bounding box for a detected card."""

    x: int
    y: int
    width: int
    height: int

    @property
    def area(self) -> int:
        return self.width * self.height

    @property
    def right(self) -> int:
        return self.x + self.width

    @property
    def bottom(self) -> int:
        return self.y + self.height


def is_background_pixel(
    pixel: tuple[int, ...],
    threshold: int = 240,
) -> bool:
    """Check if a pixel is close to white (background).

    Args:
        pixel: RGB or RGBA pixel tuple.
        threshold: Minimum value for all channels to be considered white.

    Returns:
        True if pixel is background (near-white).
    """
    # Handle RGB or RGBA
    r, g, b = pixel[:3]
    return r >= threshold and g >= threshold and b >= threshold


def find_card_regions(
    img: Image.Image,
    background_threshold: int = 240,
    min_card_size: int = 50,
) -> list[BoundingBox]:
    """Find card regions in an image by detecting non-white areas.

    Uses a simple scanning approach to find connected non-white regions.

    Args:
        img: Source image containing cards on white background.
        background_threshold: Pixel value threshold for white detection.
        min_card_size: Minimum width/height for a valid card.

    Returns:
        List of bounding boxes for detected cards.
    """
    # Convert to RGB if needed
    if img.mode != "RGB":
        img = img.convert("RGB")

    width, height = img.size
    pixels = img.load()

    # Create a visited mask
    visited = [[False] * width for _ in range(height)]

    # Find all non-white connected regions
    regions: list[BoundingBox] = []

    for start_y in range(height):
        for start_x in range(width):
            if visited[start_y][start_x]:
                continue

            pixel = pixels[start_x, start_y]
            if is_background_pixel(pixel, background_threshold):
                visited[start_y][start_x] = True
                continue

            # Found a non-white pixel, flood fill to find the region
            min_x, max_x = start_x, start_x
            min_y, max_y = start_y, start_y

            stack = [(start_x, start_y)]

            while stack:
                x, y = stack.pop()

                if x < 0 or x >= width or y < 0 or y >= height:
                    continue
                if visited[y][x]:
                    continue

                visited[y][x] = True
                pixel = pixels[x, y]

                if is_background_pixel(pixel, background_threshold):
                    continue

                # Update bounds
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, y)
                max_y = max(max_y, y)

                # Add neighbors (4-connectivity for speed)
                stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])

            # Check if region is large enough to be a card
            box_width = max_x - min_x + 1
            box_height = max_y - min_y + 1

            if box_width >= min_card_size and box_height >= min_card_size:
                regions.append(BoundingBox(min_x, min_y, box_width, box_height))

    return regions


def merge_overlapping_regions(
    regions: list[BoundingBox],
    margin: int = 5,
) -> list[BoundingBox]:
    """Merge regions that overlap or are very close together.

    Args:
        regions: List of bounding boxes.
        margin: Pixels of margin to consider for merging.

    Returns:
        Merged list of bounding boxes.
    """
    if not regions:
        return []

    # Sort by position (top-left)
    regions = sorted(regions, key=lambda r: (r.y, r.x))
    merged: list[BoundingBox] = []

    for region in regions:
        # Check if this region overlaps with any existing merged region
        found_merge = False
        for i, existing in enumerate(merged):
            # Check if regions overlap (with margin)
            if (
                region.x <= existing.right + margin
                and region.right >= existing.x - margin
                and region.y <= existing.bottom + margin
                and region.bottom >= existing.y - margin
            ):
                # Merge the regions
                new_x = min(region.x, existing.x)
                new_y = min(region.y, existing.y)
                new_right = max(region.right, existing.right)
                new_bottom = max(region.bottom, existing.bottom)

                merged[i] = BoundingBox(
                    new_x,
                    new_y,
                    new_right - new_x,
                    new_bottom - new_y,
                )
                found_merge = True
                break

        if not found_merge:
            merged.append(region)

    # Recursively merge until stable
    if len(merged) < len(regions):
        return merge_overlapping_regions(merged, margin)

    return merged


def extract_cards(
    img: Image.Image,
    background_threshold: int = 240,
    min_card_size: int = 50,
    padding: int = 0,
) -> list[Image.Image]:
    """Extract individual cards from a composite image.

    Args:
        img: Source image containing cards on white background.
        background_threshold: Pixel value threshold for white detection.
        min_card_size: Minimum width/height for a valid card.
        padding: Extra padding around each extracted card.

    Returns:
        List of cropped card images, sorted by position (top-to-bottom, left-to-right).
    """
    # Find card regions
    regions = find_card_regions(img, background_threshold, min_card_size)

    # Merge overlapping regions
    regions = merge_overlapping_regions(regions)

    # Sort by position: top-to-bottom, then left-to-right
    # Group by rows first (cards within similar Y are in same row)
    if regions:
        avg_height = sum(r.height for r in regions) / len(regions)
        row_threshold = avg_height * 0.5

        # Sort into rows
        regions = sorted(regions, key=lambda r: (r.y // int(row_threshold), r.x))

    # Extract cards
    cards: list[Image.Image] = []
    for region in regions:
        # Apply padding
        x1 = max(0, region.x - padding)
        y1 = max(0, region.y - padding)
        x2 = min(img.width, region.right + padding)
        y2 = min(img.height, region.bottom + padding)

        card = img.crop((x1, y1, x2, y2))
        cards.append(card)

    return cards
