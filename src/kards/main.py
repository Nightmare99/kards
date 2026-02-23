"""Main entry point for card layout processing."""

import argparse
import sys
from pathlib import Path

from PIL import Image

from .config import GRID, PAGE, PATHS
from .extractor import extract_cards
from .image_utils import load_image, save_image
from .layout import GridLayout, batch_cards


def collect_images(input_dir: Path) -> list[Path]:
    """Collect all supported image files from input directory.

    Args:
        input_dir: Directory to scan for images.

    Returns:
        Sorted list of image file paths.
    """
    images = []
    for ext in PATHS.EXTENSIONS:
        images.extend(input_dir.glob(f"*{ext}"))
        images.extend(input_dir.glob(f"*{ext.upper()}"))

    # Sort for consistent ordering
    return sorted(set(images))


def extract_cards_from_image(
    img: Image.Image,
    background_threshold: int = 240,
    min_card_size: int = 50,
) -> list[Image.Image]:
    """Extract individual cards from a composite image.

    Args:
        img: Source image that may contain multiple cards.
        background_threshold: Pixel threshold for background detection.
        min_card_size: Minimum card dimension in pixels.

    Returns:
        List of extracted card images.
    """
    return extract_cards(
        img,
        background_threshold=background_threshold,
        min_card_size=min_card_size,
    )


def process_cards(
    input_dir: Path,
    output_dir: Path,
    dpi: int = PAGE.DPI,
    background_threshold: int = 240,
    min_card_size: int = 50,
) -> int:
    """Process card images and create A4 layout pages.

    Args:
        input_dir: Directory containing input card images.
        output_dir: Directory for output pages.
        dpi: Output DPI (default: 300).
        background_threshold: Pixel threshold for background detection.
        min_card_size: Minimum card dimension in pixels.

    Returns:
        Number of pages created.
    """
    # Collect input images
    image_paths = collect_images(input_dir)

    if not image_paths:
        print(f"No images found in {input_dir}")
        return 0

    print(f"Found {len(image_paths)} source image(s)")

    # Load and extract cards from all images
    all_cards: list[Image.Image] = []

    for path in image_paths:
        try:
            img = load_image(path)
            cards = extract_cards_from_image(
                img,
                background_threshold=background_threshold,
                min_card_size=min_card_size,
            )

            if cards:
                print(f"  {path.name}: extracted {len(cards)} card(s)")
                all_cards.extend(cards)
            else:
                print(f"  {path.name}: no cards detected, using as single card")
                all_cards.append(img)

        except Exception as e:
            print(f"  Error processing {path.name}: {e}")

    if not all_cards:
        print("No cards to process")
        return 0

    print(f"\nTotal cards extracted: {len(all_cards)}")

    # Create layout and generate pages
    layout = GridLayout()
    output_dir.mkdir(parents=True, exist_ok=True)

    page_count = 0
    for page_num, card_batch in enumerate(batch_cards(all_cards, GRID.cards_per_page), start=1):
        page = layout.create_page(card_batch)

        output_path = output_dir / f"page_{page_num:03d}.png"
        save_image(page, output_path, dpi=dpi)

        print(f"Created: {output_path.name} ({len(card_batch)} cards)")
        page_count += 1

    return page_count


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Extract cards from images and arrange them in 3x3 A4 layouts",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=PATHS.INPUT_DIR,
        help="Input directory containing card images",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=PATHS.OUTPUT_DIR,
        help="Output directory for generated pages",
    )

    parser.add_argument(
        "--dpi",
        type=int,
        default=PAGE.DPI,
        help="Output DPI",
    )

    parser.add_argument(
        "--threshold",
        type=int,
        default=240,
        help="Background detection threshold (0-255, higher = stricter white detection)",
    )

    parser.add_argument(
        "--min-card-size",
        type=int,
        default=50,
        help="Minimum card dimension in pixels",
    )

    return parser.parse_args()


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 for success, 1 for failure).
    """
    args = parse_args()

    print(f"Processing cards from: {args.input}")
    print(f"Output directory: {args.output}")
    print(f"Output DPI: {args.dpi}")
    print(f"Background threshold: {args.threshold}")
    print(f"Min card size: {args.min_card_size}px")
    print()

    page_count = process_cards(
        args.input,
        args.output,
        dpi=args.dpi,
        background_threshold=args.threshold,
        min_card_size=args.min_card_size,
    )

    if page_count > 0:
        print(f"\nSuccess! Created {page_count} page(s)")
        return 0
    else:
        print("\nNo pages created")
        return 1


if __name__ == "__main__":
    sys.exit(main())
