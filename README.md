# Video Barcode Generator

Create colorful "barcode" images from videos, where each vertical column represents a frame's calculated color. Perfect for visualizing the color palette and flow of a video at a glance.

## Features

- **Two Color Methods**: Choose between average color or dominant (most frequent) color per frame
- **Customizable Output**: Specify column width and image height
- **Memory Efficient**: Streams video frames without loading entire video into memory
- **Performance Options**: Skip frames for faster processing of long videos
- **Progress Feedback**: Real-time progress tracking during processing
- **Minimal Dependencies**: Only requires OpenCV

## Installation

1. Install the required dependency:

```bash
pip install -r requirements.txt
```

Or install OpenCV directly:

```bash
pip install opencv-python
```

## Usage

### Basic Usage

Process a video with default settings (average color method):

```bash
python video_barcode.py -i movie.mp4
```

This creates `movie_barcode.png` with 1-pixel wide columns and 200-pixel height.

### Command-Line Arguments

```
Required:
  -i, --input PATH              Input video file path

Optional:
  -o, --output PATH             Output image path (default: <input>_barcode.png)
  -m, --method METHOD           Color method: 'average' or 'dominant' (default: average)
  -w, --width PIXELS            Column width per frame (default: 1)
  -ht, --height PIXELS          Output image height (default: 200)
  -s, --skip-frames N           Process every Nth frame (default: 1)
  --detect-borders              Automatically detect and crop black borders
  --border-threshold N          Black detection threshold, 0-255 (default: 15)
```

### Examples

**Dominant color with wider columns:**
```bash
python video_barcode.py -i video.avi -m dominant -w 3 -ht 400
```

**Fast processing of long video (every 10th frame):**
```bash
python video_barcode.py -i long_video.mp4 -s 10
```

**Custom output location:**
```bash
python video_barcode.py -i movie.mp4 -o output/my_barcode.png
```

**High-resolution barcode with wide columns:**
```bash
python video_barcode.py -i movie.mp4 -w 5 -ht 1080
```

**Automatically detect and ignore black borders (letterboxing):**
```bash
python video_barcode.py -i letterboxed_movie.mp4 --detect-borders
```

## Black Border Detection

Many videos have black bars (letterboxing or pillarboxing) that can skew color calculations. The `--detect-borders` flag automatically detects and crops these borders before analyzing each frame.

### How It Works
1. Samples 10 frames evenly distributed throughout the video
2. Detects consistent black areas at the edges (top, bottom, left, right)
3. Uses conservative detection (only crops areas black in ALL sampled frames)
4. Applies cropping to all frames before color calculation

### When to Use
- **Letterboxed videos** (black bars top/bottom) - common in widescreen movies
- **Pillarboxed videos** (black bars left/right) - common in older 4:3 content
- Any video with consistent black borders

### Detection Threshold
The `--border-threshold` parameter controls what is considered "black":
- Default: 15 (detects very dark areas)
- Range: 0-255
- Lower values = stricter detection (only pure black)
- Higher values = looser detection (includes dark grays)

### Example
```bash
# Detect and crop letterboxing in a widescreen movie
python video_barcode.py -i widescreen_movie.mp4 --detect-borders -m dominant

# Use a stricter threshold (only pure black)
python video_barcode.py -i video.mp4 --detect-borders --border-threshold 10
```

The tool will display detected borders:
```
Detecting black borders...
  Borders detected: top=60, bottom=60, left=0, right=0
  Content area: 86.7% of frame
  Cropped size: 1920x960px
```

## Color Methods

### Average Color (Fast)
- Calculates the mean RGB value of all pixels in a frame
- Faster processing (~100-200 frames/second)
- Creates smooth color transitions
- Best for general use and long videos

### Dominant Color (Accurate)
- Finds the most frequently occurring color in a frame
- Slower processing (~50-100 frames/second)
- Shows the dominant color more distinctly
- Uses optimization (downsampling + quantization) for performance
- Best for videos with distinct color palettes

## Performance

