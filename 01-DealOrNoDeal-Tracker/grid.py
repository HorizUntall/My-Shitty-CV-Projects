"""
Approach:
Instead, manually use rows and grids. 
With the points, the image will be cropped. 
It will then be easier to extract the number. 
This function will get the grid[r][c] that has the highest value (default approach)
Then, return the r, c

Note: For now use ratio. But the user may have to manually adjusts some value; Hence, 
allow the user to adjust the rows and grids. (still have to figure how to adjust)

Update: Fuck me. I tried pytesseract. Maybe paddleocr too. ughh. all this effort just for number detection.
To minimize my pain, I guess the user will now instead just click whatever cell they want to track. Whatever. It's version 1 anyway.
So, it's fine. BTW, I might have to delete hours worth of effort. 
Also, I'll have to update the name of this file. From NumbersDetector to idk, Grid?

"""

import cv2
from dataHandler import createData, getData

class Grid:

    def __init__(self, img_shape, windowName):
        
        self.imgHeight, self.imgWidth = img_shape[:2]
        self.windowName = windowName

        # JSON Data
        self.jsonData = getData()
        self.widthRatio = self.jsonData["widthRatio"]
        self.heightRatio = self.jsonData["heightRatio"]
        self.gapXRatio = self.jsonData["gapXRatio"]
        self.gapYRatio = self.jsonData["gapYRatio"]
        self.rows = self.jsonData["rows"]
        self.cols = self.jsonData["cols"]

        self.dragging = False
        self.active_side = None

        self.choosingCell = False
        self.grid = [[-1 for _ in range(self.cols)] for _ in range(self.rows)]
        self.cellCoordinates = None
        self.chosenCell = None
        self.is_done = False

        self.setBorderValues()
        # self.render()
        cv2.setMouseCallback(self.windowName, self.manage_mouse)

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
        cellWidth = int(((1 - self.gapXRatio) * self.borderWidth) / (self.cols))
        cellHeight = int(((1 - self.gapYRatio) * self.borderHeight) / (self.rows))

        curTop = self.borderTop
        isAdjustingCell = True
        for r in range(self.rows):
            curLeft = self.borderLeft
            for c in range(self.cols):
                if isAdjustingCell:
                    cv2.rectangle(display, (curLeft, curTop), (curLeft + cellWidth, curTop + cellHeight), (0, 223, 255), 2) # draw adjusting cell
                    isAdjustingCell = False
                else:
                    cv2.rectangle(display, (curLeft, curTop), (curLeft + cellWidth, curTop + cellHeight), (150, 0, 0), 2) # draw cell
                curLeft += cellWidth + gapWidth
            curTop += cellHeight + gapHeight

        # Prompts
        if not self.choosingCell:
            cv2.putText(display, "Adjust Borders (Purple). Adjust Cell size (Gold) Press T to select cell.", (40, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
        else:
            cv2.putText(display, "CLICK THE CELL YOU WANT TO TRACK", (40, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    def manage_mouse(self, event, x, y, flags, param):
        PIXEL_RANGE = 15

        if event == cv2.EVENT_LBUTTONDOWN:

            # If Selecting Cell
            if self.choosingCell:
                self.cellCoordinates = [x, y]
                self.saveChanges()
                self.getGrid()
                self.is_done = True # Signal complete loop cycle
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
                cellWidth = int(((1 - self.gapXRatio) * self.borderWidth) / self.cols)
                cellHeight = int(((1 - self.gapYRatio) * self.borderHeight) / self.rows)
                
                # If clicking near the vertical line that ends the first column
                if abs(x - (self.borderLeft + cellWidth)) < PIXEL_RANGE:
                    self.active_side = "gapX"
                    self.dragging = True
                
                # If clicking near the horizontal line that ends the first row
                elif abs(y - (self.borderTop + cellHeight)) < PIXEL_RANGE:
                    self.active_side = "gapY"
                    self.dragging = True

        elif event == cv2.EVENT_MOUSEMOVE:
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
                

        elif event == cv2.EVENT_LBUTTONUP:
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

if __name__ == '__main__':
    img = cv2.imread("vids/Numbers.png")
    nd = Grid(img)
    print(nd.chosenCell)