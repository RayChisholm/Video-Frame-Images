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
  -i, --input PATH           Input video file path

Optional:
  -o, --output PATH          Output image path (default: <input>_barcode.png)
  -m, --method METHOD        Color method: 'average' or 'dominant' (default: average)
  -w, --width PIXELS         Column width per frame (default: 1)
  -ht, --height PIXELS       Output image height (default: 200)
  -s, --skip-frames N        Process every Nth frame (default: 1)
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
│   └── image_builder.py          # Barcode image construction
├── utils/
│   ├── __init__.py
│   └── validators.py             # Input validation
├── requirements.txt              # Dependencies
└── README.md                     # This file
```

## How It Works

1. **Frame Extraction**: The video is processed frame-by-frame using OpenCV
2. **Color Calculation**: Each frame's color is calculated using either:
   - Average: Mean RGB value across all pixels
   - Dominant: Most frequent color (with optimization via downsampling + quantization)
3. **Image Building**: A vertical column is added to the output image for each frame
4. **Output**: The final barcode image is saved as a PNG file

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

**Memory Efficiency:**
- Uses generator pattern to yield frames one at a time
- Never loads entire video into memory
- Incremental image building with numpy array concatenation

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