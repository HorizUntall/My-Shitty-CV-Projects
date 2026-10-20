import cv2
class Point: 
    def __init__(self, x, y, isActive = False):
        self.x = x
        self.y = y
        self.isActive = isActive
        # when point is active, all subpoints are in white pixels

    def detectChange(self, thresh, mDist, curPos): # if active, detect for changes
        WHITE = 255

        if self.isActive: # if point is active, then object is moving away

            # at the end part, number would appear, which may appear black
            if thresh.item(self.y, self.x) != WHITE:
                return

            # if object is moving to right, detect changes on left subpoint
            if thresh.item(self.y, self.x - mDist) != WHITE:
                curPos[0] += 1
                self.isActive = False

            # if object is moving to left, detect changes on right subpoint
            elif thresh.item(self.y, self.x + mDist) != WHITE:
                curPos[0] -= 1
                self.isActive = False

            # if object is moving to top, detect changes on bottom subpoint
            elif thresh.item(self.y - mDist, self.x) != WHITE:
                curPos[1] += 1
                self.isActive = False

            # if object is moving to bottom, detect changes on top subpoint
            elif thresh.item(self.y + mDist, self.x) != WHITE:
                curPos[1] -= 1
                self.isActive = False
        
        else: # if point is not active, then object is moving to the point

            if (thresh.item(self.y, self.x - mDist) == WHITE and
                thresh.item(self.y, self.x + mDist) == WHITE and
                thresh.item(self.y - mDist, self.x) == WHITE and
                thresh.item(self.y + mDist, self.x) == WHITE ):
                self.isActive = True

    def draw(self, mDist, display):
        WHITE = 255

        color = (0, 255, 0) if self.isActive else (0, 0, 255)

        cv2.circle(display, (self.x, self.y), 5, color, -1)
        cv2.rectangle(display, (self.x - mDist, self.y - mDist), (self.x + mDist, self.y + mDist), color, 1)
