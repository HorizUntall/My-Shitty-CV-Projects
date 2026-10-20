from kivy.clock import mainthread, Clock
from kivy.graphics.texture import Texture
from kivy.graphics import Color, Rectangle
from camera4kivy import Preview

import numpy as np
import cv2
from functools import partial

from tracker_files.grid import Grid
from tracker_files.point import Point

class Tracker(Preview):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.analyzed_texture = None

        # Other variables 
        self.click_count = 0
        self.click_interval = 0.250 # 250 milliseconds for a double click

        # Tracker variables
        self.r = None
        self.c = None
        self.mDist = 10 # update so it changes depending on cell width and height and some ratio
        self.startDetect = False

        self.points = None
        self.curPos = None

        self.g = None

        self.camera_spatial_data = None

    def analyze_pixels_callback(self, pixels, image_size, image_pos, scale, mirror):

        self.camera_spatial_data = (image_size, image_pos, scale, mirror)

        if self.g is None:
            self.g = Grid(image_size)
        else:
            # Handle Changes in size
            if (self.g.imgWidth, self.g.imgHeight) != (image_size[0], image_size[1]):
                self.g.imgWidth = image_size[0]
                self.g.imgHeight = image_size[1]
                self.g.setBorderValues()

        rgba_frame = np.frombuffer(pixels, np.uint8).reshape(image_size[1], image_size[0], 4)
        gray = cv2.cvtColor(rgba_frame, cv2.COLOR_BGR2GRAY)

        # kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        # clean_img = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel, iterations=3)
        ret, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

        """
        Process:
        1. Non tracking mode: user can edit bounds
        2. Tracking mode: once the user double-clicks the cell, tracking starts
        """

        # display = frame.copy()
        display = rgba_frame.copy()
        if self.g is not None:
            self.g.draw_ui(display)

            if self.g.isTracking and self.points is None:
                self.curPos = self.g.chosenCell.copy()
                self.points = [[None for _ in range(self.g.cols)] for _ in range(self.g.rows)]
                for r in range(self.g.rows):
                    for c in range(self.g.cols):
                        mid_x, mid_y = self.g.grid[r][c]
                        self.points[r][c] = Point(mid_x, mid_y)
                
                self.startDetect = True

        if self.startDetect and self.points is not None:
            # self.mDist = min(self.g.cellHeight, self.g.cellWidth) // 4
            for row in self.points:
                for p in row:
                    p.draw(self.mDist, display)

            curX, curY = self.curPos
            # curPt = self.points[curY][curX]
            # curPt.detectChange(thresh, self.mDist, self.curPos)

            # Draw a special highlighted border around the CURRENT active tracking cell
            # So you can see where the active tracker is looking!
            # gapWidth = 0 if self.g.cols <= 1 else int((self.g.gapXRatio * self.g.borderWidth) / (self.g.cols - 1))
            # gapHeight = 0 if self.g.rows <= 1 else int((self.g.gapYRatio * self.g.borderHeight) / (self.g.rows - 1))
            
            # cell_left = self.g.borderLeft + curX * (self.g.cellWidth + gapWidth)
            # cell_top = self.g.borderTop + curY * (self.g.cellHeight + gapHeight)
            # cv2.rectangle(display, (cell_left, cell_top), 
            #               (cell_left + self.g.cellWidth, cell_top + self.g.cellHeight), 
            #               (255, 255, 0, 255), 3) # Heavy yellow outline for the tracked cell

            curPt = self.points[curY][curX]
            curPt.detectChange(thresh, self.mDist, self.curPos)
    
        # display = cv2.cvtColor(display, cv2.COLOR_BGR2RGBA)
        # display = display.tobytes()
        display = display.tobytes()
        self.make_thread_safe(display, image_size)

    @mainthread
    def make_thread_safe(self, pixels, size):
        if (
            not self.analyzed_texture or 
            self.analyzed_texture.size[0] != size[0] or
            self.analyzed_texture.size[1] != size[1]
            ):
            self.analyzed_texture = Texture.create(size=size, colorfmt='rgba')
            self.analyzed_texture.flip_vertical()

        if self.camera_connected:
            self.analyzed_texture.blit_buffer(pixels, colorfmt='rgba')
        else:
            self.analyzed_texture = None

    def canvas_instructions_callback(self, texture, tex_size, tex_pos):
        if self.analyzed_texture:
            Color(1,1,1,1)
            Rectangle(texture = self.analyzed_texture,
                      size = tex_size,
                      pos = tex_pos)
            
    # ---- TOUCH & DRAGGING SYSTEM -----

    def get_translated_cv_coordinates(self, touch):
        if not self.camera_spatial_data:
            return int(touch.x, touch.y)
        
        img_size, img_pos, scale, mirror = self.camera_spatial_data

        local_x = touch.x - img_pos[0]
        local_y = touch.y - img_pos[1]

        img_x = local_x / scale
        img_y = local_y / scale

        if mirror:
            img_x = img_size[0] - img_x

        opencv_x = int(img_x)
        opencv_y = int(img_size[1] - img_y)
        
        opencv_x = max(0, min(opencv_x, img_size[0] - 1))
        opencv_y = max(0, min(opencv_y, img_size[1] - 1))

        return opencv_x, opencv_y


    def on_touch_down(self, touch):

        if self.g is None: 
            return super().on_touch_down(touch)

        if self.collide_point(touch.x, touch.y):

            cv_x, cv_y = self.get_translated_cv_coordinates(touch)

            self.g.dragging = True
            self.click_count += 1

            if self.click_count == 1:
                Clock.schedule_once(partial(self.check_double_click, touch), self.click_interval)

            elif self.click_count == 2:
                self.click_count = 0
                self.g.manage_clicks(0, cv_x, cv_y, doubleClick=True)
                return True
        return super().on_touch_down(touch)
            
    def check_double_click(self, touch, dt):
        if self.click_count == 1:
            self.click_count = 0
            cv_x, cv_y = self.get_translated_cv_coordinates(touch)
            self.g.manage_clicks(0, cv_x, cv_y)
            
    def on_touch_move(self, touch):
        if self.g is None:
            return super().on_touch_move(touch)

        if self.g.dragging and self.collide_point(touch.x, touch.y):
            cv_x, cv_y = self.get_translated_cv_coordinates(touch)
            self.g.manage_clicks(1, cv_x, cv_y)
        else:
            self.g.dragging = False
        return super().on_touch_move(touch)
    
    def on_touch_up(self, touch):
        if self.g is not None:
            cv_x, cv_y = self.get_translated_cv_coordinates(touch)
            self.g.manage_clicks(2, cv_x, cv_y)
        return super().on_touch_up(touch)