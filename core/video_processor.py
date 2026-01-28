"""Video processing module for extracting frames from video files."""

import cv2
from typing import Generator
import numpy as np


class VideoProcessor:
    """Handles video file processing and frame extraction."""

    def __init__(self, video_path: str):
        """
        Initialize the VideoProcessor with a video file.

        Args:
            video_path: Path to the video file

        Raises:
            ValueError: If the video file cannot be opened
        """
        self.video_path = video_path
        self.capture = cv2.VideoCapture(video_path)

        if not self.capture.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")

    def get_total_frames(self) -> int:
        """
        Get the total number of frames in the video.

        Returns:
            Total frame count
        """
        return int(self.capture.get(cv2.CAP_PROP_FRAME_COUNT))

    def get_fps(self) -> float:
        """
        Get the frames per second of the video.

        Returns:
            FPS value
        """
        return self.capture.get(cv2.CAP_PROP_FPS)

    def get_duration(self) -> float:
        """
        Get the duration of the video in seconds.

        Returns:
            Duration in seconds
        """
        total_frames = self.get_total_frames()
        fps = self.get_fps()
        return total_frames / fps if fps > 0 else 0

    def process_frames(self, skip_frames: int = 1) -> Generator[np.ndarray, None, None]:
        """
        Process video frames one at a time using a generator pattern.

        This method is memory-efficient as it yields frames individually
        rather than loading the entire video into memory.

        Args:
            skip_frames: Process every Nth frame (default: 1 = all frames)

        Yields:
            numpy.ndarray: Video frame in BGR format
        """
        frame_count = 0

        # Reset to beginning of video
        self.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)

        while True:
            ret, frame = self.capture.read()

            if not ret:
                break

            # Only yield every Nth frame based on skip_frames
            if frame_count % skip_frames == 0:
                yield frame

            frame_count += 1

    def release(self):
        """Release the video capture resources."""
        if self.capture is not None:
            self.capture.release()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures resources are released."""
        self.release()
        return False
