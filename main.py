#!/usr/bin/env python3
"""
Main entry point for the Python App Sandbox.
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

import uvicorn

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from sandbox.api import app
from sandbox.app_manager import AppManager
from sandbox.profile_manager import ProfileManager


def setup_logging(level: str = "INFO"):
    """Configure logging for the application."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('/workspace/logs/sandbox.log')
        ]
    )


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Python App Sandbox")
    parser.add_argument(
        "--host", 
        default="0.0.0.0", 
        help="Host to bind the server to"
    )
    parser.add_argument(
        "--port", 
        type=int, 
        default=8000, 
        help="Port to bind the server to"
    )
    parser.add_argument(
        "--log-level", 
        default="INFO", 
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )
    parser.add_argument(
        "--reload", 
        action="store_true", 
        help="Enable auto-reload for development"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    # Create necessary directories
    Path("/workspace/profiles").mkdir(exist_ok=True)
    Path("/workspace/logs").mkdir(exist_ok=True)
    Path("/workspace/uploads").mkdir(exist_ok=True)
    
    logger.info("Starting Python App Sandbox...")
    logger.info(f"Server will be available at http://{args.host}:{args.port}")
    
    # Check Docker availability
    try:
        import docker
        client = docker.from_env()
        client.ping()
        logger.info("Docker connection verified")
    except Exception as e:
        logger.error(f"Docker not available: {e}")
        logger.error("Please ensure Docker is installed and running")
        sys.exit(1)
    
    # Start the server
    uvicorn.run(
        "sandbox.api:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level=args.log_level.lower()
    )


if __name__ == "__main__":
    main()