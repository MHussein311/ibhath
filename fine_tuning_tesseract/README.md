# Tesseract OCR Fine-Tuning

This directory contains the scripts and data needed to fine-tune the Tesseract OCR model for improved accuracy on specific Arabic fonts.

The process uses the official Tesseract training scripts to perform "fine-tuning" on the existing `ara` (Arabic) language model.

## Prerequisites

Before running the training, you must have the following dependencies in this directory:

1.  **`tesstrain.sh`**: The official training script. Download it from the Tesseract repository:
    ```bash
    curl -L -O https://raw.githubusercontent.com/tesseract-ocr/tesstrain/main/tesstrain.sh
    chmod +x tesstrain.sh
    ```
2.  **`langdata_lstm`**: The language data repository required for training. Clone it from GitHub:
    ```bash
    git clone https://github.com/tesseract-ocr/langdata_lstm.git
    ```

## How to Run Training

1.  **Add Training Data**: Place your training images (`.png`) and corresponding ground truth text files (`.gt.txt`) inside the `sample_data/` directory.
2.  **Execute the Script**: Run the main Python script from within this directory.
    ```bash
    python train.py
    ```
3.  **Get the Output**: The script will run for a while and, upon completion, will create a new model file in the `output/` directory (e.g., `output/naskh_custom.traineddata`).

## Using the New Model

To use your improved model, copy the generated `.traineddata` file to the OCR service's data directory:

```bash
cp ./output/naskh_custom.traineddata ../ocr_processor/tessdata/
```
