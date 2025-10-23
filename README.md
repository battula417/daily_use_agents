# Daily Use AI Agents

A powerful AI-powered web application that helps you perform common tasks with PDFs and HTML files through natural language interaction. Built with **Reflex**, **LangChain**, **LangGraph**, and **OpenAI**.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Reflex](https://img.shields.io/badge/Reflex-Web%20Framework-purple.svg)
![LangChain](https://img.shields.io/badge/LangChain-AI%20Framework-green.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-orange.svg)

## 🎯 Features

### Intelligent AI Agent
- **Natural Language Processing**: Just tell the AI what you want to do
- **Context-Aware**: Understands your files and requests
- **Multi-Tool Orchestration**: Uses the right tool for the job automatically

### Available Tools

1. **HTML to Image Converter**
   - Convert HTML files to high-quality PNG images
   - Dynamic sizing based on content
   - Supports JavaScript-rendered content (charts, animations)

2. **PDF Compressor**
   - Reduce PDF file sizes significantly
   - Multiple quality levels (screen, ebook, printer, prepress)
   - Uses both pypdf and Ghostscript for best results

3. **PDF Splitter**
   - Split PDFs into multiple documents
   - Specify page numbers where to split
   - Automatic naming and organization

4. **PDF Page Extractor**
   - Extract specific pages from PDFs
   - Support for page ranges (e.g., "1-5" or "1,3,5-7")
   - Creates new PDF with selected pages

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))
- **Ghostscript** (for PDF compression)
  ```bash
  # macOS
  brew install ghostscript
  
  # Ubuntu/Debian
  sudo apt-get install ghostscript
  ```

### Installation

1. **Clone the repository**
   ```bash
   cd /Users/sneha/Documents/Projects/daily_use_agents
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```env
   OPENAI_API_KEY=sk-your-api-key-here
   OPENAI_MODEL=gpt-4o-mini
   
   # Optional: Enable LangSmith for monitoring (see LANGSMITH_SETUP.md)
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=your-langsmith-key-here
   LANGCHAIN_PROJECT=daily-use-agents
   ```

5. **Run the application**
   ```bash
   reflex run
   ```

6. **Open your browser**
   - Frontend: http://localhost:3000
   - Backend: http://localhost:8000

## 📊 Monitoring with LangSmith (Optional)

Monitor all chat messages, tool calls, and debug issues. See [LANGSMITH_SETUP.md](LANGSMITH_SETUP.md) for setup.

## � Usage

### Basic Workflow

1. **Upload a File**
   - Click the upload area or drag & drop
   - Supports PDF and HTML files
   - Files are stored in the `uploads/` directory

2. **Chat with the AI**
   - Type what you want to do in natural language
   - Examples:
     - "Compress this PDF"
     - "Convert this HTML to an image"
     - "Split this PDF at pages 5, 10, and 15"
     - "Extract pages 1-10 from this PDF"

3. **Get Results**
   - The AI will process your request
   - Output files are saved in the `outputs/` directory
   - You'll receive a confirmation with the file path

### Example Usage

**Compress PDF:** "Compress this PDF with maximum compression"
**HTML to PNG:** "Convert this HTML to an image"  
**Split PDF:** "Split this PDF at pages 10, 25, and 40"
**Extract Pages:** "Extract pages 1-10 from this PDF"

## 🏗️ Project Structure

```
daily_use_agents/
├── daily_use_agents/
│   ├── __init__.py
│   ├── daily_use_agents.py      # Main Reflex app
│   ├── agent.py                  # LangGraph agent logic
│   └── tools/
│       ├── __init__.py
│       ├── html_to_image.py      # HTML to PNG converter
│       ├── pdf_compressor.py     # PDF compression
│       └── pdf_editor.py         # PDF splitting & extraction
├── uploads/                      # Uploaded files (auto-created)
├── outputs/                      # Generated outputs (auto-created)
│   ├── images/
│   ├── compressed/
│   ├── split/
│   └── extracted/
├── .web/                         # Reflex build files
├── requirements.txt
├── rxconfig.py
├── .env                          # Your API keys (create from .env.example)
├── .env.example
├── .gitignore
├── README.md
└── LANGSMITH_SETUP.md            # LangSmith monitoring setup guide
```

## 🛠️ Technology Stack

### Frontend & Backend
- **Reflex**: Modern Python web framework for building reactive UIs
- **Python**: Core programming language

### AI & Agent Framework
- **OpenAI GPT-4**: Large language model for understanding user requests
- **LangChain**: Framework for building LLM applications
- **LangGraph**: Library for building stateful, multi-agent workflows
- **LangSmith**: Monitoring and debugging platform for LangChain applications

### PDF & Image Processing
- **PyPDF2 & pypdf**: PDF manipulation
- **Ghostscript**: Advanced PDF compression
- **Selenium**: Browser automation for HTML rendering
- **Chrome WebDriver**: Headless browser for screenshots

## 🎨 UI Design

## 🔧 Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `OPENAI_MODEL` | OpenAI model to use | `gpt-4o-mini` |
| `LANGCHAIN_TRACING_V2` | Enable LangSmith | `false` |
| `LANGCHAIN_API_KEY` | LangSmith API key | Optional |

**PDF Compression Levels:** `screen` (max), `ebook` (balanced), `printer` (minimal), `prepress` (quality)

## 🚧 Adding New Tools

1. Create tool in `daily_use_agents/tools/my_tool.py`
2. Register in `agent.py` with `@tool` decorator
3. Add to `self.tools` list

## 🐛 Troubleshooting

**OpenAI API Error**: Verify `OPENAI_API_KEY` in `.env`  
**Ghostscript Not Found**: `brew install ghostscript` (macOS)  
**Chrome Driver Issues**: Install Chrome 115+  
**File Upload Fails**: Check file permissions and size (<100MB)

## 🙏 Credits

Built with inspiration from:
- [html2img](https://github.com/battula417/html2img)
- [Pdf_compressor](https://github.com/battula417/Pdf_compressor)
- [Pdf_editor](https://github.com/battula417/Pdf_editor)

---

**Python 3.10+ • Reflex + LangChain + LangGraph • October 2024**
````

### Ghostscript Not Found
```
Error: Ghostscript not installed.
```
**Solution**: Install Ghostscript:
```bash
# macOS
brew install ghostscript

# Ubuntu/Debian
sudo apt-get install ghostscript
```

### Chrome Driver Issues
```
Error: Chrome driver not found
```
**Solution**: Ensure Chrome browser is installed (version 115+)

### File Upload Fails
- Check file permissions in the workspace
- Ensure `uploads/` directory is writable
- Verify file size (default limit: 100MB)

## 🔒 Security

- **API Keys**: Never commit `.env` file to version control
- **File Uploads**: Files are stored locally and not shared
- **Output Files**: Automatically organized in separate directories

## 🤝 Contributing

This is a personal project, but feel free to:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 📄 License

Free to use and modify for personal or commercial projects.

## 🙏 Credits

Built with inspiration from:
- [html2img](https://github.com/battula417/html2img) - UI design and HTML conversion
- [Pdf_compressor](https://github.com/battula417/Pdf_compressor) - PDF compression logic
- [Pdf_editor](https://github.com/battula417/Pdf_editor) - PDF splitting functionality

## 📧 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the example conversations
3. Ensure all dependencies are installed correctly

---

**Version**: 1.0.0  
**Python Version**: 3.10+  
**Framework**: Reflex + LangChain + LangGraph  
**Created**: October 2024
