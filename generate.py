from PIL import Image

image = Image.new("RGB", (32, 32))
raster = image.load()

for x in range(image.width):
    for y in range(image.height):
        
        raster[x,y] = (int(x/image.width*255), int(y/image.height*225), 128)
        
image.save('./smooth.png')

image = Image.new("RGB", (32, 32))
raster = image.load()

for x in range(image.width):
    for y in range(image.height):
        
        color = (255, 255, 255) if int(x/4)%2==int(y/4)%2 else (0, 0, 0)
        raster[x,y] = color
        
image.save('./checkers.png')

