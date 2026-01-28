"""Image builder for creating barcode-style visualizations."""

import cv2
import numpy as np
from typing import Tuple, List
import os


class BarcodeImageBuilder:
    """Builds a barcode-style image from color columns."""

    def __init__(self, height: int, column_width: int):
        """
        Initialize the barcode image builder.

        Args:
            height: Height of the output image in pixels
            column_width: Width of each color column in pixels
        """
        self.height = height
        self.column_width = column_width
        self.columns: List[np.ndarray] = []

    def add_color_column(self, color: Tuple[int, int, int]) -> None:
        """
        Add a color column to the barcode image.

        Args:
            color: RGB color tuple (R, G, B) with values 0-255
        """
        # Create a column with the specified color
        # Shape: (height, column_width, 3) for RGB
        column = np.zeros((self.height, self.column_width, 3), dtype=np.uint8)
        column[:, :] = color  # Fill entire column with the color

        self.columns.append(column)

    def get_image(self) -> np.ndarray:
        """
        Get the final barcode image as a numpy array.

        Returns:
            numpy.ndarray: The complete barcode image in RGB format

        Raises:
            ValueError: If no columns have been added
        """
        if not self.columns:
            raise ValueError("No columns have been added to the image")

        # Concatenate all columns horizontally
        barcode_image = np.concatenate(self.columns, axis=1)
        return barcode_image

    def save(self, output_path: str) -> None:
        """
        Save the barcode image to a file.

        Args:
            output_path: Path where the image should be saved

        Raises:
            ValueError: If no columns have been added
            IOError: If the image cannot be saved
        """
        # Get the final image
        image = self.get_image()

        # Create output directory if it doesn't exist
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # Convert RGB to BGR for OpenCV
        bgr_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        # Save the image
        success = cv2.imwrite(output_path, bgr_image)

        if not success:
            raise IOError(f"Failed to save image to: {output_path}")

    def get_estimated_width(self) -> int:
        """
        Get the estimated width of the final image.

        Returns:
            Estimated width in pixels
        """
        return len(self.columns) * self.column_width

    def get_column_count(self) -> int:
        """
        Get the number of columns added so far.

        Returns:
            Number of columns
        """
        return len(self.columns)
