"""Border detection module for identifying and cropping black bars in videos."""

import cv2
import numpy as np
from typing import Tuple, Optional, List


class BorderInfo:
    """Information about detected borders in a video."""

    def __init__(self, top: int = 0, bottom: int = 0, left: int = 0, right: int = 0):
        """
        Initialize border information.

        Args:
            top: Number of rows to crop from top
            bottom: Number of rows to crop from bottom
            left: Number of columns to crop from left
            right: Number of columns to crop from right
        """
        self.top = top
        self.bottom = bottom
        self.left = left
        self.right = right

    def has_borders(self) -> bool:
        """Check if any borders were detected."""
        return self.top > 0 or self.bottom > 0 or self.left > 0 or self.right > 0

    def crop_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Crop a frame using the detected borders.

        Args:
            frame: Input frame

        Returns:
            Cropped frame
        """
        if not self.has_borders():
            return frame

        height, width = frame.shape[:2]

        # Calculate crop coordinates
        y1 = self.top
        y2 = height - self.bottom
        x1 = self.left
        x2 = width - self.right

        # Ensure valid coordinates
        if y2 <= y1 or x2 <= x1:
            return frame

        return frame[y1:y2, x1:x2]

    def __str__(self) -> str:
        """String representation of border info."""
        if not self.has_borders():
            return "No borders detected"
        return f"Borders: top={self.top}, bottom={self.bottom}, left={self.left}, right={self.right}"


def is_row_black(row: np.ndarray, threshold: int = 15) -> bool:
    """
    Check if a row of pixels is black.

    Args:
        row: Row of pixels (shape: width x channels)
        threshold: Maximum value to consider as black (0-255)

    Returns:
        True if row is predominantly black
    """
    # Calculate mean across all pixels in the row
    mean_value = np.mean(row)
    return mean_value < threshold


def is_column_black(column: np.ndarray, threshold: int = 15) -> bool:
    """
    Check if a column of pixels is black.

    Args:
        column: Column of pixels (shape: height x channels)
        threshold: Maximum value to consider as black (0-255)

    Returns:
        True if column is predominantly black
    """
    mean_value = np.mean(column)
    return mean_value < threshold


def detect_horizontal_borders(frame: np.ndarray, threshold: int = 15) -> Tuple[int, int]:
    """
    Detect black bars at top and bottom of frame.

    Args:
        frame: Input frame
        threshold: Maximum value to consider as black

    Returns:
        Tuple of (top_border_rows, bottom_border_rows)
    """
    height = frame.shape[0]
    top = 0
    bottom = 0

    # Detect top border
    for i in range(height // 3):  # Check up to 1/3 of frame
        if is_row_black(frame[i], threshold):
            top = i + 1
        else:
            break

    # Detect bottom border
    for i in range(height - 1, height * 2 // 3, -1):  # Check from bottom up to 1/3
        if is_row_black(frame[i], threshold):
            bottom = height - i
        else:
            break

    return top, bottom


def detect_vertical_borders(frame: np.ndarray, threshold: int = 15) -> Tuple[int, int]:
    """
    Detect black bars at left and right of frame.

    Args:
        frame: Input frame
        threshold: Maximum value to consider as black

    Returns:
        Tuple of (left_border_cols, right_border_cols)
    """
    width = frame.shape[1]
    left = 0
    right = 0

    # Detect left border
    for i in range(width // 3):  # Check up to 1/3 of frame
        if is_column_black(frame[:, i], threshold):
            left = i + 1
        else:
            break

    # Detect right border
    for i in range(width - 1, width * 2 // 3, -1):  # Check from right up to 1/3
        if is_column_black(frame[:, i], threshold):
            right = width - i
        else:
            break

    return left, right


def detect_borders_from_frames(
    frames: List[np.ndarray],
    threshold: int = 15
) -> BorderInfo:
    """
    Detect borders by analyzing multiple frames.

    Args:
        frames: List of frames to analyze
        threshold: Maximum value to consider as black

    Returns:
        BorderInfo object with detected borders
    """
    if not frames:
        return BorderInfo()

    # Detect borders in each frame
    top_borders = []
    bottom_borders = []
    left_borders = []
    right_borders = []

    for frame in frames:
        top, bottom = detect_horizontal_borders(frame, threshold)
        left, right = detect_vertical_borders(frame, threshold)

        top_borders.append(top)
        bottom_borders.append(bottom)
        left_borders.append(left)
        right_borders.append(right)

    # Use minimum values to be conservative (don't crop actual content)
    # We want borders that are consistent across all sampled frames
    final_top = min(top_borders)
    final_bottom = min(bottom_borders)
    final_left = min(left_borders)
    final_right = min(right_borders)

    return BorderInfo(final_top, final_bottom, final_left, final_right)


def detect_borders_from_video(
    video_processor,
    num_samples: int = 10,
    threshold: int = 15
) -> BorderInfo:
    """
    Detect borders by sampling frames from a video.

    Args:
        video_processor: VideoProcessor instance
        num_samples: Number of frames to sample for detection
        threshold: Maximum value to consider as black

    Returns:
        BorderInfo object with detected borders
    """
    total_frames = video_processor.get_total_frames()

    # Calculate frame indices to sample (evenly distributed)
    if total_frames <= num_samples:
        sample_indices = list(range(total_frames))
    else:
        step = total_frames // num_samples
        sample_indices = [i * step for i in range(num_samples)]

    # Sample frames
    sampled_frames = []
    for idx in sample_indices:
        video_processor.capture.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = video_processor.capture.read()
        if ret:
            sampled_frames.append(frame)

    # Reset video to beginning
    video_processor.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)

    # Detect borders
    return detect_borders_from_frames(sampled_frames, threshold)


def get_content_area_percentage(border_info: BorderInfo, frame_width: int, frame_height: int) -> float:
    """
    Calculate what percentage of the frame is actual content (not borders).

    Args:
        border_info: Detected border information
        frame_width: Original frame width
        frame_height: Original frame height

    Returns:
        Percentage of frame that is content (0-100)
    """
    if not border_info.has_borders():
        return 100.0

    content_width = frame_width - border_info.left - border_info.right
    content_height = frame_height - border_info.top - border_info.bottom

    original_area = frame_width * frame_height
    content_area = content_width * content_height

    return (content_area / original_area) * 100 if original_area > 0 else 100.0
