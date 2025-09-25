from PIL import Image
import numpy as np
import math

image = Image.open('./checkers.png')
raster = image.load()

frames = []

max_frame = 100

def get_pixel(x,y):
    if (0 <= x < image.width and 0 <= y < image.height):
        return raster[int(x), int(y)]
    else:
        return (0, 0, 0)

def nearest_neighbor_2d(x, y):
    return get_pixel(x,y)


def linear_1d(one, two, p):
    return [(1-p)*a+p*b for a, b in zip(one, two)]

def cubic_1d(negative_one, zero, one, two, factor):
    return [
        1/6*(-A+3*B-3*C+D)*factor**3+ 
        1/2*(A-2*B+C)*factor**2+
        1/6*(-2*A-3*B+6*C-D)*factor+
        B
        for A, B, C, D in zip(negative_one, zero, one, two)]


def bilinear_2d(x, y):
    # if (x <= 0 or x >= image.width-1 or y <= 0 or y >= image.height-1):
    #     return nearest_neighbor_2d(x, y)

    A = get_pixel(int(x), int(y))
    B = get_pixel(int(x)+1, int(y))
    C = get_pixel(int(x), int(y)+1)
    D = get_pixel(int(x)+1, int(y)+1)

    x_factor = x - int(x)
    y_factor = y - int(y)

    top = linear_1d(A, B, x_factor)
    bottom = linear_1d(C, D, x_factor)
    middle = linear_1d(top, bottom, y_factor)

    return tuple([int(i) for i in middle])


for i in range(max_frame):
    frame = Image.new("RGB", (image.width, image.height))
    frameRaster = frame.load()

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

    inv_matrix = np.linalg.inv(shift_right @ rotation @ shift_left)

    for x in range(image.width):
        for y in range(image.height):

            vector = np.array([x, y, 1])

            coords = inv_matrix @ vector

            # if(0<=coords[0]<image.width and 0<=coords[1]<image.height):
            #     frameRaster[x,y] = raster[int(coords[0]), int(coords[1])]
            # else:
            #     frameRaster[x,y] = (0,0,0)
            # frameRaster[x, y] = nearest_neighbor_2d(coords[0], coords[1])
            frameRaster[x, y] = bilinear_2d(coords[0], coords[1])

    frames.append(frame)

frames[0].save(
    "animation.png",
    save_all=True,
    append_images=frames[1:],
    duration=100,
    loop=0
)