### Processing Speed
- **Average method**: ~100-200 frames/second
- **Dominant method**: ~50-100 frames/second
- Speed depends on video resolution and system performance

### Optimization Tips

For long videos, use the `--skip-frames` option:

```bash
# Process every 10th frame (10x faster, 90% fewer columns)
python video_barcode.py -i long_video.mp4 -s 10
```

This dramatically speeds up processing with minimal visual quality loss.

### Output Size Considerations

- **30-minute video** (30fps): 54,000 frames → 54,000px wide (with column_width=1)
- **90-minute movie** (24fps): 129,600 frames → 129,600px wide (with column_width=1)

The tool will warn you if the output image will be very large (>30,000px) and suggest increasing skip-frames.

## Project Structure

```
Video Frame Images/
├── video_barcode.py              # Main CLI entry point
├── core/
│   ├── __init__.py
│   ├── video_processor.py        # Frame extraction
│   ├── color_calculator.py       # Color calculation methods
│   ├── image_builder.py          # Barcode image construction
│   └── border_detector.py        # Black border detection
├── utils/
│   ├── __init__.py
│   └── validators.py             # Input validation
├── requirements.txt              # Dependencies
└── README.md                     # This file
```

## How It Works

1. **Frame Extraction**: The video is processed frame-by-frame using OpenCV
2. **Border Detection** (optional): If `--detect-borders` is enabled, samples frames to detect consistent black borders
3. **Frame Cropping** (optional): Crops detected borders from each frame before analysis
4. **Color Calculation**: Each frame's color is calculated using either:
   - Average: Mean RGB value across all pixels
   - Dominant: Most frequent color (with optimization via downsampling + quantization)
5. **Image Building**: A vertical column is added to the output image for each frame
6. **Output**: The final barcode image is saved as a PNG file

## Supported Formats

**Input Video Formats:**
- MP4 (.mp4)
- AVI (.avi)
- MOV (.mov)
- MKV (.mkv)
- WebM (.webm)
- FLV (.flv)
- WMV (.wmv)

**Output Image Format:**
- PNG (recommended)
- JPEG, BMP, TIFF also supported

## Troubleshooting

### "Could not open video file"
- Verify the file path is correct
- Ensure the video file is not corrupted
- Check that OpenCV supports the video codec

### "Output image will be very wide"
- Use `--skip-frames` to reduce the number of processed frames
- Example: `-s 5` processes every 5th frame, reducing width by 80%

### Slow processing with dominant method
- Switch to average method for faster processing: `-m average`
- Or increase skip-frames: `-s 5` or `-s 10`

### Memory issues with very large videos
- The tool streams frames efficiently, but if you encounter issues:
- Increase `--skip-frames` to process fewer frames
- Reduce `--height` to create a smaller output image

## Technical Details

### Optimization Techniques

**Dominant Color Calculation:**
1. Downsample frame to 100x100 pixels (reduces computation)
2. Quantize colors by dividing by 32 (reduces ~16M colors to ~32K)
3. Use numpy's efficient unique/count functions
4. Result: ~10-20ms per frame instead of 200ms+

**Border Detection:**
1. Samples 10 frames evenly distributed through the video
2. Analyzes edge rows/columns for darkness (mean pixel value < threshold)
3. Uses conservative approach: only crops borders present in ALL samples
4. Minimal overhead: detection completes in <1 second for most videos

**Memory Efficiency:**
- Uses generator pattern to yield frames one at a time
- Never loads entire video into memory
- Incremental image building with numpy array concatenation
- Border detection only loads sample frames temporarily

## Examples of Use Cases

- **Movie Color Analysis**: Visualize the color palette evolution throughout a film
- **Video Thumbnails**: Create unique visual summaries of videos
- **Color Grading Reference**: Compare color treatment across different videos
- **Data Visualization**: Represent temporal video data in a compact format
- **Art Projects**: Use barcode images as design elements

## Contributing

This is a personal fun project, but suggestions and improvements are welcome!

## License

Free to use for personal and educational purposes.

## Requirements

- Python 3.7+
- OpenCV (opencv-python)
- NumPy (included with OpenCV)