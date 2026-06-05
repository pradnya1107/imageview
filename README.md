# AI Media Suggestions

A full-stack web application that takes an image as input and returns AI-powered, image-specific suggestions for songs, captions, and hashtags.

## Features

- 📷 Image upload with preview
- 🤖 AI-powered image analysis using Groq's Llama 3.2 Vision
- 🎵 Song suggestions
- ✍️ Caption suggestions
- #️⃣ Hashtag suggestions
- 🏗️ Multi-agent architecture
- 📚 RAG (Retrieval-Augmented Generation) system
- 10 MB maximum image size limit

## Tech Stack

### Frontend
- React.js
- Vite
- Axios
- CSS3

### Backend
- FastAPI
- Uvicorn
- Pillow
- Groq SDK
- Python 3.10

## Setup Instructions

### 1. Prerequisites
- Node.js (v18 or later)
- Python (v3.10 or later)
- A Groq API key (get one from [console.groq.com](https://console.groq.com))

### 2. Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the backend directory:
   ```env
   CORS_ORIGINS=http://localhost:5173
   GROQ_API_KEY=your_groq_api_key_here
   ```

5. Start the backend server:
   ```bash
   python main.py
   ```

The backend will run on `http://localhost:8001`

### 3. Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the frontend dev server:
   ```bash
   npm run dev
   ```

The frontend will run on `http://localhost:5173`

## How to Use

1. Open `http://localhost:5173` in your browser
2. Upload an image (maximum size: 10 MB)
3. Click "Get Suggestions"
4. Enjoy your AI-powered media suggestions!

## Project Structure

```
image uploader/
├── backend/
│   ├── main.py               # FastAPI server with multi-agent system
│   ├── requirements.txt      # Python dependencies
│   ├── knowledge_base.json   # RAG knowledge base
│   └── .env                  # Environment variables (not committed to git)
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Main React component
│   │   ├── App.css           # App styles
│   │   └── main.jsx          # React entry point
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore                # Git ignore file
└── README.md                 # This file
```

## License

MIT
