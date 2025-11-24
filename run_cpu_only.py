#!/usr/bin/env python3
"""
Script to run the application with CPU-only mode to avoid CUDA conflicts.
Usage: python run_cpu_only.py
"""

import os
import subprocess
import sys

# Set environment variables to force CPU usage
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["CUDA_LAUNCH_BLOCKING"] = "1"
os.environ["TORCH_USE_CUDA_DSA"] = "1"

# Force CPU for various ML libraries
os.environ["TRANSFORMERS_CACHE"] = "/tmp/transformers_cache"
os.environ["HF_DATASETS_OFFLINE"] = "1"


def main():
    """Run the streamlit app with CPU-only configuration"""
    try:
        print("Starting application in CPU-only mode...")
        print("Environment variables set:")
        print(
            f"  CUDA_VISIBLE_DEVICES: {os.environ.get('CUDA_VISIBLE_DEVICES', 'Not set')}"
        )
        print(
            f"  CUDA_LAUNCH_BLOCKING: {os.environ.get('CUDA_LAUNCH_BLOCKING', 'Not set')}"
        )

        # Run streamlit app
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)

    except KeyboardInterrupt:
        print("\nApplication stopped by user.")
    except subprocess.CalledProcessError as e:
        print(f"Error running application: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
