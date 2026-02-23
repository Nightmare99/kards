"""Image processing utilities."""

from pathlib import Path

from PIL import Image, ImageOps

from .config import PAGE


def load_image(path: Path) -> Image.Image:
    """Load an image from path.

    Args:
        path: Path to the image file.

    Returns:
        Loaded PIL Image in RGB mode.
    """
    img = Image.open(path)

    # Convert to RGB if necessary (handles RGBA, palette, etc.)
    if img.mode != "RGB":
        img = img.convert("RGB")

    return img


def get_image_dpi(img: Image.Image) -> tuple[int, int]:
    """Extract DPI from image metadata.

    Args:
        img: PIL Image.

    Returns:
        Tuple of (x_dpi, y_dpi), defaults to PAGE.DPI if not found.
    """
    dpi = img.info.get("dpi")
    if dpi:
        return (int(dpi[0]), int(dpi[1]))
    return (PAGE.DPI, PAGE.DPI)


def resize_to_fit(
    img: Image.Image,
    max_width: int,
    max_height: int,
    resample: int = Image.Resampling.LANCZOS,
) -> Image.Image:
    """Resize image to fit within bounds while preserving aspect ratio.

    Args:
        img: Source image.
        max_width: Maximum width in pixels.
        max_height: Maximum height in pixels.
        resample: Resampling filter to use.

    Returns:
        Resized image that fits within the bounds.
    """
    return ImageOps.contain(img, (max_width, max_height), method=resample)


def create_canvas(
    width: int,
    height: int,
    color: tuple[int, int, int] = (255, 255, 255),
    dpi: int = PAGE.DPI,
) -> Image.Image:
    """Create a blank canvas with specified dimensions and DPI.

    Args:
        width: Canvas width in pixels.
        height: Canvas height in pixels.
        color: Background color as RGB tuple.
        dpi: Output DPI for the canvas.

    Returns:
        New blank image with DPI metadata set.
    """
    canvas = Image.new("RGB", (width, height), color)
    canvas.info["dpi"] = (dpi, dpi)
    return canvas


def save_image(img: Image.Image, path: Path, dpi: int = PAGE.DPI) -> None:
    """Save image as PNG with DPI metadata.

    Args:
        img: Image to save.
        path: Output path.
        dpi: DPI value for the output file.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG", dpi=(dpi, dpi))
