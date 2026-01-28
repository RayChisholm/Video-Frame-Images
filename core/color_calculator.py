"""Color calculation functions for frame analysis."""

import cv2
import numpy as np
from typing import Tuple


def calculate_average_color(frame: np.ndarray) -> Tuple[int, int, int]:
    """
    Calculate the average color of a frame.

    This is the fastest method, computing the mean RGB value across all pixels.

    Args:
        frame: Video frame in BGR format (OpenCV default)

    Returns:
        Tuple of (R, G, B) values as integers (0-255)
    """
    # Convert from BGR (OpenCV default) to RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Calculate mean across spatial dimensions (height and width)
    avg_color = np.mean(rgb_frame, axis=(0, 1))

    # Convert to integers
    return (int(avg_color[0]), int(avg_color[1]), int(avg_color[2]))


def calculate_dominant_color(frame: np.ndarray) -> Tuple[int, int, int]:
    """
    Calculate the most frequent (dominant) color in a frame.

    This method uses optimization techniques for performance:
    1. Downsamples the frame to 100x100 pixels
    2. Quantizes colors to reduce the color space
    3. Finds the most common color using numpy

    Args:
        frame: Video frame in BGR format (OpenCV default)

    Returns:
        Tuple of (R, G, B) values as integers (0-255)
    """
    # Convert from BGR to RGB first
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Step 1: Downsample to 100x100 for performance
    # This reduces computation from potentially millions of pixels to 10,000
    small_frame = cv2.resize(rgb_frame, (100, 100), interpolation=cv2.INTER_AREA)

    # Step 2: Quantize colors to reduce color space
    # Dividing by 32 and multiplying back gives us ~32k possible colors
    # instead of 16.7 million, making frequency counting much faster
    quantized = (small_frame // 32) * 32

    # Step 3: Reshape to 2D array where each row is a pixel's RGB values
    pixels = quantized.reshape(-1, 3)

    # Step 4: Find unique colors and their counts
    unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)

    # Step 5: Get the color with the highest count
    dominant_idx = np.argmax(counts)
    dominant_color = unique_colors[dominant_idx]

    return tuple(map(int, dominant_color))
