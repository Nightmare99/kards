# Kards

A Python CLI tool for processing trading card images and arranging them into print-ready A4 layouts with a 3x3 grid.

## Features

- **Automatic card extraction**: Detects and extracts individual cards from composite images with white backgrounds
- **3x3 grid layout**: Arranges up to 9 cards per A4 page with configurable margins and gaps
- **Print-ready output**: Generates high-quality PNG files at 300 DPI (configurable)
- **Multiple format support**: Accepts JPG, JPEG, PNG, WebP, BMP, and TIFF images
- **Batch processing**: Automatically creates multiple pages when processing many cards
- **Aspect ratio preservation**: Cards are resized to fit while maintaining their original proportions

## Installation

Requires Python 3.10 or higher.

```bash
# Clone the repository
git clone <repository-url>
cd kards

# Install with uv (recommended)
uv sync

# Or install with pip
pip install -e .
```

## Usage

### Basic Usage

Place your card images in the `input/` directory and run:

```bash
kards
```

Output pages will be created in the `output/` directory.

### Command Line Options

```bash
kards [OPTIONS]
```

| Option | Default | Description |
|--------|---------|-------------|
| `-i, --input` | `input` | Input directory containing card images |
| `-o, --output` | `output` | Output directory for generated pages |
| `--dpi` | `300` | Output DPI for print quality |
| `--threshold` | `240` | Background detection threshold (0-255, higher = stricter white detection) |
| `--min-card-size` | `50` | Minimum card dimension in pixels to detect |

### Examples

```bash
# Process cards with custom directories
kards -i ./my_cards -o ./print_ready

# Lower threshold for off-white backgrounds
kards --threshold 220

# Higher DPI for professional printing
kards --dpi 600

# Detect smaller cards
kards --min-card-size 30
```

## How It Works

1. **Image Collection**: Scans the input directory for supported image formats
2. **Card Extraction**: For each image, detects non-white regions using flood-fill algorithm to identify individual cards
3. **Region Merging**: Overlapping or adjacent regions are merged to handle cards that may have been split
4. **Layout Generation**: Cards are arranged in a 3x3 grid on A4-sized pages (210mm x 297mm)
5. **Output**: Each page is saved as a PNG with embedded DPI metadata for accurate printing

## Page Layout Specifications

| Property | Value |
|----------|-------|
| Page size | A4 (210mm x 297mm) |
| Grid | 3 rows x 3 columns |
| Margins | 10mm on all sides |
| Gap between cards | 2mm |
| Cards per page | 9 |

## Project Structure

```
kards/
├── src/kards/
│   ├── __init__.py       # Package initialization
│   ├── main.py           # CLI entry point and main processing logic
│   ├── config.py         # Configuration constants (page size, grid, paths)
│   ├── extractor.py      # Card detection and extraction from images
│   ├── image_utils.py    # Image loading, resizing, and saving utilities
│   └── layout.py         # Grid layout calculation and page generation
├── input/                # Default input directory
├── output/               # Default output directory
├── pyproject.toml        # Project configuration
└── README.md
```

## Dependencies

- [Pillow](https://pillow.readthedocs.io/) (>=10.0.0) - Image processing library

## License

MIT
