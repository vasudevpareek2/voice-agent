# Quick Start Guide - Windows DLL Issue Fix

## Problem
PyTorch is failing to load due to missing Windows DLL dependencies.

## Solution 1: Install Visual C++ Redistributable (Recommended)

1. **Download the Visual C++ Redistributable:**
   - Go to: https://aka.ms/vs/17/release/vc_redist.x64.exe
   - This is the official Microsoft download

2. **Install it:**
   - Run the downloaded file
   - Follow the installation wizard
   - Restart your computer when prompted

3. **Test the fix:**
   ```bash
   cd "C:\Users\Thrillophilia\Desktop\voice agent"
   venv\Scripts\python.exe diagnose.py
   ```

4. **If diagnostics pass, run the server:**
   ```bash
   cd backend
   python main.py
   ```

## Solution 2: Use CPU-Only PyTorch (Alternative)

If Solution 1 doesn't work, try this:

```bash
cd "C:\Users\Thrillophilia\Desktop\voice agent"
venv\Scripts\pip uninstall torch torchaudio -y
venv\Scripts\pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
```

Then install Visual C++ Redistributable anyway (Solution 1) and restart.

## Solution 3: System Update

Make sure your Windows is fully updated:
1. Go to Settings > Update & Security > Windows Update
2. Install all available updates
3. Restart your computer
4. Try again

## Solution 4: Fresh Virtual Environment

If all else fails, create a fresh virtual environment:

```bash
cd "C:\Users\Thrillophilia\Desktop\voice agent"
rmdir /s venv
python -m venv venv
venv\Scripts\activate
cd backend
pip install -r requirements.txt
```

## Expected Behavior After Fix

Once the DLL issue is resolved, you should see:

```
============================================================
SYSTEM INFORMATION
============================================================
Platform: Windows-10-10.0.19045-SP0
Python: 3.12.3
GPU Available: False/True
...
============================================================
DIAGNOSTIC SUMMARY
============================================================
[PASS] Python
[PASS] Platform  
[PASS] PyTorch
[PASS] Dependencies
[PASS] DLL

[SUCCESS] All checks passed! System is ready.
```

## Contact Support

If none of these solutions work, this might be a system-specific issue. Please:
1. Note your Windows version
2. Note the exact error message
3. Check if you have any antivirus software that might be blocking DLL loading
4. Try running as Administrator

The Visual C++ Redistributable solution (Solution 1) works for 95% of Windows users with this issue.
