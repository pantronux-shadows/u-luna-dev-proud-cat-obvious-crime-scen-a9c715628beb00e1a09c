import os
import sys
import zlib
import struct
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    os.makedirs('/output', exist_ok=True)
    OUT_PATH = '/output/entry.png'
except (PermissionError, OSError):
    os.makedirs('output', exist_ok=True)
    OUT_PATH = 'output/entry.png'

width, height = 1024, 1024
pixels = bytearray(width * height * 3)

def set_pixel(x, y, r, g, b):
    if 0 <= x < width and 0 <= y < height:
        idx = (y * width + x) * 3
        pixels[idx] = max(0, min(255, r))
        pixels[idx+1] = max(0, min(255, g))
        pixels[idx+2] = max(0, min(255, b))

def draw_rect(x0, y0, x1, y1, r, g, b):
    x0, x1 = max(0, min(width, int(x0))), max(0, min(width, int(x1)))
    y0, y1 = max(0, min(height, int(y0))), max(0, min(height, int(y1)))
    for y in range(y0, y1):
        row_idx = y * width * 3
        for x in range(x0, x1):
            idx = row_idx + x * 3
            pixels[idx] = r
            pixels[idx+1] = g
            pixels[idx+2] = b

def draw_circle(cx, cy, radius, r, g, b):
    x0 = max(0, int(cx - radius))
    x1 = min(width, int(cx + radius + 1))
    y0 = max(0, int(cy - radius))
    y1 = min(height, int(cy + radius + 1))
    r2 = radius * radius
    for y in range(y0, y1):
        dy = y - cy
        dy2 = dy * dy
        row_idx = y * width * 3
        for x in range(x0, x1):
            dx = x - cx
            if dx*dx + dy2 <= r2:
                idx = row_idx + x * 3
                pixels[idx] = r
                pixels[idx+1] = g
                pixels[idx+2] = b

# 1. Background: Wall (warm cream) and Floor (wood brown)
draw_rect(0, 0, width, 700, 240, 235, 220)
draw_rect(0, 700, width, height, 160, 110, 70)

# Baseboard trim
draw_rect(0, 680, width, 700, 200, 190, 175)

# 2. Overturned Flowerpot & Spilled Soil (Left side: x: 150 - 450, y: 600 - 850)
# Soil spill dark patch on floor
for y in range(710, 850):
    for x in range(200, 500):
        # ellipse shape for soil spill
        dx = (x - 350) / 120.0
        dy = (y - 780) / 45.0
        if dx*dx + dy*dy <= 1.0:
            # add some noise/variation
            set_pixel(x, y, 70, 50, 35)

# Flowerpot (terracotta orange-brown, tilted over)
pot_color = (200, 100, 60)
# Draw pot base and rim lying sideways
for y in range(730, 800):
    for x in range(220, 320):
        # tilted cylinder approximation
        if 220 <= x <= 320 and 730 <= y <= 800:
            set_pixel(x, y, 200, 100, 60)

# Pot rim
draw_rect(210, 725, 230, 805, 220, 115, 70)

# Scattered green leaves / broken stem
for i in range(5):
    draw_circle(380 + i*25, 770 + (i%2)*15, 12, 50, 140, 60)

# 3. Proud, Smug Cat (Right/Center: x: 500 - 850, y: 350 - 850)
# Cat body (plump, sitting upright proudly, ginger/orange coat: (230, 140, 70))
# Body main block / oval
for y in range(500, 800):
    for x in range(520, 780):
        dx = (x - 650) / 115.0
        dy = (y - 660) / 150.0
        if dx*dx + dy*dy <= 1.0:
            set_pixel(x, y, 235, 145, 75)

# White chest patch
for y in range(550, 720):
    for x in range(600, 700):
        dx = (x - 650) / 50.0
        dy = (y - 635) / 80.0
        if dx*dx + dy*dy <= 1.0:
            set_pixel(x, y, 250, 245, 240)

# Cat head (round, sitting proudly on top)
head_cx, head_cy = 650, 450
head_r = 110
draw_circle(head_cx, head_cy, head_r, 235, 145, 75)

# Ears (triangles on top of head)
# Left ear
for y in range(300, 380):
    for x in range(560, 630):
        if x >= 560 and y >= 300:
            # simple triangle check
            if (y - 300) >= 0 and (x - 560) <= (380 - y) * 0.9:
                set_pixel(x, y, 215, 125, 60)

# Right ear
for y in range(300, 380):
    for x in range(670, 740):
        if x <= 740 and y >= 300:
            if (y - 300) >= 0 and (x - 670) >= (y - 300) * 0.9:
                set_pixel(x, y, 215, 125, 60)

# Smug closed eyes (serene curved lines / arcs)
for x in range(605, 635):
    y = 430 + int(4 * math.sin((x - 605) / 30.0 * 3.14159))
    draw_circle(x, y, 4, 40, 30, 20)

for x in range(665, 695):
    y = 430 + int(4 * math.sin((x - 665) / 30.0 * 3.14159))
    draw_circle(x, y, 4, 40, 30, 20)

# Cute pink nose
draw_circle(650, 460, 7, 240, 150, 160)

# Smug little cat smile / mouth
for x in range(640, 661):
    y = 472 + int(3 * ((x - 650)/10.0)**2)
    set_pixel(x, y, 40, 30, 20)

# Tail curled neatly around paws at the bottom
for y in range(760, 790):
    for x in range(680, 800):
        dx = (x - 740) / 50.0
        dy = (y - 775) / 15.0
        if dx*dx + dy*dy <= 1.0:
            set_pixel(x, y, 220, 130, 65)

# Save PNG via pure Python
def save_png(filename, width, height, pixels):
    # PNG signature
    png = bytearray(b'\x89PNG\r\n\x1a\n')
    
    # IHDR chunk
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr_chunk = bytearray(struct.pack('>I', len(ihdr_data))) + b'IHDR' + ihdr_data
    ihdr_chunk += struct.pack('>I', zlib.crc32(ihdr_chunk[4:]))
    png.extend(ihdr_chunk)
    
    # IDAT chunk: filter byte (0) + scanline for each row
    raw_data = bytearray()
    row_size = width * 3
    for y in range(height):
        raw_data.append(0) # filter type 0: None
        start_idx = y * row_size
        raw_data.extend(pixels[start_idx:start_idx + row_size])
        
    compressed = zlib.compress(raw_data, 9)
    idat_chunk = bytearray(struct.pack('>I', len(compressed))) + b'IDAT' + compressed
    idat_chunk += struct.pack('>I', zlib.crc32(idat_chunk[4:]))
    png.extend(idat_chunk)
    
    # IEND chunk
    iend_chunk = bytearray(struct.pack('>I', 0)) + b'IEND'
    iend_chunk += struct.pack('>I', zlib.crc32(iend_chunk[4:]))
    png.extend(iend_chunk)
    
    with open(filename, 'wb') as f:
        f.write(png)

save_png(OUT_PATH, width, height, pixels)
print("Successfully generated", OUT_PATH)
