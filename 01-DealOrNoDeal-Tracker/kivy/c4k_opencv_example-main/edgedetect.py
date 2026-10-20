from kivy.clock import mainthread, Clock
from kivy.graphics import Color, Rectangle
from kivy.graphics.texture import Texture
import numpy as np
import cv2
from camera4kivy import Preview
from functools import partial

class EdgeDetect(Preview):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.analyzed_texture = None

        self.dragging = False
        self.click_count = 0
        self.click_interval = 0.250
        self.curWidth = self.width
        self.curHeight = self.height

    ####################################
    # Analyze a Frame - NOT on UI Thread
    ####################################

    def analyze_pixels_callback(self, pixels, image_size, image_pos, scale, mirror):
        # pixels : analyze pixels (bytes)
        # image_size   : analyze pixels size (w,h)
        # image_pos    : location of Texture in Preview (due to letterbox)
        # scale  : scale from Analysis resolution to Preview resolution
        # mirror : true if Preview is mirrored
        
        if (self.curWidth, self.curHeight) != (self.width, self.height):
            print("Changing size")
            self.curWidth = self.width
            self.curHeight = self.height

        self.mapping_parameters = (image_size, image_pos, scale, mirror)
        
        rgba   = np.frombuffer(pixels, np.uint8).reshape(image_size[1],
                                                         image_size[0], 4)
        # Note, analyze_resolution changes the result. Because with a smaller
        # resolution the gradients are higher and more edges are detected.
        
        # ref https://likegeeks.com/python-image-processing/
        gray   = cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY)
        blur   = cv2.GaussianBlur(gray, (3,3), 0)
        edges  = cv2.Canny(blur,50,100)
        rgba   = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGBA) 
        pixels = rgba.tobytes()

        self.make_thread_safe(pixels, image_size) 

    @mainthread
    def make_thread_safe(self, pixels, size):
        if not self.analyzed_texture or\
           self.analyzed_texture.size[0] != size[0] or\
           self.analyzed_texture.size[1] != size[1]:
            self.analyzed_texture = Texture.create(size=size, colorfmt='rgba')
            self.analyzed_texture.flip_vertical()
        if self.camera_connected:
            self.analyzed_texture.blit_buffer(pixels, colorfmt='rgba') 
        else:
            # Clear local state so no thread related ghosts on re-connect
            self.analyzed_texture = None
            
    ################################
    # Annotate Screen - on UI Thread
    ################################

    def canvas_instructions_callback(self, texture, tex_size, tex_pos):
        # texture : preview Texture
        # size    : preview Texture size (w,h)
        # pos     : location of Texture in Preview Widget (letterbox)
        # Add the analyzed image
        if self.analyzed_texture:
            Color(1,1,1,1)
            Rectangle(texture= self.analyzed_texture,
                      size = tex_size, pos = tex_pos)


    def on_touch_down(self, touch):
        if self.collide_point(touch.x, touch.y):
            print(f"Screen Clicks - X: {touch.x}, Y: {touch.y}")
            self.dragging = True

            self.click_count += 1

            if self.click_count == 1:
                Clock.schedule_once(partial(self.check_double_click, "Hello"), self.click_interval)
            elif self.click_count == 2:
                self.click_count = 0
                self.handle_double_click(touch)
                return True

        return super().on_touch_down(touch)
    
    def check_double_click(self, x, dt):
        if self.click_count == 1:
            self.click_count = 0
            print(x)
            self.handle_single_click()
    
    def handle_single_click(self):
        print("Single Click")

    def handle_double_click(self, touch):
        print("Double Click")
    
    def on_touch_move(self, touch):
        if self.dragging and self.collide_point(touch.x, touch.y):
            print(f"dragging: X: {touch.x}, Y: {touch.y}")
        else:
            self.dragging = False
        return super().on_touch_move(touch)
    
    def on_touch_up(self, touch):
        self.dragging = False
        return super().on_touch_up(touch)


    # def get_opencv_coordinates(self, screen_x, screen_y):
    #     if not self.mapping_parameters:
    #         return int(screen_x), int(screen_y)
        
    #     size, pos, scale, mirror = self.mapping_parameters

    #     img_x, img_y = self.ids.preview.preview_to_image_coordinates(screen_x, screen_y, size, pos, mirror)
    #     self.ids.pre

    #     camera_w, camera_h = size
    #     inverted_cv_y = camera_h - int(img_y)

    #     return int(img_x), inverted_cv_y