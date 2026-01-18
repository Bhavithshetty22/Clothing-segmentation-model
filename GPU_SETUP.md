# GPU Setup for RTX 4060

## Current Status
- PyTorch installed: **CPU-only version** (2.8.0+cpu)
- Need: **CUDA-enabled PyTorch** to use RTX 4060

## Step 1: Install CUDA-enabled PyTorch

Run this command to install PyTorch with CUDA 11.8 support (compatible with RTX 4060):

```bash
pip uninstall torch torchvision torchaudio -y
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

Or use the setup script:
```bash
python setup_gpu.py
```

## Step 2: Verify GPU Detection

After installation, verify GPU is detected:

```bash
python -c "import torch; print('CUDA:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A')"
```

Should show:
```
CUDA: True
GPU: NVIDIA GeForce RTX 4060
```

## Step 3: Train with GPU

Once GPU is detected, training will automatically use it:

```bash
python train_segmentation.py --data_dir fashion_dataset --model_type deeplabv3 --batch_size 8 --num_epochs 50
```

The script automatically detects and uses GPU if available.

## Expected Performance (RTX 4060)

- **Batch size**: 8-16 (depending on image size)
- **Training time**: ~3-5 hours for 50 epochs (vs 20+ hours on CPU)
- **Speedup**: ~5-10x faster than CPU

## Troubleshooting

### "CUDA not available" after installation
1. Restart your terminal/Python session
2. Check NVIDIA drivers: `nvidia-smi`
3. Verify CUDA toolkit is installed

### Out of Memory errors
- Reduce batch size: `--batch_size 4`
- Use gradient accumulation (will add to script if needed)

### Slow training
- Make sure GPU is being used (check `nvidia-smi` during training)
- Increase batch size if memory allows
- Use mixed precision training (will add if needed)
