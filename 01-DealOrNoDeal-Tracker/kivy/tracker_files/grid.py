import cv2
from .dataHandler import createData, getData

class Grid:

    def __init__(self, img_shape, isTracking = False):
        
        # self.imgHeight, self.imgWidth = img_shape[:2]
        self.imgWidth, self.imgHeight = img_shape
        self.isTracking = isTracking

        # JSON Data
        # IMPORTANT!!!: might need to update to handle changes while using app
        self.jsonData = getData()
        self.widthRatio = self.jsonData["widthRatio"]
        self.heightRatio = self.jsonData["heightRatio"]
        self.gapXRatio = self.jsonData["gapXRatio"]
        self.gapYRatio = self.jsonData["gapYRatio"]
        self.rows = self.jsonData["rows"]
        self.cols = self.jsonData["cols"]

        self.dragging = False
        self.active_side = None

        self.cellWidth = 0
        self.cellHeight = 0

        self.grid = [[-1 for _ in range(self.cols)] for _ in range(self.rows)]
        self.cellCoordinates = None
        self.chosenCell = None

        self.setBorderValues()

    def setBorderValues(self):
        self.borderHeight = int(self.imgHeight * self.heightRatio)
        self.borderWidth = int(self.imgWidth * self.widthRatio)
        self.borderLeft = int((self.imgWidth * (1 - self.widthRatio)) // 2)
        self.borderRight = self.borderLeft + self.borderWidth
        self.borderTop = int((self.imgHeight * (1 - self.heightRatio)) // 2)
        self.borderBottom = self.borderTop + self.borderHeight

    def draw_ui(self, display):
        """ Draws the grid UI components onto the active video frame """

        # Draw center and middle line
        cv2.line(display, (self.imgWidth // 2, 0), (self.imgWidth // 2, self.imgHeight), (100, 100, 0), 2)
        cv2.line(display, (0, self.imgHeight // 2), (self.imgWidth, self.imgHeight // 2), (100, 100, 0), 2)

        # Draw rectangle for outer border (Center- and Middle-based)
        cv2.rectangle(display, (self.borderLeft, self.borderTop), (self.borderRight, self.borderBottom), (255, 0, 255), 2)

        # Draw grid cells
        gapWidth = 0 if self.cols <= 1 else int((self.gapXRatio * self.borderWidth) / (self.cols - 1))
        gapHeight = 0 if self.rows <= 1 else int((self.gapYRatio * self.borderHeight) / (self.rows - 1))
        self.cellWidth = int(((1 - self.gapXRatio) * self.borderWidth) / (self.cols))
        self.cellHeight = int(((1 - self.gapYRatio) * self.borderHeight) / (self.rows))

        curTop = self.borderTop
        isAdjustingCell = True
        for r in range(self.rows):
            curLeft = self.borderLeft
            for c in range(self.cols):
                if isAdjustingCell:
                    cv2.rectangle(display, (curLeft, curTop), (curLeft + self.cellWidth, curTop + self.cellHeight), (0, 223, 255), 2) # draw adjusting cell
                    isAdjustingCell = False
                else:
                    cv2.rectangle(display, (curLeft, curTop), (curLeft + self.cellWidth, curTop + self.cellHeight), (150, 0, 0), 2) # draw cell
                curLeft += self.cellWidth + gapWidth
            curTop += self.cellHeight + gapHeight

    def manage_clicks(self, event, x, y, doubleClick=False):
        """
        Events:
        0 : EVENT_LBUTTONDOWN
        1 : EVENT_MOUSEMOVE
        2: EVENT_LBUTTONUP
        """
        PIXEL_RANGE = 15

        if event == 0:
            if not self.isTracking:

                # Double Click = Selecting cell and start tracking
                if doubleClick:
                    self.cellCoordinates = [x, y]
                    self.isTracking = True
                    self.getGrid()
                    self.saveChanges()
                    print("Tracking Starts")
                    return

                # If dragging left border
                if abs(x - self.borderLeft) < PIXEL_RANGE:
                    self.active_side = "left"
                    self.dragging = True

                # If dragging right border
                elif abs(x - self.borderRight) < PIXEL_RANGE:
                    self.active_side = "right"
                    self.dragging = True

                # If dragging top border
                elif abs(y - self.borderTop) < PIXEL_RANGE:
                    self.active_side = "top"
                    self.dragging = True

                # If dragging bottom border
                elif abs(y - self.borderBottom) < PIXEL_RANGE:
                    self.active_side = "bottom"
                    self.dragging = True

                else:
                    # Calculate current cell dimensions
                    # cellWidth = int(((1 - self.gapXRatio) * self.borderWidth) / self.cols)
                    # cellHeight = int(((1 - self.gapYRatio) * self.borderHeight) / self.rows)
                    
                    # If clicking near the vertical line that ends the first column
                    if abs(x - (self.borderLeft + self.cellWidth)) < PIXEL_RANGE:
                        if self.borderTop <= y <= (self.borderTop + self.cellHeight):
                            self.active_side = "gapX"
                            self.dragging = True
                    
                    # If clicking near the horizontal line that ends the first row
                    elif abs(y - (self.borderTop + self.cellHeight)) < PIXEL_RANGE:
                        if self.borderLeft <= x <= (self.borderLeft + self.cellWidth):
                            self.active_side = "gapY"
                            self.dragging = True

        elif event == 1:
            if self.dragging:
                if self.active_side == "left":
                    dist_from_center = abs((self.imgWidth // 2) - x)
                    self.widthRatio = (dist_from_center * 2) / self.imgWidth

                elif self.active_side == "right":
                    dist_from_center = abs(x - (self.imgWidth // 2))
                    self.widthRatio = (dist_from_center * 2) / self.imgWidth

                elif self.active_side == "top":
                    dist_from_center = abs((self.imgHeight // 2) - y)
                    self.heightRatio = (dist_from_center * 2) / self.imgHeight

                elif self.active_side == "bottom":
                    dist_from_center = abs(y - (self.imgHeight // 2))
                    self.heightRatio = (dist_from_center * 2) / self.imgHeight

                elif self.active_side == "gapX":
                    pos_in_grid = max(1, x - self.borderLeft)
                    cell_pct = pos_in_grid / self.borderWidth
                    self.gapXRatio = max(0.0, min(1.0 - (cell_pct * self.cols), 0.9))

                elif self.active_side == "gapY":
                    pos_in_grid = max(1, y - self.borderTop)
                    cell_pct = pos_in_grid / self.borderHeight
                    self.gapYRatio = max(0.0, min(1.0 - (cell_pct * self.rows), 0.9))

                self.setBorderValues()

        elif event == 2:
            self.dragging = False
            self.active_side = None

    def saveChanges(self):
        self.jsonData.update({
            "widthRatio": self.widthRatio, "heightRatio": self.heightRatio,
            "gapXRatio": self.gapXRatio, "gapYRatio": self.gapYRatio,
            "rows": self.rows, "cols": self.cols
        })
        createData(self.jsonData)

    def getGrid(self):

        gapWidth = 0 if self.cols <= 1 else int((self.gapXRatio * self.borderWidth) / (self.cols - 1))
        gapHeight = 0 if self.rows <= 1 else int((self.gapYRatio * self.borderHeight) / (self.rows - 1))
        cellWidth = int(((1 - self.gapXRatio) * self.borderWidth) / (self.cols))
        cellHeight = int(((1 - self.gapYRatio) * self.borderHeight) / (self.rows))

        curTop = self.borderTop
        for r in range(self.rows):
            curLeft = self.borderLeft
            for c in range(self.cols):
                curRight = curLeft + cellWidth
                curBottom = curTop + cellHeight
                mid_x = (curLeft + curRight) // 2
                mid_y = (curTop + curBottom) // 2
                self.grid[r][c] = (mid_x, mid_y)

                # If Chosen Cell Coordinates is within this range
                if ((curLeft <= self.cellCoordinates[0] <= curRight) and 
                    (curTop <= self.cellCoordinates[1] <= curBottom)):
                    self.chosenCell = [c, r]

                curLeft += cellWidth + gapWidth
            curTop += cellHeight + gapHeight