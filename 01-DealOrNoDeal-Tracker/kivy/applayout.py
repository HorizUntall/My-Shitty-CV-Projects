from kivy.core.window import Window
from kivy.lang import Builder
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.relativelayout import RelativeLayout
from kivy.properties import ObjectProperty
from kivy.utils import platform

from tracker import Tracker

class AppLayout(FloatLayout):
    tracker = ObjectProperty()

class ButtonsLayout(RelativeLayout):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def on_size(self, layout, size):
        if platform == 'android': 
            self.ids.screen.min_state_time = 0.3 
        else:
            self.ids.screen.min_state_time = 1
        if Window.width < Window.height:
            self.pos = (0 , 0)
            self.size_hint = (1 , 0.2)
            self.ids.other.pos_hint  = {'center_x':.3,'center_y':.5}
            self.ids.other.size_hint = (.2, None)
            self.ids.screen.pos_hint  = {'center_x':.7,'center_y':.5}
            self.ids.screen.size_hint = (.2, None)
        else:
            self.pos = (Window.width * 0.8, 0)
            self.size_hint = (0.2 , 1)
            self.ids.other.pos_hint  = {'center_x':.5,'center_y':.7}
            self.ids.other.size_hint = (None, .2)
            self.ids.screen.pos_hint  = {'center_x':.5,'center_y':.3}
            self.ids.screen.size_hint = (None, .2)

    def select_camera(self, facing):
        self.parent.tracker.select_camera(facing)
    
# Builder.load_file("./applayout.kv")
Builder.load_string("""

<AppLayout>:
    tracker: self.ids.preview
    Tracker:
        id: preview
        aspect_ratio: '16:9'
    # ButtonsLayout:
    #     id: buttons    

# <ButtonsLayout>:


""")