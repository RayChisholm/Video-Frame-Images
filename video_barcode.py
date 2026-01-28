"""
Video Barcode Generator

Create colorful barcode-style images from video files, where each vertical
column represents a frame's calculated color.
"""

import argparse
import os
import sys
from pathlib import Path

from core.video_processor import VideoProcessor
from core.color_calculator import calculate_average_color, calculate_dominant_color
from core.image_builder import BarcodeImageBuilder
from core.border_detector import detect_borders_from_video, get_content_area_percentage


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Video Barcode Generator - Create colorful barcode images from video files.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -i movie.mp4
  %(prog)s -i video.avi -m dominant -w 3 -h 400
  %(prog)s -i long_video.mp4 -s 10 -w 2 -h 300
  %(prog)s -i letterboxed_movie.mp4 --detect-borders
        """
    )

    parser.add_argument(
        '-i', '--input',
        required=True,
        help='Input video file path'
    )

    parser.add_argument(
        '-o', '--output',
        default=None,
        help='Output image path (default: <input>_barcode.png)'
    )

    parser.add_argument(
        '-m', '--method',
        choices=['average', 'dominant'],
        default='average',
        help='Color calculation method (default: average)'
    )

    parser.add_argument(
        '-w', '--width',
        type=int,
        default=1,
        help='Column width per frame in pixels (default: 1)'
    )

    parser.add_argument(
        '-ht', '--height',
        type=int,
        default=200,
        help='Output image height in pixels (default: 200)'
    )

    parser.add_argument(
        '-s', '--skip-frames',
        type=int,
        default=1,
        help='Process every Nth frame (default: 1 = all frames)'
    )

    parser.add_argument(
        '--detect-borders',
        action='store_true',
        help='Automatically detect and crop black borders (letterboxing/pillarboxing)'
    )

    parser.add_argument(
        '--border-threshold',
        type=int,
        default=15,
        help='Threshold for black border detection, 0-255 (default: 15)'
    )

    return parser.parse_args()


def validate_arguments(args):
    """
    Validate command-line arguments.

    Args:
        args: Parsed arguments

    Raises:
        ValueError: If arguments are invalid
    """
    # Check input file exists
    if not os.path.isfile(args.input):
        raise ValueError(f"Input file does not exist: {args.input}")

    # Check dimensions are positive
    if args.width <= 0:
        raise ValueError(f"Column width must be positive, got: {args.width}")

    if args.height <= 0:
        raise ValueError(f"Image height must be positive, got: {args.height}")

    if args.skip_frames <= 0:
        raise ValueError(f"Skip-frames must be positive, got: {args.skip_frames}")


def get_output_path(input_path: str, output_path: str = None) -> str:
    """
    Determine the output path for the barcode image.

    Args:
        input_path: Input video file path
        output_path: User-specified output path (optional)

    Returns:
        Output file path
    """
    if output_path:
        return output_path

    # Generate default output path
    input_file = Path(input_path)
    return str(input_file.parent / f"{input_file.stem}_barcode.png")


def print_progress(current: int, total: int, method: str):
    """
    Print progress information.

    Args:
        current: Current frame number
        total: Total frames to process
        method: Color calculation method
    """
    percentage = (current / total) * 100 if total > 0 else 0
    print(f"\rProcessing frame {current}/{total} ({percentage:.1f}%) - Method: {method}", end='', flush=True)


def main():
    """Main entry point for the video barcode generator."""
    try:
        # Parse and validate arguments
        args = parse_arguments()
        validate_arguments(args)

        # Determine output path
        output_path = get_output_path(args.input, args.output)

        print(f"Video Barcode Generator")
        print(f"=" * 50)
        print(f"Input:           {args.input}")
        print(f"Output:          {output_path}")
        print(f"Method:          {args.method}")
        print(f"Column width:    {args.width}px")
        print(f"Image height:    {args.height}px")
        print(f"Skip frames:     {args.skip_frames}")
        print(f"Detect borders:  {args.detect_borders}")
        print(f"=" * 50)
        print()

        # Select color calculation function
        if args.method == 'average':
            color_func = calculate_average_color
        else:
            color_func = calculate_dominant_color

        # Initialize video processor
        with VideoProcessor(args.input) as processor:
            total_frames = processor.get_total_frames()
            frames_to_process = total_frames // args.skip_frames

            print(f"Video info:")
            print(f"  Total frames: {total_frames}")
            print(f"  FPS: {processor.get_fps():.2f}")
            print(f"  Duration: {processor.get_duration():.2f}s")
            print(f"  Frames to process: {frames_to_process}")

            # Get frame dimensions
            processor.capture.set(0, 0)  # Go to first frame
            ret, sample_frame = processor.capture.read()
            if ret:
                frame_height, frame_width = sample_frame.shape[:2]
                print(f"  Frame size: {frame_width}x{frame_height}px")
            print()

            # Detect borders if requested
            border_info = None
            if args.detect_borders:
                print("Detecting black borders...")
                border_info = detect_borders_from_video(
                    processor,
                    num_samples=10,
                    threshold=args.border_threshold
                )

                if border_info.has_borders():
                    print(f"  Borders detected: {border_info}")
                    content_pct = get_content_area_percentage(border_info, frame_width, frame_height)
                    print(f"  Content area: {content_pct:.1f}% of frame")
                    print(f"  Cropped size: {frame_width - border_info.left - border_info.right}x{frame_height - border_info.top - border_info.bottom}px")
                else:
                    print(f"  No significant borders detected")
                print()

            # Calculate estimated output width
            estimated_width = frames_to_process * args.width
            print(f"Estimated output dimensions: {estimated_width}x{args.height}px")

            # Warn if output will be very large
            if estimated_width > 30000:
                print(f"WARNING: Output image will be very wide ({estimated_width}px)")
                print(f"Consider increasing --skip-frames to reduce width")
                response = input("Continue anyway? (y/n): ")
                if response.lower() != 'y':
                    print("Cancelled.")
                    return

            print()
            print("Processing video...")

            # Initialize image builder
            builder = BarcodeImageBuilder(args.height, args.width)

            # Process frames
            frame_count = 0
            for frame in processor.process_frames(args.skip_frames):
                # Crop frame if borders were detected
                if border_info and border_info.has_borders():
                    frame = border_info.crop_frame(frame)

                # Calculate color for this frame
                color = color_func(frame)

                # Add column to barcode
                builder.add_color_column(color)

                frame_count += 1

                # Update progress every 10 frames
                if frame_count % 10 == 0 or frame_count == frames_to_process:
                    print_progress(frame_count, frames_to_process, args.method)

            print()  # New line after progress
            print()

            # Save the barcode image
            print(f"Saving barcode image to: {output_path}")
            builder.save(output_path)

            print()
            print(f"SUCCESS! Barcode generated:")
            print(f"  Output: {output_path}")
            print(f"  Dimensions: {builder.get_estimated_width()}x{args.height}px")
            print(f"  Columns: {builder.get_column_count()}")

    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
