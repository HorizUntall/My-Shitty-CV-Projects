import argparse
import os
import sys
import time

from detector import Detector
from sender import send_telegram_alert

# Project directory path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def monitor_system(start_delay: int = 5, snap_delay: int = 5, output_path: str = "snapshot.jpg"):
    print(f"🚨 Security monitor initializing (Arming in {start_delay}s)...")
    time.sleep(start_delay)

    print("👁️ Detector active! Watching camera...")
    detector = Detector()
    image_path = detector.start(output_path=output_path, snap_delay=snap_delay)

    if image_path:
        print("🎯 Motion detected! Sending Telegram alert...")
        alert_text = (
            "🚨 **Security Warning!**\n"
            "Your laptop has detected activity. Check your system immediately."
        )
        send_telegram_alert(alert_text, image_path=image_path)
        print("⏳ Entering 60s cooldown...")
        time.sleep(60)


def main():
    parser = argparse.ArgumentParser(
        description="Laptop Motion Detector with Telegram Notifications"
    )
    parser.add_argument(
        "-s", "--start-delay", type=int, default=5, help="Delay (seconds) before arming detector"
    )
    parser.add_argument(
        "-d", "--snap-delay", type=int, default=5, help="Delay (seconds) after motion before snapshot"
    )
    parser.add_argument(
        "-o", "--output", type=str, default="snapshot.jpg", help="Filename/path for snapshot image"
    )

    args = parser.parse_args()

    if not os.path.isabs(args.output):
        args.output = os.path.join(PROJECT_DIR, args.output)

    try:
        monitor_system(
            start_delay=args.start_delay,
            snap_delay=args.snap_delay,
            output_path=args.output,
        )
    except KeyboardInterrupt:
        print("\n👋 Security monitor stopped manually.")
        sys.exit(0)


if __name__ == "__main__":
    main()