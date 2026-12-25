# 02_edges: Edges: where brightness changes fast. Same 5×5 step image as 01.

import os
import time
import cv2 as cv
import numpy as np
import matplotlib.pyplot as plt
import sys

DOG = os.path.join(os.path.dirname(__file__), "..", "resources", "images", "cute_dog.jpg")



def load(path):
    image = cv.imread(path)
    if image is None:
        raise FileNotFoundError(f"Image not found at path: {path}")
    # print(f"Image shape: {image.shape}")      # (rows=H, cols=W, channels)
    # print(f"Image data type: {image.dtype}")  # uint8: 0..255
    # show("Loaded Image", image)
    return image


def show(title, img):
    """Display with OpenCV (expects BGR or single-channel)."""
    cv.imshow(title, img)
    cv.waitKey(0)
    cv.destroyAllWindows()

def gray(image):
    gray_image = np.zeros(image.shape[:2], dtype=np.uint8)
    rows, cols = image.shape[:2]
    for i in range(rows):
        for j in range(cols):
            gray = 0.2989 * image[i, j][2] + 0.5870 * image[i, j][1] + 0.1140 * image[i, j][0]
            gray_image[i, j] = round(gray)
    return gray_image


# Cell 10: Wrap-up, with the formula you've been doing by hand
# Gradient: ∇f = (∂f/∂x, ∂f/∂y)
# Magnitude |∇f| = sqrt(gx² + gy²), direction θ = atan2(gy, gx)
# Sobel = derivative in one direction × smoothing in the other.
# Laplacian ∇²f = ∂²f/∂x² + ∂²f/∂y²: edges at zero-crossings.
# Canny = blur → gradient → thin (NMS) → link (hysteresis).

# Cell 9: Scale up to cute_dog.jpg
# - Grayscale float32. Your Sobel (use my_filter2d from 01) vs cv.Sobel: max diff should be ~0.
# - Show gx, gy, magnitude side by side. Flat background (gray ≈ 221) should be ~0 in all three.
# - cv.Canny(gray_uint8, low, high) with a few threshold pairs. Watch fur texture appear and disappear.
def edges_on_dog():
    pass

# Cell 8: Canny step 2: hysteresis thresholds
# low = 50, high = 100. A chain of magnitudes along a contour:
#   120  70  70  30  80
# - 120 ≥ high → strong edge, kept
# - 70, 70 are between low and high → kept ONLY because they connect to 120
# - 30 < low → dropped
# - 80 is between thresholds but its chain was cut at 30 → dropped
# Result: keep 120 70 70.
def hysteresis_1d(mag, low, high):
    pass

# Cell 7: Canny step 1: non-max suppression (1D)
# Gradient magnitude across an edge is a hill, not a line:
#   0  40  90  60  10
# Keep a pixel only if it's bigger than both neighbors along the gradient direction.
# Result: 0  0  90  0  0   → a 1-pixel-thin edge.
def nms_1d(mag):
    pass

# Cell 6: Laplacian: second derivative
# Laplacian kernel:
#   0  1  0
#   1 -4  1
#   0  1  0
# At (2, 2): up 10 + down 10 + left 10 + right 100 - 4×10 = 90
# At (2, 3): up 100 + down 100 + left 10 + right 100 - 4×100 = -90
# Row prediction: 0  0  90  -90  0
# The sign flips (zero-crossing) exactly between columns 2 and 3: that's where the edge is.
# Check: cv.Laplacian(I, cv.CV_32F, ksize=1).
def laplacian_by_hand(I):
    pass

# Cell 5: Why we blur before differentiating
# Noisy flat row: 10 12 9 11 10   (should be flat)
# Differences:     2 -3  2 -1         (noise looks like tiny edges)
# Derivatives amplify noise. Fix: Gaussian blur first, then differentiate.
# Sobel already does a little of this (the 1-2-1 part). That's "derivative of Gaussian".
# Try: add noise to I with a fixed seed, compare Sobel with and without a Gaussian blur first.
def noise_demo(I):
    pass

