# PDF OCR API - AWS Ubuntu Deployment & Testing Guide

Complete guide for deploying and testing the PDF OCR API on AWS Ubuntu server.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Step-by-Step Deployment](#step-by-step-deployment)
- [Testing the API](#testing-the-api)
- [Production Deployment](#production-deployment)
- [Troubleshooting](#troubleshooting)
- [Security Best Practices](#security-best-practices)

---

## Prerequisites

### 1. Verify System Requirements

SSH into your AWS Ubuntu server and check:

```bash
# Check Python version (requires 3.8+)
python3 --version

# Check pip
pip3 --version

# Check Ollama is installed
ollama --version

# List Ollama models
ollama list
```

**Expected Output:**
```
Python 3.8.x or higher
pip 20.x or higher
ollama version x.x.x
ministral-3:14b should be in the model list
```

### 2. Install Missing Dependencies

If Python or pip is missing:
```bash
sudo apt update
sudo apt install python3 python3-pip -y
```

If Ollama is not installed:
```bash
curl https://ollama.ai/install.sh | sh
```

If Mistral model is not available:
```bash
ollama pull ministral-3:14b
```

### 3. Verify Ollama is Running

```bash
# Check Ollama service status
sudo systemctl status ollama

# If not running, start it
sudo systemctl start ollama

# Test Ollama
ollama list
```

---

## Step-by-Step Deployment

### Step 1: Navigate to Repository

```bash
cd /path/to/your/repository
# For example:
# cd /home/ubuntu/AWS_Final_OCR
```

### Step 2: Install Python Dependencies

```bash
# Install all required packages
pip3 install -r requirements.txt

# If you encounter permission issues, use --user flag
pip3 install --user -r requirements.txt
```

**Expected Installation:**
- pdf2image
- ollama
- Pillow
- tqdm
- fastapi
- uvicorn
- python-multipart

### Step 3: Verify Installation

```bash
# Check if packages are installed
pip3 list | grep -E "fastapi|uvicorn|ollama|pdf2image"
```

### Step 4: Start the API Server

**Option A: Foreground (for testing)**
```bash
python3 api.py
```

You should see output like:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Option B: Background with nohup**
```bash
nohup python3 api.py > api.log 2>&1 &

# Check if running
ps aux | grep api.py

# View logs
tail -f api.log
```

**Option C: Using uvicorn directly**
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

---

## Testing the API

### Quick Test: Health Check

Open a new terminal (or SSH session) and test:

```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "ollama": {
    "status": "running",
    "message": "Ollama is running"
  }
}
```

If you get this response, your API is working! ✅

### Test 1: Root Endpoint

```bash
curl http://localhost:8000/
```

**Expected Response:**
```json
{
  "message": "PDF OCR API",
  "version": "1.0.0",
  "endpoints": {
    "health": "/health",
    "upload": "/upload",
    "process": "/process",
    "files": "/files",
    "download": "/download/{filename}"
  }
}
```

### Test 2: Process a PDF

First, make sure you have a test PDF file:

```bash
# If you have PDF files in the repository
ls *.pdf

# Or download a sample PDF
curl -o test.pdf "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
```

Upload and process:

```bash
curl -X POST "http://localhost:8000/process" \
  -F "files=@BrightRock - Forrest Gorczany's Cover Proposal - reference 109967710.pdf"
```

Or if you have a simple test.pdf:
```bash
curl -X POST "http://localhost:8000/process" \
  -F "files=@test.pdf"
```

**Expected Response:**
```json
[
  {
    "filename": "test.pdf",
    "status": "success",
    "message": "OCR completed successfully",
    "total_pages": 5,
    "successful_pages": 5,
    "total_time": 23.45,
    "output_file": "OCR_test_20231217_120000.txt"
  }
]
```

**Note:** Processing may take 2-5 seconds per page. Wait for the response.

### Test 3: List OCR Files

```bash
curl http://localhost:8000/files
```

**Expected Response:**
```json
[
  {
    "filename": "OCR_test_20231217_120000.txt",
    "size": 12345,
    "created_at": "2023-12-17T12:00:00",
    "pdf_name": "test.pdf"
  }
]
```

### Test 4: Download OCR Result

Use the filename from the previous response:

```bash
curl "http://localhost:8000/download/OCR_test_20231217_120000.txt"
```

You should see the extracted text from the PDF.

### Test 5: Use Python Test Script

Run the automated test script:

```bash
python3 test_api.py
```

This will test all endpoints and show detailed results.

---

## Accessing from External Machine

If you want to access the API from outside AWS (e.g., from your local machine or frontend):

### Step 1: Configure AWS Security Group

1. Go to AWS EC2 Console
2. Select your instance
3. Click on Security → Security Groups
4. Click "Edit inbound rules"
5. Add rule:
   - **Type:** Custom TCP
   - **Port Range:** 8000
   - **Source:**
     - `My IP` (recommended for testing)
     - `0.0.0.0/0` (allows from anywhere - not recommended for production)
6. Save rules

### Step 2: Configure Ubuntu Firewall (UFW)

```bash
# Check firewall status
sudo ufw status

# Allow port 8000
sudo ufw allow 8000/tcp

# Verify
sudo ufw status
```

### Step 3: Verify API is Listening on All Interfaces

```bash
# Check if API is bound to 0.0.0.0
netstat -tlnp | grep 8000
```

You should see:
```
tcp        0      0 0.0.0.0:8000            0.0.0.0:*               LISTEN
```

If it shows `127.0.0.1:8000`, the API is only listening locally. Make sure `api.py` has:
```python
uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Step 4: Test from External Machine

Get your AWS instance public IP:
```bash
curl ifconfig.me
```

From your local machine:
```bash
# Replace with your actual public IP
curl http://YOUR-AWS-PUBLIC-IP:8000/health
```

**Example:**
```bash
curl http://54.123.45.67:8000/health
```

---

## Production Deployment

### Option 1: Run as Systemd Service (Recommended)

Create a systemd service file:

```bash
sudo nano /etc/systemd/system/pdf-ocr-api.service
```

Paste this content (update paths as needed):

```ini
[Unit]
Description=PDF OCR API Service
After=network.target ollama.service

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/home/ubuntu/AWS_Final_OCR
ExecStart=/usr/bin/python3 /home/ubuntu/AWS_Final_OCR/api.py
Restart=always
RestartSec=10
StandardOutput=append:/home/ubuntu/AWS_Final_OCR/api.log
StandardError=append:/home/ubuntu/AWS_Final_OCR/api_error.log

Environment="PATH=/usr/local/bin:/usr/bin:/bin"

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service (start on boot)
sudo systemctl enable pdf-ocr-api

# Start service
sudo systemctl start pdf-ocr-api

# Check status
sudo systemctl status pdf-ocr-api
```

**Manage the service:**
```bash
# Stop service
sudo systemctl stop pdf-ocr-api

# Restart service
sudo systemctl restart pdf-ocr-api

# View logs
sudo journalctl -u pdf-ocr-api -f
```

### Option 2: Using PM2 (Alternative)

```bash
# Install PM2
npm install -g pm2

# Start API with PM2
pm2 start api.py --interpreter python3 --name pdf-ocr-api

# View status
pm2 status

# View logs
pm2 logs pdf-ocr-api

# Make it start on system boot
pm2 startup
pm2 save
```

### Option 3: Using Screen (Simple Background)

```bash
# Start a screen session
screen -S pdf-ocr-api

# Run the API
python3 api.py

# Detach from screen: Press Ctrl+A then D

# Reattach to screen
screen -r pdf-ocr-api

# Kill screen session
screen -X -S pdf-ocr-api quit
```

---

## Troubleshooting

### Issue 1: Port Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
# Find process using port 8000
sudo lsof -i :8000

# Or
sudo netstat -tlnp | grep 8000

# Kill the process
kill -9 <PID>

# Or kill all Python processes
pkill -f api.py
```

### Issue 2: Ollama Not Responding

**Error:** `Ollama error: Connection refused`

**Solution:**
```bash
# Check Ollama status
sudo systemctl status ollama

# Restart Ollama
sudo systemctl restart ollama

# Test Ollama
ollama list

# If still not working, check logs
sudo journalctl -u ollama -n 50
```

### Issue 3: Module Not Found

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
# Reinstall dependencies
pip3 install -r requirements.txt

# If using system Python, try with --user
pip3 install --user -r requirements.txt

# Or use virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python api.py
```

### Issue 4: Permission Denied on Directories

**Error:** `Permission denied: 'uploads'` or `'ocr_outputs'`

**Solution:**
```bash
# Create directories if they don't exist
mkdir -p uploads ocr_outputs

# Set proper permissions
chmod 755 uploads ocr_outputs

# If still having issues
sudo chown -R $USER:$USER uploads ocr_outputs
```

### Issue 5: Can't Access from External Machine

**Symptoms:** API works on localhost but not from outside

**Checklist:**
1. ✅ API bound to 0.0.0.0 (not 127.0.0.1)
   ```bash
   netstat -tlnp | grep 8000
   ```

2. ✅ AWS Security Group allows port 8000
   - Check in EC2 Console

3. ✅ Ubuntu firewall allows port 8000
   ```bash
   sudo ufw status
   sudo ufw allow 8000/tcp
   ```

4. ✅ Using public IP (not private IP)
   ```bash
   curl ifconfig.me  # Get your public IP
   ```

### Issue 6: PDF Processing Hangs

**Symptoms:** `/process` endpoint never returns

**Solutions:**
1. Check if Ollama model is loaded:
   ```bash
   ollama list
   ```

2. Test Ollama directly:
   ```bash
   ollama run ministral-3:14b "Hello"
   ```

3. Check system resources:
   ```bash
   htop  # or top
   free -h
   ```

4. Reduce parallel workers:
   ```bash
   curl -X POST "http://localhost:8000/process" \
     -F "files=@test.pdf" \
     -F "max_workers=1"
   ```

### Issue 7: API Logs

View logs to debug issues:

**If using systemd:**
```bash
sudo journalctl -u pdf-ocr-api -f
```

**If using nohup:**
```bash
tail -f api.log
tail -f api_error.log
```

**Check API response directly:**
```bash
python3 -c "
import requests
try:
    r = requests.get('http://localhost:8000/health')
    print(r.json())
except Exception as e:
    print(f'Error: {e}')
"
```

---

## Security Best Practices

### 1. Restrict Security Group

Don't use `0.0.0.0/0` in production. Instead:
- Use specific IP ranges
- Use VPN or bastion host
- Put API behind load balancer

### 2. Use HTTPS

Set up reverse proxy with Nginx:

```bash
sudo apt install nginx -y

sudo nano /etc/nginx/sites-available/pdf-ocr-api
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/pdf-ocr-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 3. Add Authentication

Update `api.py` to require API keys or JWT tokens.

### 4. Rate Limiting

Use Nginx rate limiting or implement in FastAPI with `slowapi`.

### 5. Monitor Resources

```bash
# Install monitoring
sudo apt install htop iotop -y

# Monitor in real-time
htop

# Check disk space
df -h

# Check OCR output size
du -sh ocr_outputs/
```

### 6. Set Up Log Rotation

```bash
sudo nano /etc/logrotate.d/pdf-ocr-api
```

```
/home/ubuntu/AWS_Final_OCR/api.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

---

## Quick Reference Commands

### Start API
```bash
python3 api.py                                  # Foreground
nohup python3 api.py > api.log 2>&1 &          # Background
sudo systemctl start pdf-ocr-api                # Systemd service
```

### Test API
```bash
curl http://localhost:8000/health               # Health check
curl http://localhost:8000/                     # Root endpoint
curl -X POST http://localhost:8000/process -F "files=@test.pdf"  # Process PDF
```

### Check Status
```bash
ps aux | grep api.py                            # Check if running
sudo lsof -i :8000                              # Check port usage
netstat -tlnp | grep 8000                       # Check listening ports
```

### View Logs
```bash
tail -f api.log                                 # Nohup logs
sudo journalctl -u pdf-ocr-api -f              # Systemd logs
```

### Stop API
```bash
pkill -f api.py                                 # Kill process
sudo systemctl stop pdf-ocr-api                 # Stop systemd service
```

---

## Performance Tuning

### Adjust Workers

More workers = faster processing, but more memory:

```bash
curl -X POST "http://localhost:8000/process" \
  -F "files=@test.pdf" \
  -F "max_workers=8"  # Default is 4
```

### Adjust DPI

Lower DPI = faster, but less accurate:

```bash
curl -X POST "http://localhost:8000/process" \
  -F "files=@test.pdf" \
  -F "dpi=100"  # Default is 150
```

### Monitor Resource Usage

```bash
# CPU and Memory
htop

# Disk I/O
iotop

# Network
iftop
```

---

## Next Steps

1. ✅ API is running and tested
2. ✅ Configure AWS Security Group for external access
3. ✅ Set up systemd service for auto-start
4. ✅ Implement authentication
5. ✅ Set up HTTPS with Nginx
6. ✅ Configure monitoring and alerts
7. ✅ Test with frontend application

---

## Support

- **API Documentation:** `http://YOUR-IP:8000/docs`
- **Alternative Docs:** `http://YOUR-IP:8000/redoc`
- **Integration Guide:** See `API_INTEGRATION_GUIDE.md`
- **Frontend Examples:** See `frontend_examples.js`

---

## Changelog

**v1.0** - Initial deployment guide
- Complete installation instructions
- Testing procedures
- Production deployment options
- Troubleshooting guide
- Security best practices
