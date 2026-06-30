# Semantic Entropy File System (SEFS)

A self-organizing semantic file manager with real-time graph visualization.The Semantic Entropy File System (SEFS) is an AI-powered self-organising file management system that automatically structures documents based on their semantic meaning. Instead of relying on rigid, manually maintained folders, SEFS continuously builds and updates a dynamic content-driven directory layout directly at the OS level.
The system monitors a single root folder and ensures that files are always placed into the most conceptually appropriate semantic cluster. As new files are introduced or existing documents evolve, SEFS recalculates relationships in real time, maintaining a “living” filesystem that stays organised without user effort.

## 🚀 Quick Start

### Backend Setup

```bash
# Install dependencies
python -m pip install -r requirements.txt

# Run backend server
cd backend
python main.py
```

Backend runs at `http://localhost:8000`

### Frontend Setup

```bash
# Install dependencies
cd frontend
npm install

# Run development server
npm run dev
```

Frontend runs at `http://localhost:5173`

## 📁 Add Files

Place PDF or TXT files in:
```
root/original_files/
```

Files are automatically:
- Processed and embedded
- Clustered by semantic similarity
- Organized in `root/semantic_view/`
- Visualized in the graph UI

## ✨ Features

### Backend
- 🔍 **File Monitoring** - Watchdog-based real-time detection
- 📄 **Content Extraction** - PDF/TXT text processing
- 🧠 **Embeddings** - SentenceTransformers semantic vectors
- 📊 **Graph Clustering** - Louvain + HDBSCAN algorithms
- 🏷️ **Smart Naming** - TF-IDF cluster name generation
- 🌉 **Bridge Detection** - Shannon entropy analysis
- 📈 **Drift Tracking** - Temporal change monitoring
- 🔗 **OS Symlinks** - Dynamic folder organization
- 🌐 **REST API** - Complete FastAPI endpoints
- ⚡ **WebSocket** - Real-time updates

### Frontend
- 🎨 **D3.js Graph** - Force-directed visualization
- 🌈 **Cluster Colors** - Distinct visual grouping
- ⭐ **Node Sizing** - Centrality-based scaling
- 🔴 **Bridge Highlighting** - High-entropy nodes glow
- 🖱️ **Interactive** - Click, drag, zoom, pan
- 📱 **Sidebar** - Detailed file metadata
- 🎭 **Animations** - Framer Motion smoothness
- 🌑 **Dark Theme** - Premium aesthetic
- ⚠️ **Error Handling** - Graceful fallbacks

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Server status & stats |
| `/files` | GET | All files with metadata |
| `/files/{id}` | GET | Specific file details |
| `/clusters` | GET | All clusters with names |
| `/graph` | GET | Graph data for visualization |
| `/entropy` | GET | Entropy scores & bridge files |
| `/drift` | GET | Recent drift records |
| `/drift/{id}` | GET | File drift history |
| `/recompute` | POST | Trigger reclustering |
| `/ws` | WS | Real-time updates |

## 🏗️ Architecture

```
krithomedh_hackathon/
├── backend/                    # Python FastAPI backend
│   ├── main.py                # API server
│   ├── config.py              # Settings
│   ├── models.py              # Data models
│   ├── file_monitor.py        # Watchdog monitoring
│   ├── content_processor.py   # PDF/TXT extraction
│   ├── embedding_engine.py    # Embeddings
│   ├── graph_builder.py       # NetworkX graph
│   ├── clustering_engine.py   # HDBSCAN/Louvain
│   ├── cluster_naming.py      # TF-IDF naming
│   ├── entropy_calculator.py  # Shannon entropy
│   ├── drift_tracker.py       # Change tracking
│   ├── symlink_manager.py     # OS sync
│   └── storage.py             # In-memory DB
├── frontend/                   # React + Vite frontend
│   ├── src/
│   │   ├── App.jsx            # Main component
│   │   ├── components/
│   │   │   ├── Graph.jsx      # D3.js visualization
│   │   │   ├── Sidebar.jsx    # File details panel
│   │   │   ├── Header.jsx     # Stats header
│   │   │   ├── LoadingSpinner.jsx
│   │   │   └── ErrorMessage.jsx
│   │   └── index.css          # Global styles
│   ├── package.json
│   └── vite.config.js
├── root/
│   ├── original_files/        # Add files here
│   └── semantic_view/         # Auto-generated clusters
└── requirements.txt

**Total:** 14 backend modules + 18 frontend files
```

## 🎯 Tech Stack

**Backend:**
- FastAPI
- SentenceTransformers (all-MiniLM-L6-v2)
- NetworkX
- HDBSCAN
- python-louvain
- PyPDF2
- Watchdog

**Frontend:**
- React 18
- Vite
- D3.js v7
- Framer Motion

## 🔧 Configuration

Edit `backend/config.py`:

```python
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
SIMILARITY_THRESHOLD = 0.3
MIN_CLUSTER_SIZE = 2
ENTROPY_THRESHOLD = 1.5
```

## 🎬 Demo Flow

1. Start backend: `python backend/main.py`
2. Start frontend: `cd frontend && npm run dev`
3. Open `http://localhost:5173`
4. Add files to `root/original_files/`
5. Watch graph update in real-time
6. Click nodes to see details
7. Check `root/semantic_view/` for organized folders
8. Demo Link:https://drive.google.com/file/d/1NAraE66_sgn8NPLQarrUXU14h-TcNQDZ/view?usp=sharing
9. Demo pictures:https://drive.google.com/drive/folders/1dp5IDoJFlctOXBzOkTVUKRT5UId-Q6b6?usp=sharing

## 🏆 Hackathon Features

- ✅ Production-ready code
- ✅ Real backend integration (no mocks)
- ✅ Live semantic universe visualization
- ✅ Smooth animations
- ✅ Premium dark UI
- ✅ Error handling
- ✅ Modular architecture
- ✅ Complete documentation

## 📝 License

MIT

