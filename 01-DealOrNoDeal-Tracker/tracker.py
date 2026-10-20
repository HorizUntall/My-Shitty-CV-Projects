import cv2
import numpy as np
from grid import Grid
from point import Point

class Tracker:
    def __init__(self, src, speed=10):

        self.cap = cv2.VideoCapture(src)
        self.windowName = "Frame"
        cv2.namedWindow(self.windowName)
        self.speed = speed

        self.r = None
        self.c = None
        self.mDist = 15

        self.points = None
        self.curPos = None

        self.startDetect = False
        self.g = None # Grid placeholder
        self.calibrating = False

        self.render()

    def render(self):
        while True:
            ret, frame = self.cap.read()
            if not ret: break

            key = cv2.waitKey(self.speed) & 0xFF

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            clean_img = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel, iterations=3)
            ret, thresh = cv2.threshold(clean_img, 127, 255, cv2.THRESH_BINARY)
            
            display = frame.copy()

            # STATE 1: Custom calibration menu is live. Video keeps playing in the background
            if self.calibrating and self.g is not None:
                self.g.draw_ui(display)

                # Check if mouse clicked a specific cell to finalize setup
                if self.g.is_done:
                    self.curPos = self.g.chosenCell
                    self.points = [[None for _ in range(self.g.cols)] for _ in range(self.g.rows)]
                    for r in range(self.g.rows):
                        for c in range(self.g.cols):
                            mid_x, mid_y = self.g.grid[r][c]
                            self.points[r][c] = Point(mid_x, mid_y)
                    
                    self.calibrating = False
                    self.startDetect = True
                    cv2.setMouseCallback(self.windowName, lambda *args: None) # Reset mouse callback

            # STATE 2: Object tracking phase
            if self.startDetect:
                # Draw points
                for row in self.points:
                    for p in row:
                        p.draw(self.mDist, display)

                curX, curY = self.curPos
                curPt = self.points[curY][curX]
                curPt.detectChange(thresh, self.mDist, self.curPos)

            cv2.imshow(self.windowName, display)

            # Trigger Calibration Grid setup
            if not self.startDetect and not self.calibrating and key == ord('t'):
                self.calibrating = True
                # Instantiate Grid once, passing frame structural dimensions
                self.g = Grid(frame.shape, self.windowName)

            # Advance calibration screen to cell picking stage
            elif self.calibrating and key == ord('t'):
                self.g.choosingCell = True

            if key == ord('q'):
                break

        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    # tracker = Tracker('vids/dealOrNoDeal_60fps.mp4')
    tracker = Tracker(2)
    # tracker = Tracker("C:/Users/Ray Untal/Downloads/IMG_5276.MOV")