"""Validation utilities for input parameters."""

import os
from typing import Optional


def validate_video_file(file_path: str) -> bool:
    """
    Validate that a video file exists and is accessible.

    Args:
        file_path: Path to the video file

    Returns:
        True if the file is valid

    Raises:
        FileNotFoundError: If the file does not exist
        ValueError: If the path is not a file
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Video file does not exist: {file_path}")

    if not os.path.isfile(file_path):
        raise ValueError(f"Path is not a file: {file_path}")

    # Check if file has a reasonable video extension
    valid_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.m4v', '.webm'}
    _, ext = os.path.splitext(file_path.lower())

    if ext not in valid_extensions:
        print(f"Warning: '{ext}' is not a common video format. Proceeding anyway...")

    return True


def validate_positive_int(value: int, name: str, min_value: int = 1) -> bool:
    """
    Validate that an integer value is positive.

    Args:
        value: The value to validate
        name: Name of the parameter (for error messages)
        min_value: Minimum acceptable value (default: 1)

    Returns:
        True if the value is valid

    Raises:
        ValueError: If the value is not positive
    """
    if not isinstance(value, int):
        raise ValueError(f"{name} must be an integer, got {type(value).__name__}")

    if value < min_value:
        raise ValueError(f"{name} must be at least {min_value}, got {value}")

    return True


def validate_color_method(method: str) -> str:
    """
    Validate and normalize the color calculation method.

    Args:
        method: The color method ('average' or 'dominant')

    Returns:
        Normalized method name (lowercase)

    Raises:
        ValueError: If the method is not supported
    """
    valid_methods = {'average', 'dominant'}
    normalized = method.lower().strip()

    if normalized not in valid_methods:
        raise ValueError(
            f"Invalid color method: '{method}'. "
            f"Must be one of: {', '.join(valid_methods)}"
        )

    return normalized


def validate_output_path(output_path: str, overwrite: bool = False) -> bool:
    """
    Validate the output file path.

    Args:
        output_path: Path where the output image will be saved
        overwrite: Whether to allow overwriting existing files

    Returns:
        True if the path is valid

    Raises:
        ValueError: If the path is invalid
        FileExistsError: If the file exists and overwrite is False
    """
    # Check if parent directory exists (or can be created)
    parent_dir = os.path.dirname(output_path)

    if parent_dir and not os.path.exists(parent_dir):
        # Will be created by image_builder, but verify we can write there
        try:
            os.makedirs(parent_dir, exist_ok=True)
        except OSError as e:
            raise ValueError(f"Cannot create output directory: {e}")

    # Check if file already exists
    if os.path.exists(output_path) and not overwrite:
        raise FileExistsError(
            f"Output file already exists: {output_path}. "
            f"Use --overwrite or choose a different output path."
        )

    # Validate extension
    valid_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff'}
    _, ext = os.path.splitext(output_path.lower())

    if ext not in valid_extensions:
        print(f"Warning: '{ext}' may not be a supported image format. "
              f"Recommended: .png")

    return True


def validate_dimensions(width: int, height: int, max_dimension: int = 50000) -> bool:
    """
    Validate image dimensions are reasonable.

    Args:
        width: Image width in pixels
        height: Image height in pixels
        max_dimension: Maximum allowed dimension (default: 50000)

    Returns:
        True if dimensions are valid

    Raises:
        ValueError: If dimensions are invalid
    """
    validate_positive_int(width, "width")
    validate_positive_int(height, "height")

    if width > max_dimension:
        raise ValueError(f"Width exceeds maximum of {max_dimension}px: {width}")

    if height > max_dimension:
        raise ValueError(f"Height exceeds maximum of {max_dimension}px: {height}")

    # Warn about very large images
    total_pixels = width * height
    if total_pixels > 100_000_000:  # 100 megapixels
        print(f"Warning: Output image will be very large ({width}x{height} = "
              f"{total_pixels:,} pixels)")

    return True


def estimate_processing_time(
    total_frames: int,
    skip_frames: int,
    method: str,
    fps_estimate: Optional[float] = None
) -> str:
    """
    Estimate processing time based on video parameters.

    Args:
        total_frames: Total number of frames in video
        skip_frames: Frame skip interval
        method: Color calculation method
        fps_estimate: Estimated processing speed (frames/second)

    Returns:
        Human-readable time estimate string
    """
    frames_to_process = total_frames // skip_frames

    # Estimate processing speed based on method
    if fps_estimate is None:
        if method == 'average':
            fps_estimate = 150  # frames per second
        else:  # dominant
            fps_estimate = 75

    estimated_seconds = frames_to_process / fps_estimate

    if estimated_seconds < 60:
        return f"~{estimated_seconds:.0f} seconds"
    elif estimated_seconds < 3600:
        minutes = estimated_seconds / 60
        return f"~{minutes:.1f} minutes"
    else:
        hours = estimated_seconds / 3600
        return f"~{hours:.1f} hours"
