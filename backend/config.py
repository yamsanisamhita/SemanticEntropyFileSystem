import os
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Paths
    ROOT_DIR: Path = Path("./root")
    ORIGINAL_FILES_DIR: Path = ROOT_DIR / "original_files"
    SEMANTIC_VIEW_DIR: Path = ROOT_DIR / "semantic_view"
    
    # Model settings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    SIMILARITY_THRESHOLD: float = 0.3
    
    # Clustering settings
    MIN_CLUSTER_SIZE: int = 2
    MIN_SAMPLES: int = 1
    ENTROPY_THRESHOLD: float = 1.5
    
    # Performance
    BATCH_SIZE: int = 32
    UPDATE_INTERVAL: float = 2.0
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    class Config:
        env_file = ".env"

settings = Settings()

# Ensure directories exist
settings.ROOT_DIR.mkdir(exist_ok=True)
settings.ORIGINAL_FILES_DIR.mkdir(exist_ok=True)
settings.SEMANTIC_VIEW_DIR.mkdir(exist_ok=True)
