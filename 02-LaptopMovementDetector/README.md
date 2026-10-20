# 🚨 Laptop Security Motion Detector

A lightweight Python security monitor that uses OpenCV to detect motion through your laptop's webcam and instantly sends a picture notification directly to your Telegram app.

## 📌 Overview

This project turns any computer with a webcam into an automated security monitor. When motion exceeds a configured threshold:

1. The detector triggers and waits for a customizable delay to capture the intruder clearly.
2. A high-resolution frame is captured and saved locally.
3. The image and alert message are sent directly to your personal Telegram chat via the Telegram Bot API.
4. The system enters a 60-second cooldown period to avoid message spam.

## 🔑 How to Get Your Telegram Bot Token and Chat ID

Before running the application, you need a Telegram Bot token and your personal Chat ID.

### 1. Create a Telegram Bot

1. Open Telegram and search for **[@BotFather](https://t.me/BotFather)**.
2. Send the message `/newbot` and follow the prompts to choose a bot name and username.
3. BotFather will provide your **HTTP API Token**, which looks similar to this:

   ```text
   7123456789:ABCdefGHIjklmNOPqrstUVwxyz
   ```

### 2. Get Your Personal Chat ID

1. Open Telegram and search for **[@userinfobot](https://t.me/userinfobot)**.
2. Send any message or press `/start`.
3. Copy the numeric **ID** returned by the bot, for example:

   ```text
   987654321
   ```

4. Open a chat with your newly created bot and send `/start` to allow it to message you.

### 3. Add Your Credentials to `sender.py`

Open `sender.py` and update the `BOT_TOKEN` and `CHAT_ID` values with your own credentials.

```python
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"
```

> **🔒 Security Note:** Never share your bot token or commit real credentials to a public repository. Consider using environment variables to store sensitive information.

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8 or later
- A working webcam
- A Telegram account
- An internet connection

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Create and Activate a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install opencv-python requests pandas
```

## ⚙️ How to Use

Run the application using `main.py`.

### Basic Usage

The default configuration uses a 5-second arming delay and a 5-second snapshot delay.

```bash
python main.py
```

### Command-Line Options

| Flag | Long Argument   | Default        | Description                                                            |
| ---- | --------------- | -------------- | ---------------------------------------------------------------------- |
| `-s` | `--start-delay` | `5`            | Countdown in seconds before the detector arms itself.                  |
| `-d` | `--snap-delay`  | `5`            | Delay in seconds after motion is detected before capturing a snapshot. |
| `-o` | `--output`      | `snapshot.jpg` | Output filename or path for the saved image.                           |

### Usage Examples

**Arm the detector after 10 seconds and capture a snapshot 2 seconds after motion is detected:**

```bash
python main.py -s 10 -d 2
```

**Save the snapshot to a custom location:**

```bash
python main.py -o /tmp/intruder.jpg
```

## 🛠️ Optional: Package as a Standalone Executable (Linux/Fedora)

You can package the application into a standalone executable using PyInstaller. This allows you to run `security-monitor` from your terminal without manually invoking the Python script.

### 1. Install PyInstaller

Make sure your virtual environment is activated, then run:

```bash
pip install pyinstaller
```

### 2. Build the Executable

```bash
pyinstaller --onefile --name security-monitor main.py
```

After the build completes, the executable will be available at:

```text
dist/security-monitor
```

### 3. Move the Executable to Your Local Binary Directory

```bash
mkdir -p ~/.local/bin
mv dist/security-monitor ~/.local/bin/
chmod +x ~/.local/bin/security-monitor
```

Ensure that `~/.local/bin` is included in your `PATH`.

### 4. Run the Application from Anywhere

```bash
security-monitor -s 10 -d 3
```

## ⚠️ Disclaimer

Use this tool responsibly and only on devices and in environments where you have appropriate authorization. Follow applicable privacy laws and obtain consent when monitoring other people.
