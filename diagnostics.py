#!/usr/bin/env python3
"""
Diagnostic script to test different device configurations for the punctuation model.
This helps identify the best configuration for your system.
"""

import os
import sys


def test_punctuation_model():
    """Test punctuation model with different device configurations"""

    configurations = [
        ("CPU only (recommended)", {"CUDA_VISIBLE_DEVICES": ""}),
        (
            "CUDA with blocking",
            {"CUDA_LAUNCH_BLOCKING": "1", "TORCH_USE_CUDA_DSA": "1"},
        ),
        ("Default (no env vars)", {}),
    ]

    for config_name, env_vars in configurations:
        print(f"\n=== Testing {config_name} ===")

        # Set environment variables
        original_env = {}
        for key, value in env_vars.items():
            original_env[key] = os.environ.get(key)
            os.environ[key] = value

        try:
            from deepmultilingualpunctuation import PunctuationModel

            # Test initialization
            print("Initializing PunctuationModel...")
            model = PunctuationModel()

            # Test basic functionality
            test_text = "hola como estas bien gracias"
            print(f"Testing with: '{test_text}'")
            result = model.restore_punctuation(test_text)
            print(f"Result: '{result}'")
            print(f"✅ SUCCESS: {config_name}")

            # Clean up
            del model
            break

        except Exception as e:
            print(f"❌ FAILED: {config_name}")
            print(f"Error: {e}")

        finally:
            # Restore original environment
            for key, original_value in original_env.items():
                if original_value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = original_value


def test_cuda_availability():
    """Check CUDA availability"""
    print("=== CUDA Availability Test ===")

    try:
        import torch

        print(f"PyTorch installed: {torch.__version__}")
        print(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"CUDA device count: {torch.cuda.device_count()}")
            print(f"Current device: {torch.cuda.current_device()}")
            print(f"Device name: {torch.cuda.get_device_name()}")
    except ImportError:
        print("PyTorch not installed")

    try:
        import tensorflow as tf

        print(f"TensorFlow installed: {tf.__version__}")
        print(f"GPU devices: {tf.config.list_physical_devices('GPU')}")
    except ImportError:
        print("TensorFlow not installed")


if __name__ == "__main__":
    print("🔍 Diagnostic Tool for Punctuation Model CUDA Issues")
    print("=" * 60)

    test_cuda_availability()
    test_punctuation_model()

    print("\n" + "=" * 60)
    print("💡 Recommendations:")
    print("1. Use CPU-only mode by setting CUDA_VISIBLE_DEVICES=''")
    print("2. Run with: python run_cpu_only.py")
    print("3. If you need GPU, ensure no other processes are using it")
