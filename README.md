# Submittal Extractor

AI-powered extraction of product variants from construction submittal PDFs using a two-stage LLM+Vision pipeline.

## For Non-Technical Audiences

This project is a smart tool that reads construction documents (specifically, "submittals") and automatically figures out which products have been chosen for a project. For example, if a document lists ten types of wall insulation, this tool can see which one was highlighted or checked off and tell you, "They selected the R-19 fiberglass insulation."

This saves a lot of time and reduces errors for project managers and estimators who would otherwise have to manually read through hundreds of pages to find this information.

## How it Works

The project uses a two-stage AI pipeline to accurately extract selected products:

1.  **Stage 1: Candidate Extraction (High Recall)**
    *   The system first reads all the text from the PDF.
    *   It uses a Large Language Model (LLM) to identify and list *every* product variant mentioned in the document. This is like casting a wide net to make sure we don't miss anything.

2.  **Stage 2: Visual Selection Judgment (High Precision)**
    *   The system converts the PDF pages into images.
    *   It then shows these images and the list of candidate products to a multimodal (text and vision) LLM.
    *   This model looks for visual cues like highlights, checkmarks, or boxes to determine which of the candidates from Stage 1 were actually selected.

This two-stage approach combines the broad text-based search of Stage 1 with the focused visual analysis of Stage 2, leading to highly accurate results.

See `ARCHITECTURE.md` for detailed system design and Mermaid diagrams.

## Output

The final output is a JSON object containing a list of the selected products. Each product is a dictionary with the following fields:

*   `product_name`: The common, human-readable name of the product.
*   `variant_identifier`: The specific model number, type, or other key feature that distinguishes this variant.
*   `product_family`: The broader family or category the product belongs to.
*   `manufacturer`: The name of the company that manufactures the product.

### Example Output

```json
[
  {
    "product_name": "Gold Bond 1/2\" XP Gypsum Board",
    "variant_identifier": "1/2\" XP",
    "product_family": "Gold Bond XP Gypsum Board",
    "manufacturer": "National Gypsum"
  }
]
```

## Features

-   **Two-Stage Pipeline**: Combines text-based extraction with visual analysis for high accuracy.
-   **Visual Annotation Support**: Recognizes highlights, boxes, circles, and other visual cues.
-   **Web Dashboard**: An easy-to-use interface for uploading documents and viewing results.
-   **Command-Line Interface**: For programmatic access and integration into other workflows.
-   **Caching**: Speeds up processing by caching intermediate results.
-   **Observability**: Integrates with Logfire for monitoring and debugging.

## Setup

### Prerequisites

-   Python 3.9+
-   Poppler (a PDF rendering library)

### 1. Install System Dependencies

#### macOS
```bash
brew install poppler
```

#### Ubuntu/Debian
```bash
sudo apt-get install poppler-utils
```

#### CentOS/RHEL
```bash
sudo yum install poppler-utils
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the example environment file:
```bash
cp .env.example .env
```

Then, edit the `.env` file and add your API keys:
```
ANTHROPIC_API_KEY="your_anthropic_api_key_here"
DATALAB_API_KEY="your_datalab_api_key_here"
ANTHROPIC_MODEL="claude-sonnet-4-20250514"
LOGFIRE_TOKEN="your_logfire_token_here" # Optional
```

## Usage

### Web Dashboard (Recommended)

To launch the web interface, run:
```bash
python gradio_app.py
```
Then, open `http://localhost:7860` in your browser. The dashboard allows you to upload any PDF, view its pages, and see the detailed outputs of each pipeline stage.

### Command-Line Interface

For quick tests or scripting, you can use the CLI:
```bash
python cli.py path/to/your/document.pdf
```
This will print the final JSON output to the console.

### Python API

You can also integrate the extractor directly into your Python code:
```python
from src.pipeline import SubmittalExtractor

extractor = SubmittalExtractor()
products = extractor.extract_products("document.pdf")
print(products)
```

## Troubleshooting

-   **Poppler / pdf2image Errors**:
    -   Make sure Poppler is installed and in your system's PATH. You can check by running `which pdftoppm`.
    -   If it's missing, follow the installation instructions in the "Setup" section.
-   **Environment Variable Errors**:
    -   Ensure you have a `.env` file in the root of the project with the correct API keys.
    -   You can quickly check if the variables are loaded with this command:
        ```bash
        python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(f'Anthropic Key Loaded: {bool(os.getenv(\'ANTHROPIC_API_KEY\'))}, Datalab Key Loaded: {bool(os.getenv(\'DATALAB_API_KEY\'))}')"
        ```
