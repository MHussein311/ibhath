# Sample Training Data

This directory should contain the images and ground truth text for training.

## Required Files

For each training sample, you need two files:

1.  A PNG image file (e.g., `naskh_font.png`).
2.  A ground truth text file with the **exact same name** plus `.gt.txt` (e.g., `naskh_font.gt.txt`).

### Image Guidelines

-   The image should be high resolution (300 DPI is recommended).
-   It should have a clean, white background.
-   The text in the image file **must exactly match** the text in the `.gt.txt` file, line for line.