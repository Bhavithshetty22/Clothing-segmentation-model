"""Setup script to install CUDA-enabled PyTorch for GPU training"""

import subprocess
import sys

def check_cuda_version():
    """Check NVIDIA driver and CUDA version"""
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
        if result.returncode == 0:
            print("NVIDIA GPU detected!")
            print(result.stdout.split('\n')[8:12])  # Show GPU info
            return True
        else:
            print("nvidia-smi not found. Make sure NVIDIA drivers are installed.")
            return False
    except FileNotFoundError:
        print("nvidia-smi not found. Make sure NVIDIA drivers are installed.")
        return False

def install_pytorch_cuda():
    """Install PyTorch with CUDA support"""
    print("\n" + "="*60)
    print("Installing PyTorch with CUDA support")
    print("="*60)
    
    # Check CUDA version
    cuda_available = check_cuda_version()
    
    if not cuda_available:
        print("\nWARNING: Could not detect NVIDIA GPU.")
        print("You may need to install NVIDIA drivers first.")
        response = input("\nContinue anyway? (y/n): ")
        if response.lower() != 'y':
            return
    
    # Install PyTorch with CUDA 11.8 or 12.1 (most common)
    print("\nInstalling PyTorch with CUDA 11.8 support...")
    print("(RTX 4060 supports CUDA 11.8+)")
    
    # PyTorch 2.0+ with CUDA 11.8
    cmd = [
        sys.executable, "-m", "pip", "install", 
        "torch", "torchvision", "torchaudio",
        "--index-url", "https://download.pytorch.org/whl/cu118"
    ]
    
    print(f"\nRunning: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        print("\n✓ PyTorch with CUDA installed!")
        print("\nVerifying installation...")
        
        # Verify
        import torch
        print(f"PyTorch version: {torch.__version__}")
        print(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"CUDA version: {torch.version.cuda}")
            print(f"GPU: {torch.cuda.get_device_name(0)}")
            print("\n✓ GPU setup complete! You can now train on GPU.")
        else:
            print("\n⚠ CUDA still not available. You may need to:")
            print("  1. Restart your terminal/Python session")
            print("  2. Check NVIDIA driver installation")
            print("  3. Verify CUDA toolkit is installed")
    else:
        print("\n✗ Installation failed. Try manual installation:")
        print("  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")

if __name__ == "__main__":
    install_pytorch_cuda()
