# Code modified from: https://www.geeksforgeeks.org/python/webcam-motion-detector-python/

import cv2
import os
import time
import pandas
from datetime import datetime


class Detector:
    def __init__(self) -> None:
        self.static_back: cv2.GaussianBlur = None
        self.motion_list: list[int] = [None, None]
        self.df = pandas.DataFrame(columns=["Start", "End"])
        self.video: cv2.VideoCapture = None

    def start(self, output_path: str = "snapshot.jpg", snap_delay: int = 5) -> str | None:
        """
        Monitors webcam for motion.
        When motion is detected, waits x seconds, captures a frame, 
        saves it to `output_path`, releases resources, and returns the path.
        """
        self.video = cv2.VideoCapture(0)

        while True:
            check, frame = self.video.read()
            if not check:
                break

            motion = 0
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            if self.static_back is None:
                self.static_back = gray
                continue

            diff_frame = cv2.absdiff(self.static_back, gray)

            thresh_frame = cv2.threshold(diff_frame, 30, 255, cv2.THRESH_BINARY)[1]
            thresh_frame = cv2.dilate(thresh_frame, None, iterations=2)   

            cnts, _ = cv2.findContours(thresh_frame.copy(), 
                cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            for contour in cnts:
                if cv2.contourArea(contour) < 10000:
                    continue
                motion = 1

                (x, y, w, h) = cv2.boundingRect(contour)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)

            self.motion_list.append(motion)
            self.motion_list = self.motion_list[-2:]

            if self.motion_list[-1] == 1 and self.motion_list[-2] == 0:
                print(f"Motion detected! Waiting {snap_delay} seconds before capturing snapshot...")

                # Wait x seconds, then read a fresh frame for the clear snapshot
                time.sleep(snap_delay)
                check, fresh_frame = self.video.read()
                
                # Fall back to current frame if fresh_frame read fails
                saved_frame = fresh_frame if check else frame

                # Save frame image to file
                cv2.imwrite(output_path, saved_frame)
                print(f"📸 Snapshot saved to {output_path}")

                self.clean()
                return output_path

            key = cv2.waitKey(1)
            if key == ord('q'):
                break

        self.clean()
        return None

    def clean(self) -> None:
        if self.video is not None:
            self.video.release()
        cv2.destroyAllWindows()


# Test
if __name__ == "__main__":
    detector = Detector()
    saved_img = detector.start()
    print(f"Result: {saved_img}")