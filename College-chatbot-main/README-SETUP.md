# MITS College Chatbot - Setup Guide

## 📦 Quick Setup (Recommended)

### For Windows:

1. **Extract the ZIP file** to any folder
2. **Open PowerShell** in the extracted folder (Right-click → "Open in Terminal")
3. **Run the setup script:**
   ```powershell
   .\SETUP.ps1
   ```
4. **Add your Gemini API Key** (free):
   - Open `backend\.env` in a text editor
   - Get a free API key from: https://makersuite.google.com/app/apikey
   - Add: `GEMINI_API_KEY=your-key-here`
5. **Start the chatbot:**
   ```powershell
   .\START.ps1
   ```

That's it! The chatbot will open in your browser. 🎉

---

## 🛠️ Manual Setup

If the automated script doesn't work, follow these steps:

### Prerequisites:
- **Python 3.8+** (Download from https://python.org)
- **Windows PowerShell** (built into Windows)

### Step-by-Step:

1. **Install Python** (if not installed)
   - Download from https://python.org
   - During installation, check "Add Python to PATH"

2. **Create Virtual Environment**
   ```powershell
   cd backend
   python -m venv .venv
   ```

3. **Install Dependencies**
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. **Configure API Key**
   - Copy `backend\.env.example` to `backend\.env`
   - Edit `.env` and add your Gemini API key:
     ```
     GEMINI_API_KEY=your-api-key-here
     ```
   - Get free key: https://makersuite.google.com/app/apikey

5. **Start Backend Server**
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
   ```

6. **Open Frontend**
   - Open `frontend\test-chatbot.html` in your web browser

---

## 🔧 Troubleshooting

### "Python not found"
- Install Python from https://python.org
- Make sure to check "Add Python to PATH" during installation
- Restart PowerShell after installation

### "Module not found"
- Make sure you're in the `backend` folder
- Run: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`

### "Port 8001 already in use"
- Another instance is running
- Close it or use a different port: `--port 8002`

### "Server not responding"
- Wait 10-15 seconds for server to initialize
- Check if embeddings are being computed (first run)
- Look at the server window for error messages

### "No API key configured"
- The chatbot will still work but won't generate AI responses
- It will show you the relevant sources instead
- Add Gemini API key to `backend\.env` for full functionality

---

## 📊 What's Included

```
college-chatbot/
├── backend/              # FastAPI server
│   ├── app/             # Main application code
│   ├── .env             # Configuration (add your API key here)
│   ├── requirements.txt # Python dependencies
│   └── .venv/          # Virtual environment (created during setup)
├── data/                # College data
│   └── docs.jsonl      # 57 documents with embeddings
├── frontend/            # Web interface
│   └── test-chatbot.html  # Main chatbot UI
├── SETUP.ps1           # Automated setup script
├── START.ps1           # Quick start script
└── README-SETUP.md     # This file
```

---

## 🌟 Features

- **RAG (Retrieval Augmented Generation)**: Searches through college documents
- **AI-Powered**: Uses Google Gemini for intelligent responses
- **Vector Search**: FAISS index for fast similarity search
- **Source Citations**: Shows where information comes from
- **Free to Use**: No credit card required

---

## 📚 Sample Questions

Try asking the chatbot:
- "What courses are available?"
- "How do I apply for admission?"
- "Where is the exam timetable?"
- "Tell me about the faculty"
- "What are the hostel facilities?"
- "When is the PhD admission?"

---

## 🆘 Need Help?

1. Check the backend server window for error messages
2. Verify your API key is correctly set in `backend\.env`
3. Make sure all files from the ZIP are extracted
4. Try running `.\SETUP.ps1` again

---

## 🔐 API Key (Free)

The chatbot uses Google Gemini AI (free tier):
- **15 requests per minute** (free)
- **1 million tokens per day** (free)
- **No credit card required**

Get your free key: https://makersuite.google.com/app/apikey

---

## 📝 License

This is a college project for MITS Gwalior.
Feel free to modify and use for educational purposes.
