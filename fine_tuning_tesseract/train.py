import os
import subprocess
import logging

# --- Configuration ---
# The base language model to fine-tune.
TESSERACT_LANG_CODE = "ara"
# A descriptive name for your new, custom model.
MODEL_NAME = "naskh_custom"
# The number of training iterations. 400-1000 is a good range for fine-tuning.
MAX_ITERATIONS = 500

# Base model to download for fine-tuning. We use the 'best' models.
BASE_MODEL_URL = f"https://github.com/tesseract-ocr/tessdata_best/raw/main/{TESSERACT_LANG_CODE}.traineddata"

# --- Directory Paths ---
# Directory for the base model downloaded from GitHub.
START_MODEL_DIR = "start_model"
# Directory containing your PNG and .gt.txt files.
TRAINING_DATA_DIR = "sample_data"
# Directory where the final .traineddata model will be saved.
OUTPUT_DIR = "output"
# Directory where tesstrain.sh expects ground truth files to be.
GROUND_TRUTH_DIR = os.path.join(OUTPUT_DIR, "train")

# --- Setup Logging ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(message)s')

def run_command(command):
    """Executes a shell command, logs its output, and raises an error if it fails."""
    logging.info(f"Executing: {' '.join(command)}")
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    logging.info(result.stdout)
    if result.stderr:
        logging.warning(result.stderr)
    return result

def main():
    """Main function to orchestrate the Tesseract fine-tuning process."""
    logging.info("--- Starting Tesseract Fine-Tuning Process ---")

    # --- 1. Verify Prerequisites ---
    if not os.path.exists("./tesstrain.sh") or not os.path.exists("./langdata_lstm"):
        logging.error("Prerequisites not met. Please download tesstrain.sh and clone the langdata_lstm repository.")
        logging.error("See README.md for instructions.")
        return

    # --- 2. Setup Directories ---
    os.makedirs(START_MODEL_DIR, exist_ok=True)
    os.makedirs(GROUND_TRUTH_DIR, exist_ok=True)

    # --- 3. Download the Base Model for Fine-Tuning ---
    base_model_path = os.path.join(START_MODEL_DIR, f"{TESSERACT_LANG_CODE}.traineddata")
    if not os.path.exists(base_model_path):
        logging.info(f"Downloading base model: {TESSERACT_LANG_CODE}.traineddata")
        try:
            run_command(["curl", "-L", "-o", base_model_path, BASE_MODEL_URL])
        except subprocess.CalledProcessError as e:
            logging.error(f"Failed to download base model: {e}")
            return
    else:
        logging.info("Base model already exists.")

    # --- 4. Prepare Ground Truth Files for tesstrain.sh ---
    logging.info("Preparing ground truth files...")
    gt_files = [f for f in os.listdir(TRAINING_DATA_DIR) if f.endswith(".gt.txt")]
    if not gt_files:
        logging.error(f"No ground truth (.gt.txt) files found in '{TRAINING_DATA_DIR}'.")
        return

    for file in gt_files:
        base_name = os.path.splitext(file)[0]
        run_command(["cp", os.path.join(TRAINING_DATA_DIR, file), os.path.join(GROUND_TRUTH_DIR, file)])
        run_command(["cp", os.path.join(TRAINING_DATA_DIR, f"{base_name}.png"), os.path.join(GROUND_TRUTH_DIR, f"{base_name}.png")])
    logging.info(f"Copied {len(gt_files)} ground truth pairs to training directory.")


    # --- 5. Execute the Training Command ---
    # This command instructs tesstrain.sh to use our prepared data to fine-tune the start_model.
    training_command = [
        "./tesstrain.sh",
        "--lang", TESSERACT_LANG_CODE,
        "--linedata_only",
        "--noextract_font_properties",
        "--langdata_dir", "./langdata_lstm",
        "--tessdata_dir", ".", # Parent directory for tessdata
        "--model_name", MODEL_NAME,
        "--start_model", TESSERACT_LANG_CODE,
        "--traineddata", base_model_path,
        f"--max_iterations", str(MAX_ITERATIONS),
        "--output_dir", OUTPUT_DIR,
        "--train_listfile", os.path.join(GROUND_TRUTH_DIR, f"{os.path.splitext(gt_files[0])[0]}.gt.txt") # A quirk requires pointing to a list/gt file
    ]

    try:
        logging.info("Starting the training script. This may take a long time...")
        run_command(training_command)
        final_model_path = os.path.join(OUTPUT_DIR, f"{MODEL_NAME}.traineddata")
        logging.info("✅ --- Training process completed successfully! ---")
        logging.info(f"New model created at: {final_model_path}")
        logging.info(f"To use it, copy it to '../ocr_processor/tessdata/' and update the language flag to '-l {MODEL_NAME}+ara'")
    except subprocess.CalledProcessError:
        logging.error("❌ --- Training process failed. Please review the logs above. ---")
        logging.error("Check that all prerequisites are installed and paths are correct.")


if __name__ == "__main__":
    main()