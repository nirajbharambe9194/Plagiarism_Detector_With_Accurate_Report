# AI Text & Plagiarism Detector

A Streamlit-based research/educational application for:

- AI-like linguistic analysis
- Text similarity detection
- Reference-document comparison
- Potential matching passage detection
- Natural writing improvement
- Word document generation
- PDF report generation
- TXT report generation

## Features

### AI Analysis

The application calculates:

- Word count
- Sentence count
- Average sentence length
- Sentence-length variation
- Lexical diversity
- Repetition rate
- Average word length
- Punctuation density

These features are combined into an experimental AI-like indicator.

The result is NOT proof of AI authorship.

### Similarity Detection

Reference documents can be uploaded in:

- TXT
- PDF
- DOCX

The application uses:

- TF-IDF
- 1–3 word n-grams
- Cosine similarity

Potential matching passages are displayed.

### Writing Assistant

The optional rewriting component uses a locally running Ollama model.

Supported styles:

- Natural academic
- Professional
- Clear and concise
- Conversational
- Simple English

### Reports

Reports can be downloaded as:

- PDF
- TXT

Rewritten documents can be downloaded as:

- DOCX

## Installation

Create a virtual environment.

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
streamlit run app.py

1. Install Ollama
Go to the official Ollama website:

Ollama

Choose your operating system:

Windows → Download the Windows installer
macOS → Download the macOS version
Linux → Use the Linux installation command
Windows
Open the Ollama website.
Click Download.
Download the Windows installer.
Run the installer.
Follow the installation steps.
After installation, open PowerShell or Command Prompt.
macOS
Download Ollama for macOS.
Open the downloaded file.
Drag/install Ollama as instructed.
Launch Ollama.
Open Terminal.
Linux
Open Terminal and run the official installation command shown on Ollama's Linux download page.

2. Check that Ollama is installed
Open Terminal / PowerShell / Command Prompt and run:

ollama --version

You should see an Ollama version number.

If you get something like:

ollama version ...

Ollama is installed successfully.

3. Download Llama 3.1
Now run:

ollama pull llama3.1

Ollama will download the model. This can take a while because the model is several GB.

Wait until the download finishes.

4. Run Llama 3.1
Once the download is complete:

ollama run llama3.1

You should get an interactive prompt.

For example:

>>> Hello! Explain what Ollama is.

Press Enter, and Llama will respond.

5. Exit the model
When you're finished, you can press:

Ctrl + D

or type:

/bye

6. Check which models you have
Run:

ollama list

You should see something similar to:

NAME            ID              SIZE
llama3.1:latest ...             ...

The basic commands you'll need
# Check installation
ollama --version

# Download Llama 3.1
ollama pull llama3.1

# Run Llama 3.1
ollama run llama3.1

# See downloaded models
ollama list