# Cell 4: Sobel y, magnitude and direction
# Sobel y is the same kernel turned on its side. On I every row is the same,
# so Sobel y = 0 everywhere. Predict it, then check with cv.Sobel(..., 0, 1).
# Magnitude = sqrt(gx² + gy²), direction = atan2(gy, gx).
#   On I at (2, 2): gx = 360, gy = 0 → magnitude 360, direction 0° (gradient points right, across the edge)
#   Toy pixel gx = 3, gy = 4  → magnitude 5, direction 53.13°
# The gradient points ACROSS the edge, from dark to bright, not along it.
def gradient_mag_dir(gx, gy):
    pass

# Cell 3: Sobel x by hand
# Sobel x kernel:
#   -1 0 1
#   -2 0 2
#   -1 0 1
# It's a central difference (left vs right) plus a 1-2-1 smoothing down the column.
# At pixel (2, 2): right column is 100, left column is 10, weights 1+2+1 = 4
#   (100 - 10) × 4 = 360
# Same for (2, 3). Columns 1 and 4 give 0.
# Predict the full row with reflect-101 borders: 0  0  360  360  0
# Check: cv.Sobel(I, cv.CV_32F, 1, 0, ksize=3) should give exactly that row.
def sobel_x_by_hand(I, kernel):
    img = build_image(I)
    k_width = kernel.shape[0]
    padded_img = np.pad(img, k_width//2, mode="reflect")    
    k_height = kernel.shape[1]
    H, W = img.shape[:2] #not a padded image
    
    output = np.zeros((H, W), dtype=np.float32)
    # W and H of the images from which we are extracting 3x3 windows 
    for i in range(0, W):
        for j in range(0, H): 
            window = padded_img[i: i+k_width, j:j+k_height]                              
            # since the output is the image not the window or kernel size - add the sum 
            # in the output location 
            output[i, j] = (window * kernel).sum() 
            
    print(output)        
    return output

# Cell 2: Derivative by hand along one row
# Row: 10 10 10 100 100
# Forward difference f(x+1) - f(x):        0   0   90   0
# Central difference (f(x+1) - f(x-1)) / 2 at columns 1, 2, 3:
#   col 1: (10 - 10) / 2  = 0
#   col 2: (100 - 10) / 2 = 45
#   col 3: (100 - 10) / 2 = 45
# Big number = edge. Flat region = 0. Use slicing, no loops.
def derivative_by_hand(I):
    img = build_image(I)
    shape = img.shape
    print (shape[1])    
    rows = shape[0]

    for index in range(0, rows):
        row = img[index]
        right = row[2:]
        left = row[:-2]    
        result = (right - left)/2
        
    return result

# Cell 1: Build the step image again
# Same I as 01_filtering: every row is 10 10 10 100 100. Make it float32 this time,
# because derivatives go negative and uint8 can't hold negatives.
def build_image(I):
    img = np.array(I).astype(np.float32)
    return img
    

def run_cell_1(I, g): 
    img = build_image(I)
    assert img.shape == (5, 5)
    assert img.dtype == np.float32
    assert (img[0] == [10, 10, 10, 100, 100]).all()
    assert (img == img[0]).all()        # every row is the same
    print("Cell 1 OK")

def run_cell_2(I, g):
    central = derivative_by_hand(I)    
    assert (central == [0, 0, 45, 45, 0]).all()
    print("Cell 2 OK")

def run_cell_3(I, g): 
    kernel = np.array([[-1, 0, 1],
                        [-2, 0, 2],
                        [-1, 0, 1]], dtype=np.float32)
    out = sobel_x_by_hand(I, kernel)
    img = build_image(I)
    out = sobel_x_by_hand(I, kernel)
    assert np.allclose(out, cv.Sobel(img, cv.CV_32F, 1, 0, ksize=3))
    print("Cell 3 matches OpenCV")

if __name__ == "__main__":
    I = [[10, 10, 10, 100, 100]] * 5
    g = gray(load(DOG))          # slow, so do it once and share it

    cells = {
        "1": run_cell_1,     
        "2": run_cell_2, 
        "3": run_cell_3,      
    }

    # cells = {
    #     "3": run_cell_1_to_3,
    #     "4": run_cell_4,
    #     "5": run_cell_5,
    #     "6": run_cell_6,
    #     "7": run_cell_7,
    #     "8": run_cell_8,
    #     "9": run_cell_9,
    # }

    chosen = sys.argv[1:] or cells.keys()   # nothing typed means run all
    for name in chosen:
        print(f"\n===== Cell {name} =====")
        cells[name](I, g)    
