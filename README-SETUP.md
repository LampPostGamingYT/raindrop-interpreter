# Setting Up .drop File Association

To enable double-clicking `.drop` files to run them, follow these steps:

## Automatic Setup (Recommended)

1. **Right-click** on `setup-drop-association.ps1`
2. Select **"Run with PowerShell"** or **"Run as Administrator"**
3. If prompted, allow the script to run
4. The script will register the file association

## Manual Setup (Alternative)

If the automatic setup doesn't work, you can manually set up the association:

1. Right-click on any `.drop` file
2. Select **"Open with"** → **"Choose another app"**
3. Click **"More apps"** if needed
4. Click **"Look for another app on this PC"**
5. Navigate to this folder and select `raindrop-launcher.bat`
6. Check **"Always use this app to open .drop files"**
7. Click **"OK"**

## Verification

After setup, double-click any `.drop` file (like `example.drop` or `test.drop`) and it should run the Raindrop interpreter automatically.

## Troubleshooting

- **"Python is not recognized"**: Make sure Python is installed and added to your PATH
- **Script won't run**: Right-click the PowerShell script and select "Run as Administrator"
- **Association not working**: Try restarting Windows Explorer or logging out and back in

