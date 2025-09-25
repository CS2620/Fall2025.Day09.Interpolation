from PIL import Image
import numpy as np
import math

# Load an image
image = Image.open('./checkers.png')
raster = image.load()

# A place store store frames
frames = []

# The number of frames in our image
max_frame = 100

# Get a pixel from the original image, taking into account that our request might be out of bounds
def get_pixel(x,y):
    if (0 <= x < image.width and 0 <= y < image.height):
        return raster[int(x), int(y)]
    else:
        return (0, 0, 0)

# Do linear 1d interpolation
# The zip() function allows us to handle r, g, and b all at the same time
def linear_1d(zero, one, p):
    return [(1-p)*a+p*b for a, b in zip(zero, one)]

#Do cubic 1d interpolation
def cubic_1d(negative_one, zero, one, two, p):
    return [
        1/6*(-A+3*B-3*C+D)*p**3+ 
        1/2*(A-2*B+C)*p**2+
        1/6*(-2*A-3*B+6*C-D)*p+
        B
        for A, B, C, D in zip(negative_one, zero, one, two)]

# Do nearest neighbor interpolation in 2D
def nearest_neighbor_2d(x, y):
    return get_pixel(x,y)

# Do bilinear interpolation (in 2D)
def bilinear_2d(x, y):
    # Get the four pixels surrounding our request
    A = get_pixel(int(x)+0, int(y)+0)
    B = get_pixel(int(x)+1, int(y)+0)
    C = get_pixel(int(x)+0, int(y)+1)
    D = get_pixel(int(x)+1, int(y)+1)

    # The two factors we will use
    x_factor = x - int(x)
    y_factor = y - int(y)

    # Interpolate horizontally twice
    top = linear_1d(A, B, x_factor)
    bottom = linear_1d(C, D, x_factor)

    # Then interpolate vertically
    middle = linear_1d(top, bottom, y_factor)

    # Clamp the result to ints and cast as a tuple
    return tuple([int(i) for i in middle])

# Do bicubic interpolation in 2D
def bicubic_2d(px, py):
    # Since there are so many intermediate results, I store them in a list
    horizontalResults = []

    x_factor = px - int(px)
    y_factor = py - int(py)

    # Do all the horizontal interpolation
    for y in range(-1, 3):
        negativeOne = get_pixel(int(px)-1, int(py)+y)
        zero        = get_pixel(int(px)-0, int(py)+y)
        one         = get_pixel(int(px)+1, int(py)+y)
        two         = get_pixel(int(px)+2, int(py)+y)
        horizontalResults.append(cubic_1d(negativeOne, zero, one, two, x_factor))

    # Do the vertical interpolation
    verticalResult = cubic_1d(horizontalResults[0], horizontalResults[1], horizontalResults[2], horizontalResults[3], y_factor)

    # Clamp the result to ints and cast as a tuple
    return tuple([int(c) for c in verticalResult])

# Loop through all the frames in final animated image
for i in range(max_frame):
    # Generate a new frame
    frame = Image.new("RGB", (image.width, image.height))
    frameRaster = frame.load()

    # Generate the matrices we will use
    scaleMatrix = np.array([
        [1+i/max_frame, 0, 0],
        [0, 1+i/max_frame, 0],
        [0, 0, 1]
    ])

    shift_left = np.array([
        [1, 0, -image.width/2],
        [0, 1, -image.height/2],
        [0, 0, 1]
    ])

    shift_right = np.array([
        [1, 0, image.width/2],
        [0, 1, image.height/2],
        [0, 0, 1]
    ])
    
    rotation = np.array([
        [math.cos(i/max_frame*2*math.pi),-math.sin(i/max_frame*2*math.pi), 0],
        [math.sin(i/max_frame*2*math.pi),math.cos(i/max_frame*2*math.pi), 0],
        [0, 0, 1]
    ])

    # Invert the matrices because we pull instead of push
    inv_matrix = np.linalg.inv(shift_right @ rotation @ shift_left)

    # Loop over every pixel
    for x in range(image.width):
        for y in range(image.height):

            # Put the coordinates in a vector for the linear algebra part
            vector = np.array([x, y, 1])

            #Get the coords we are going to pull from
            coords = inv_matrix @ vector

            #Do the interpolation
            frameRaster[x, y] = bicubic_2d(coords[0], coords[1])

    # Add the finished frame to the list
    frames.append(frame)

# Save all the frames
frames[0].save(
    "animation.png",
    save_all=True,
    append_images=frames[1:],
    duration=100,
    loop=0
)
