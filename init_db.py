import sqlite3
import os
import hashlib
import urllib.request
import ssl
import io
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
import json

DB_PATH = os.path.join(os.path.dirname(__file__), 'ecommerce.db')
IMG_DIR = os.path.join(os.path.dirname(__file__), 'static', 'img', 'products')
os.makedirs(IMG_DIR, exist_ok=True)

# ─── Category Color Palettes ─────────────────────────────────
PALETTES = {
    1: {  # Electronics - Deep blues/indigos
        'bgs': [(15, 23, 42), (30, 41, 59), (30, 58, 138), (49, 46, 129), (67, 56, 202)],
        'accent': (129, 140, 248),
        'icon': (199, 210, 254),
        'label': 'ELECTRONICS',
    },
    2: {  # Clothing - Rose/Pink tones
        'bgs': [(136, 19, 55), (159, 18, 57), (190, 18, 60), (225, 29, 72), (244, 63, 94)],
        'accent': (251, 113, 133),
        'icon': (254, 205, 211),
        'label': 'CLOTHING',
    },
    3: {  # Books - Warm amber/brown
        'bgs': [(120, 53, 15), (146, 64, 14), (180, 83, 9), (217, 119, 6), (245, 158, 11)],
        'accent': (251, 191, 36),
        'icon': (254, 243, 199),
        'label': 'BOOKS',
    },
    4: {  # Home & Garden - Greens/teals
        'bgs': [(6, 78, 59), (4, 120, 87), (5, 150, 105), (16, 185, 129), (52, 211, 153)],
        'accent': (110, 231, 183),
        'icon': (209, 250, 229),
        'label': 'HOME & GARDEN',
    },
    5: {  # Sports - Orange/Red energy
        'bgs': [(154, 52, 18), (194, 65, 12), (234, 88, 12), (249, 115, 22), (251, 146, 60)],
        'accent': (253, 186, 116),
        'icon': (255, 237, 213),
        'label': 'SPORTS',
    },
    6: {  # Beauty - Purple/violet
        'bgs': [(88, 28, 135), (107, 33, 168), (126, 34, 206), (147, 51, 234), (168, 85, 247)],
        'accent': (216, 180, 254),
        'icon': (243, 232, 255),
        'label': 'BEAUTY',
    },
}

# ─── Icon Drawing Functions ───────────────────────────────────
def rounded_rect(draw, bbox, r, **kwargs):
    x1, y1, x2, y2 = bbox
    fill = kwargs.get('fill')
    outline = kwargs.get('outline')
    width = kwargs.get('width', 1)
    if fill:
        draw.rectangle([x1+r, y1, x2-r, y2], fill=fill)
        draw.rectangle([x1, y1+r, x2, y2-r], fill=fill)
        draw.pieslice([x1, y1, x1+2*r, y1+2*r], 180, 270, fill=fill)
        draw.pieslice([x2-2*r, y1, x2, y1+2*r], 270, 360, fill=fill)
        draw.pieslice([x1, y2-2*r, x1+2*r, y2], 90, 180, fill=fill)
        draw.pieslice([x2-2*r, y2-2*r, x2, y2], 0, 90, fill=fill)
    if outline:
        draw.arc([x1, y1, x1+2*r, y1+2*r], 180, 270, fill=outline, width=width)
        draw.arc([x2-2*r, y1, x2, y1+2*r], 270, 360, fill=outline, width=width)
        draw.arc([x1, y2-2*r, x1+2*r, y2], 90, 180, fill=outline, width=width)
        draw.arc([x2-2*r, y2-2*r, x2, y2], 0, 90, fill=outline, width=width)
        draw.line([x1+r, y1, x2-r, y1], fill=outline, width=width)
        draw.line([x1+r, y2, x2-r, y2], fill=outline, width=width)
        draw.line([x1, y1+r, x1, y2-r], fill=outline, width=width)
        draw.line([x2, y1+r, x2, y2-r], fill=outline, width=width)


def draw_product_icon(draw, icon_type, cx, cy, s, color):
    """Draw a recognizable product icon. s = icon size."""
    w = max(2, s // 15)  # line width
    if icon_type == 'headphones':
        draw.arc([cx-s//2, cy-s//3, cx+s//2, cy+s//6], 180, 0, fill=color, width=w)
        for dx in [-1, 1]:
            draw.rounded_rectangle([cx+dx*s//2-s//8, cy-s//10, cx+dx*s//2+s//8, cy+s//5], radius=s//16, fill=color)
    elif icon_type == 'phone':
        rounded_rect(draw, [cx-s//7, cy-s//2, cx+s//7, cy+s//2], s//10, outline=color, width=w)
        draw.line([cx-s//10, cy-s//3, cx+s//10, cy-s//3], fill=color, width=max(1,w//2))
        draw.rounded_rectangle([cx-s//12, cy+s//5, cx+s//12, cy+s//3], radius=s//20, outline=color, width=max(1,w//2))
    elif icon_type == 'laptop':
        rounded_rect(draw, [cx-s//2, cy-s//3, cx+s//2, cy+s//10], s//12, outline=color, width=w)
        draw.polygon([(cx-s//2-s//10, cy+s//10), (cx+s//2+s//10, cy+s//10), (cx+s//2+s//14, cy+s//4), (cx-s//2-s//14, cy+s//4)], outline=color, width=w)
    elif icon_type == 'tv':
        rounded_rect(draw, [cx-s//2, cy-s//3, cx+s//2, cy+s//8], s//12, outline=color, width=w)
        draw.line([cx-s//4, cy+s//5, cx+s//4, cy+s//5], fill=color, width=w)
        draw.line([cx, cy+s//8, cx, cy+s//5], fill=color, width=w)
    elif icon_type == 'charger':
        rounded_rect(draw, [cx-s//5, cy-s//8, cx+s//5, cy+s//8], s//10, outline=color, width=w)
        draw.line([cx, cy-s//8, cx, cy-s//4], fill=color, width=w)
        draw.line([cx-s//10, cy-s//4, cx+s//10, cy-s//4], fill=color, width=w)
    elif icon_type == 'keyboard':
        rounded_rect(draw, [cx-s//2, cy-s//8, cx+s//2, cy+s//8], s//12, outline=color, width=w)
        for r in range(3):
            for c in range(7):
                x = cx - s//3 + c * s//7
                y = cy - s//12 + r * s//10
                draw.rounded_rectangle([x, y, x+s//10, y+s//10], radius=2, fill=color)
    elif icon_type == 'mouse':
        draw.ellipse([cx-s//5, cy-s//3, cx+s//5, cy+s//3], outline=color, width=w)
        draw.line([cx, cy-s//3, cx, cy-s//10], fill=color, width=max(1,w//2))
        draw.rounded_rectangle([cx-s//14, cy-s//3, cx+s//14, cy-s//5], radius=s//20, outline=color, width=max(1,w//2))
    elif icon_type == 'speaker':
        rounded_rect(draw, [cx-s//6, cy-s//4, cx+s//6, cy+s//4], s//8, outline=color, width=w)
        draw.ellipse([cx-s//10, cy-s//8, cx+s//10, cy+s//10], outline=color, width=max(1,w//2))
        draw.ellipse([cx-s//16, cy-s//14, cx+s//16, cy+s//14], outline=color, width=max(1,w//2))
    elif icon_type == 'watch':
        draw.ellipse([cx-s//4, cy-s//6, cx+s//4, cy+s//6], outline=color, width=w)
        draw.line([cx, cy-s//6, cx, cy-s//4], fill=color, width=w)
        draw.line([cx, cy+s//6, cx, cy+s//4], fill=color, width=w)
        draw.line([cx, cy-s//8, cx+s//10, cy], fill=color, width=max(1,w//2))
    elif icon_type == 'earbuds':
        for dx in [-1, 1]:
            draw.ellipse([cx+dx*s//4-s//10, cy-s//8, cx+dx*s//4+s//10, cy+s//8], fill=color)
            draw.arc([cx+dx*s//4-s//10, cy-s//3, cx+dx*s//4+s//10, cy+s//10], 0 if dx==-1 else 0, 180, fill=color, width=max(1,w//2))
    elif icon_type == 'camera':
        rounded_rect(draw, [cx-s//4, cy-s//6, cx+s//4, cy+s//6], s//12, outline=color, width=w)
        draw.ellipse([cx-s//10, cy-s//10, cx+s//10, cy+s//10], outline=color, width=w)
        draw.ellipse([cx-s//16, cy-s//16, cx+s//16, cy+s//16], outline=color, width=max(1,w//2))
        draw.rounded_rectangle([cx-s//4, cy-s//8, cx-s//6, cy], radius=2, outline=color, width=max(1,w//2))
    elif icon_type == 'drone':
        draw.ellipse([cx-s//8, cy-s//8, cx+s//8, cy+s//8], fill=color)
        draw.line([cx-s//3, cy-s//10, cx-s//5, cy], fill=color, width=w)
        draw.line([cx+s//3, cy-s//10, cx+s//5, cy], fill=color, width=w)
        draw.line([cx, cy-s//10, cx, cy-s//4], fill=color, width=w)
        for dx in [-1, 1]:
            draw.ellipse([cx+dx*s//3-s//10, cy-s//6, cx+dx*s//3+s//10, cy+s//6], outline=color, width=max(1,w//2))
    elif icon_type == 'hub':
        rounded_rect(draw, [cx-s//4, cy-s//8, cx+s//4, cy+s//8], s//10, outline=color, width=w)
        for i in range(4):
            x = cx - s//8 + i * s//12
            draw.rounded_rectangle([x-s//24, cy-s//14, x+s//24, cy+s//14], radius=2, fill=color)
    elif icon_type == 'home_appliance':
        draw.polygon([(cx, cy-s//3), (cx-s//3, cy-s//4), (cx-s//3, cy+s//4), (cx+s//3, cy+s//4), (cx+s//3, cy-s//4)], outline=color, width=w)
        draw.rounded_rectangle([cx-s//8, cy, cx+s//8, cy+s//4], radius=s//16, outline=color, width=w)
    elif icon_type == 'tablet':
        rounded_rect(draw, [cx-s//4, cy-s//3, cx+s//4, cy+s//3], s//10, outline=color, width=w)
        draw.ellipse([cx-s//20, cy+s//5-s//20, cx+s//20, cy+s//5+s//20], fill=color)
    elif icon_type == 'monitor':
        rounded_rect(draw, [cx-s//3, cy-s//3, cx+s//3, cy+s//8], s//12, outline=color, width=w)
        draw.line([cx-s//6, cy+s//4, cx+s//6, cy+s//4], fill=color, width=w)
        draw.line([cx, cy+s//8, cx, cy+s//4], fill=color, width=w)
    elif icon_type == 'printer':
        rounded_rect(draw, [cx-s//3, cy-s//6, cx+s//3, cy+s//4], s//10, outline=color, width=w)
        draw.rounded_rectangle([cx-s//4, cy-s//4, cx+s//4, cy-s//6], radius=s//12, outline=color, width=w)
        draw.line([cx-s//6, cy+s//8, cx+s//6, cy+s//8], fill=color, width=max(1,w//2))
    elif icon_type == 'router':
        rounded_rect(draw, [cx-s//3, cy-s//8, cx+s//3, cy+s//8], s//10, outline=color, width=w)
        for i in range(3):
            x = cx - s//6 + i * s//8
            draw.line([x, cy-s//8, x, cy-s//4], fill=color, width=max(1,w//2))
            draw.ellipse([x-s//20, cy-s//4-s//20, x+s//20, cy-s//4+s//20], fill=color)
    elif icon_type == 'usb_drive':
        rounded_rect(draw, [cx-s//5, cy-s//6, cx+s//5, cy+s//4], s//10, outline=color, width=w)
        rounded_rect(draw, [cx-s//8, cy-s//4, cx+s//8, cy-s//6], s//16, outline=color, width=w)
    elif icon_type == 'powerbank':
        rounded_rect(draw, [cx-s//5, cy-s//4, cx+s//5, cy+s//4], s//10, outline=color, width=w)
        draw.line([cx-s//8, cy-s//6, cx+s//8, cy-s//6], fill=color, width=max(1,w//2))
        draw.rounded_rectangle([cx-s//12, cy-s//4, cx+s//12, cy-s//6], radius=s//20, outline=color, width=max(1,w//2))
    elif icon_type == 'webcam':
        draw.ellipse([cx-s//5, cy-s//6, cx+s//5, cy+s//6], outline=color, width=w)
        draw.ellipse([cx-s//10, cy-s//10, cx+s//10, cy+s//10], outline=color, width=w)
        draw.rounded_rectangle([cx-s//8, cy+s//6, cx+s//8, cy+s//4], radius=s//16, fill=color)
    elif icon_type == 'microphone':
        draw.ellipse([cx-s//8, cy-s//4, cx+s//8, cy+s//8], outline=color, width=w)
        draw.arc([cx-s//6, cy-s//3, cx+s//6, cy+s//4], 0, 180, fill=color, width=w)
        draw.line([cx, cy+s//8, cx, cy+s//4], fill=color, width=w)
        draw.line([cx-s//6, cy+s//4, cx+s//6, cy+s//4], fill=color, width=w)
    elif icon_type == 'cable':
        draw.arc([cx-s//4, cy-s//4, cx+s//4, cy+s//4], 30, 330, fill=color, width=w)
        draw.rounded_rectangle([cx-s//10, cy-s//4-s//10, cx+s//10, cy-s//4+s//10], radius=s//20, fill=color)
        draw.rounded_rectangle([cx+s//4-s//10, cy-s//10, cx+s//4+s//10, cy+s//10], radius=s//20, fill=color)
    elif icon_type == 'gamepad':
        rounded_rect(draw, [cx-s//3, cy-s//5, cx+s//3, cy+s//5], s//8, outline=color, width=w)
        draw.ellipse([cx-s//5, cy+s//20, cx-s//5+s//10, cy+s//5], fill=color)
        for dx, dy in [(1,0),(0,1),(0,-1)]:
            draw.rounded_rectangle([cx+s//8+dx*s//16-s//30, cy+s//8+dy*s//16-s//30, cx+s//8+dx*s//16+s//30, cy+s//8+dy*s//16+s//30], radius=2, fill=color)
    elif icon_type == 'smartplug':
        rounded_rect(draw, [cx-s//6, cy-s//6, cx+s//6, cy+s//6], s//8, outline=color, width=w)
        draw.line([cx, cy-s//6, cx, cy-s//4], fill=color, width=w)
        for i in range(2):
            draw.rounded_rectangle([cx-s//10+i*s//8, cy-s//4, cx-s//10+i*s//8+s//12, cy-s//6], radius=2, fill=color)
    elif icon_type == 'tshirt':
        draw.polygon([(cx, cy-s//3), (cx-s//5, cy-s//3), (cx-s//3, cy-s//6), (cx-s//4, cy), (cx-s//5, cy+s//3), (cx+s//5, cy+s//3), (cx+s//4, cy), (cx+s//3, cy-s//6), (cx+s//5, cy-s//3)], outline=color, width=w)
    elif icon_type == 'jacket':
        draw.polygon([(cx, cy-s//3), (cx-s//5, cy-s//3), (cx-s//3, cy-s//6), (cx-s//4, cy+s//3), (cx+s//4, cy+s//3), (cx+s//3, cy-s//6), (cx+s//5, cy-s//3)], outline=color, width=w)
        draw.line([cx, cy-s//3, cx, cy+s//3], fill=color, width=max(1,w//2))
    elif icon_type == 'pants':
        rounded_rect(draw, [cx-s//5, cy-s//3, cx+s//5, cy+s//10], s//10, outline=color, width=w)
        draw.rounded_rectangle([cx-s//5, cy+s//10, cx-s//10, cy+s//3], s//10, outline=color, width=w)
        draw.rounded_rectangle([cx+s//10, cy+s//10, cx+s//5, cy+s//3], s//10, outline=color, width=w)
    elif icon_type == 'dress':
        draw.polygon([(cx, cy-s//3), (cx-s//4, cy-s//3), (cx-s//3, cy-s//6), (cx-s//2, cy+s//3), (cx+s//2, cy+s//3), (cx+s//3, cy-s//6), (cx+s//4, cy-s//3)], outline=color, width=w)
    elif icon_type == 'hoodie':
        draw.polygon([(cx, cy-s//3), (cx-s//5, cy-s//3), (cx-s//3, cy-s//6), (cx-s//4, cy+s//3), (cx+s//4, cy+s//3), (cx+s//3, cy-s//6), (cx+s//5, cy-s//3)], outline=color, width=w)
        draw.arc([cx-s//4, cy-s//3, cx-s//8, cy-s//6], 180, 270, fill=color, width=max(1,w//2))
        draw.arc([cx+s//8, cy-s//3, cx+s//4, cy-s//6], 270, 360, fill=color, width=max(1,w//2))
    elif icon_type == 'sweater':
        rounded_rect(draw, [cx-s//4, cy-s//3, cx+s//4, cy+s//3], s//10, outline=color, width=w)
        for i in range(3):
            y = cy - s//6 + i * s//8
            draw.line([cx-s//6, y, cx+s//6, y], fill=color, width=max(1,w//3))
    elif icon_type == 'sneakers':
        draw.ellipse([cx-s//4, cy-s//8, cx+s//4, cy+s//8], outline=color, width=w)
        draw.line([cx-s//5, cy-s//10, cx+s//5, cy-s//10], fill=color, width=w)
        draw.line([cx-s//8, cy+s//8, cx-s//6, cy+s//5], fill=color, width=max(1,w//2))
        draw.line([cx+s//8, cy+s//8, cx+s//6, cy+s//5], fill=color, width=max(1,w//2))
    elif icon_type == 'boots':
        rounded_rect(draw, [cx-s//5, cy-s//3, cx+s//5, cy+s//6], s//10, outline=color, width=w)
        draw.line([cx-s//5, cy+s//6, cx-s//5, cy+s//3], fill=color, width=w)
        draw.line([cx+s//5, cy+s//6, cx+s//5, cy+s//3], fill=color, width=w)
        draw.line([cx-s//5, cy+s//3, cx+s//5, cy+s//3], fill=color, width=w)
    elif icon_type == 'heels':
        draw.polygon([(cx-s//6, cy-s//3), (cx+s//6, cy-s//3), (cx+s//4, cy+s//6), (cx-s//4, cy+s//6)], outline=color, width=w)
        draw.line([cx+s//8, cy+s//6, cx+s//6, cy+s//3], fill=color, width=w)
    elif icon_type == 'hat':
        draw.arc([cx-s//4, cy-s//6, cx+s//4, cy+s//6], 180, 0, fill=color, width=w)
        draw.line([cx-s//3, cy, cx+s//3, cy], fill=color, width=w)
    elif icon_type == 'scarf':
        draw.polygon([(cx-s//6, cy-s//3), (cx+s//6, cy-s//3), (cx+s//8, cy+s//3), (cx-s//8, cy+s//3)], outline=color, width=w)
        draw.line([cx-s//8, cy+s//3, cx-s//10, cy+s//4], fill=color, width=max(1,w//2))
        draw.line([cx+s//8, cy+s//3, cx+s//10, cy+s//4], fill=color, width=max(1,w//2))
    elif icon_type == 'belt':
        rounded_rect(draw, [cx-s//3, cy-s//10, cx+s//3, cy+s//10], s//20, outline=color, width=w)
        rounded_rect(draw, [cx-s//10, cy-s//6, cx+s//10, cy+s//6], s//10, outline=color, width=w)
    elif icon_type == 'shorts':
        draw.polygon([(cx-s//4, cy-s//3), (cx+s//4, cy-s//3), (cx+s//5, cy+s//6), (cx-s//5, cy+s//6)], outline=color, width=w)
        draw.line([cx, cy-s//3, cx, cy+s//6], fill=color, width=max(1,w//2))
    elif icon_type == 'socks':
        draw.polygon([(cx-s//8, cy-s//3), (cx+s//8, cy-s//3), (cx+s//6, cy+s//6), (cx-s//6, cy+s//6)], outline=color, width=w)
        draw.arc([cx-s//8, cy-s//3, cx+s//8, cy-s//6], 180, 0, fill=color, width=w)
    elif icon_type == 'leggings':
        draw.polygon([(cx, cy-s//3), (cx-s//6, cy-s//3), (cx-s//5, cy), (cx-s//4, cy+s//3), (cx-s//10, cy+s//3), (cx-s//8, cy), (cx+s//8, cy), (cx+s//10, cy+s//3), (cx+s//4, cy+s//3), (cx+s//5, cy), (cx+s//6, cy-s//3)], outline=color, width=w)
    elif icon_type == 'coat':
        draw.polygon([(cx, cy-s//3), (cx-s//5, cy-s//3), (cx-s//3, cy-s//6), (cx-s//4, cy+s//3), (cx+s//4, cy+s//3), (cx+s//3, cy-s//6), (cx+s//5, cy-s//3)], outline=color, width=w)
        draw.line([cx, cy-s//3, cx, cy+s//3], fill=color, width=max(1,w//2))
        draw.rounded_rectangle([cx-s//6, cy-s//6, cx+s//6, cy+s//10], radius=s//16, outline=color, width=max(1,w//2))
    elif icon_type == 'polo':
        draw.polygon([(cx, cy-s//3), (cx-s//5, cy-s//3), (cx-s//3, cy-s//6), (cx-s//4, cy+s//3), (cx+s//4, cy+s//3), (cx+s//3, cy-s//6), (cx+s//5, cy-s//3)], outline=color, width=w)
        draw.arc([cx-s//8, cy-s//3, cx+s//8, cy-s//6], 180, 0, fill=color, width=max(1,w//2))
    elif icon_type == 'vest':
        draw.polygon([(cx-s//4, cy-s//3), (cx-s//6, cy-s//3), (cx-s//6, cy+s//3), (cx-s//4, cy+s//3)], outline=color, width=w)
        draw.polygon([(cx+s//4, cy-s//3), (cx+s//6, cy-s//3), (cx+s//6, cy+s//3), (cx+s//4, cy+s//3)], outline=color, width=w)
        draw.line([cx-s//6, cy-s//3, cx+s//6, cy-s//3], fill=color, width=w)
    elif icon_type == 'book':
        rounded_rect(draw, [cx-s//5, cy-s//3, cx+s//5, cy+s//3], s//12, outline=color, width=w)
        draw.line([cx-s//8, cy-s//5, cx+s//8, cy-s//5], fill=color, width=max(1,w//2))
        draw.line([cx-s//8, cy, cx+s//8, cy], fill=color, width=max(1,w//2))
        draw.line([cx-s//8, cy+s//6, cx+s//8, cy+s//6], fill=color, width=max(1,w//2))
    elif icon_type == 'book_code':
        rounded_rect(draw, [cx-s//5, cy-s//3, cx+s//5, cy+s//3], s//12, outline=color, width=w)
        try:
            font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", max(10, s//10))
        except:
            font_sm = ImageFont.load_default()
        draw.text((cx-s//8, cy-s//5), "</>", fill=color, font=font_sm)
    elif icon_type == 'book_set':
        for i in range(3):
            x = cx - s//8 + i * s//10
            rounded_rect(draw, [x, cy-s//3, x+s//8, cy+s//3], s//16, outline=color, width=max(1,w//2))
    elif icon_type == 'plant_pot':
        draw.polygon([(cx-s//8, cy-s//3), (cx+s//8, cy-s//3), (cx+s//6, cy-s//8), (cx-s//6, cy-s//8)], outline=color, width=w)
        rounded_rect(draw, [cx-s//6, cy-s//8, cx+s//6, cy+s//4], s//10, outline=color, width=w)
        draw.arc([cx-s//4, cy-s//2, cx+s//4, cy], 200, 340, fill=color, width=max(1,w//2))
    elif icon_type == 'lamp':
        draw.polygon([(cx, cy-s//3), (cx-s//6, cy-s//10), (cx+s//6, cy-s//10)], outline=color, width=w)
        draw.line([cx, cy-s//10, cx, cy+s//4], fill=color, width=w)
        draw.ellipse([cx-s//5, cy+s//4, cx+s//5, cy+s//3], outline=color, width=max(1,w//2))
    elif icon_type == 'candles':
        for i in range(3):
            x = cx - s//6 + i * s//6
            rounded_rect(draw, [x-s//14, cy-s//10, x+s//14, cy+s//4], s//20, outline=color, width=max(1,w//2))
            draw.line([x, cy-s//10, x, cy-s//6], fill=color, width=max(1,w//3))
            draw.ellipse([x-s//30, cy-s//6-s//20, x+s//30, cy-s//6], fill=color)
    elif icon_type == 'blanket':
        rounded_rect(draw, [cx-s//3, cy-s//4, cx+s//3, cy+s//4], s//12, outline=color, width=w)
        for i in range(5):
            y = cy - s//6 + i * s//8
            draw.line([cx-s//4, y, cx+s//4, y], fill=color, width=max(1,w//3))
    elif icon_type == 'wall_art':
        rounded_rect(draw, [cx-s//4, cy-s//4, cx+s//4, cy+s//4], s//12, outline=color, width=w)
        draw.polygon([(cx-s//8, cy+s//10), (cx, cy-s//10), (cx+s//8, cy+s//10)], outline=color, width=max(1,w//2))
        draw.ellipse([cx-s//12, cy-s//6-s//12, cx+s//12, cy-s//6+s//12], outline=color, width=max(1,w//2))
    elif icon_type == 'kitchen_org':
        rounded_rect(draw, [cx-s//4, cy-s//8, cx+s//4, cy+s//8], s//10, outline=color, width=w)
        for i in range(3):
            x = cx - s//8 + i * s//8
            draw.rounded_rectangle([x-s//24, cy-s//12, x+s//24, cy+s//12], radius=2, outline=color, width=max(1,w//3))
    elif icon_type == 'vacuum':
        draw.ellipse([cx-s//6, cy+s//10-s//6, cx+s//6, cy+s//10+s//6], outline=color, width=w)
        draw.line([cx, cy-s//8, cx, cy-s//4], fill=color, width=w)
        draw.line([cx, cy-s//4, cx+s//6, cy-s//6], fill=color, width=w)
    elif icon_type == 'air_purifier':
        rounded_rect(draw, [cx-s//6, cy-s//3, cx+s//6, cy+s//3], s//10, outline=color, width=w)
        draw.arc([cx-s//5, cy-s//5, cx+s//5, cy+s//5], 0, 360, fill=color, width=max(1,w//2))
        draw.arc([cx-s//8, cy-s//8, cx+s//8, cy+s//8], 0, 360, fill=color, width=max(1,w//2))
    elif icon_type == 'garden_tools':
        draw.line([cx-s//6, cy-s//3, cx-s//8, cy+s//3], fill=color, width=w)
        draw.line([cx+s//6, cy-s//3, cx+s//8, cy+s//3], fill=color, width=w)
        draw.line([cx-s//4, cy-s//8, cx+s//4, cy-s//8], fill=color, width=w)
    elif icon_type == 'coffee_maker':
        rounded_rect(draw, [cx-s//6, cy-s//6, cx+s//6, cy+s//4], s//10, outline=color, width=w)
        draw.arc([cx-s//10, cy-s//4, cx+s//10, cy-s//10], 180, 0, fill=color, width=max(1,w//2))
        draw.arc([cx+s//6, cy+s//10, cx+s//4, cy+s//5], 270, 90, fill=color, width=max(1,w//2))
    elif icon_type == 'pillow':
        draw.ellipse([cx-s//3, cy-s//5, cx+s//3, cy+s//5], outline=color, width=w)
        draw.line([cx-s//5, cy-s//10, cx+s//5, cy+s//10], fill=color, width=max(1,w//3))
        draw.line([cx+s//5, cy-s//10, cx-s//5, cy+s//10], fill=color, width=max(1,w//3))
    elif icon_type == 'curtain':
        for dx in [-1, 1]:
            draw.polygon([(cx+dx*s//6, cy-s//3), (cx+dx*s//4, cy-s//3), (cx+dx*s//5, cy+s//3), (cx+dx*s//8, cy+s//3)], outline=color, width=w)
        draw.line([cx-s//8, cy-s//3, cx-s//8, cy+s//3], fill=color, width=w)
    elif icon_type == 'mirror':
        draw.ellipse([cx-s//5, cy-s//4, cx+s//5, cy+s//4], outline=color, width=w)
        draw.rounded_rectangle([cx-s//6, cy+s//4, cx+s//6, cy+s//3], radius=s//16, fill=color)
    elif icon_type == 'rug':
        draw.ellipse([cx-s//3, cy-s//5, cx+s//3, cy+s//5], outline=color, width=w)
        draw.ellipse([cx-s//5, cy-s//6, cx+s//5, cy+s//6], outline=color, width=max(1,w//2))
        draw.ellipse([cx-s//10, cy-s//8, cx+s//10, cy+s//8], outline=color, width=max(1,w//3))
    elif icon_type == 'storage':
        rounded_rect(draw, [cx-s//4, cy-s//4, cx+s//4, cy+s//4], s//10, outline=color, width=w)
        draw.line([cx-s//4, cy-s//8, cx+s//4, cy-s//8], fill=color, width=max(1,w//2))
        draw.line([cx-s//4, cy+s//8, cx+s//4, cy+s//8], fill=color, width=max(1,w//2))
        draw.rounded_rectangle([cx-s//10, cy-s//4, cx+s//10, cy-s//8], radius=s//20, fill=color)
    elif icon_type == 'clock':
        draw.ellipse([cx-s//4, cy-s//4, cx+s//4, cy+s//4], outline=color, width=w)
        draw.line([cx, cy, cx, cy-s//6], fill=color, width=w)
        draw.line([cx, cy, cx+s//8, cy+s//10], fill=color, width=max(1,w//2))
    elif icon_type == 'vase':
        draw.arc([cx-s//6, cy-s//4, cx+s//6, cy+s//6], 0, 360, fill=color, width=w)
        draw.arc([cx-s//8, cy-s//3, cx+s//8, cy-s//6], 180, 0, fill=color, width=w)
    elif icon_type == 'towel':
        rounded_rect(draw, [cx-s//4, cy-s//3, cx+s//4, cy+s//3], s//12, outline=color, width=w)
        for i in range(4):
            y = cy - s//6 + i * s//8
            draw.line([cx-s//5, y, cx+s//5, y], fill=color, width=max(1,w//4))
    elif icon_type == 'yoga_mat':
        rounded_rect(draw, [cx-s//3, cy-s//8, cx+s//3, cy+s//8], s//8, outline=color, width=w)
        rounded_rect(draw, [cx-s//5, cy-s//12, cx+s//5, cy+s//12], s//10, outline=color, width=max(1,w//2))
    elif icon_type == 'resistance_bands':
        for i in range(3):
            r = s//4 - i * s//12
            draw.arc([cx-r, cy-r, cx+r, cy+r], 30, 330, fill=color, width=w)
    elif icon_type == 'water_bottle':
        rounded_rect(draw, [cx-s//8, cy-s//4, cx+s//8, cy+s//4], s//8, outline=color, width=w)
        rounded_rect(draw, [cx-s//10, cy-s//4-s//8, cx+s//10, cy-s//4], s//8, outline=color, width=w)
    elif icon_type == 'dumbbell':
        draw.line([cx-s//4, cy, cx+s//4, cy], fill=color, width=w+1)
        for dx in [-1, 1]:
            rounded_rect(draw, [cx+dx*s//4-s//10, cy-s//6, cx+dx*s//4+s//10, cy+s//6], s//12, fill=color)
    elif icon_type == 'kettlebell':
        draw.ellipse([cx-s//6, cy+s//10-s//6, cx+s//6, cy+s//10+s//6], outline=color, width=w)
        draw.arc([cx-s//8, cy-s//3, cx+s//8, cy-s//6], 180, 0, fill=color, width=w)
    elif icon_type == 'helmet':
        draw.arc([cx-s//4, cy-s//6, cx+s//4, cy+s//6], 180, 0, fill=color, width=w)
        draw.line([cx-s//4, cy, cx+s//4, cy], fill=color, width=w)
    elif icon_type == 'jump_rope':
        draw.ellipse([cx-s//4, cy-s//4, cx+s//4, cy+s//4], outline=color, width=w)
        draw.line([cx-s//4, cy, cx+s//4, cy], fill=color, width=w)
    elif icon_type == 'tennis_racket':
        draw.ellipse([cx-s//6, cy-s//4, cx+s//6, cy+s//8], outline=color, width=w)
        draw.line([cx, cy+s//8, cx, cy+s//4], fill=color, width=w)
    elif icon_type == 'soccer_ball':
        draw.ellipse([cx-s//4, cy-s//4, cx+s//4, cy+s//4], outline=color, width=w)
        draw.polygon([(cx, cy-s//8), (cx-s//10, cy-s//16), (cx-s//10, cy+s//10), (cx+s//10, cy+s//10), (cx+s//10, cy-s//16)], outline=color, width=max(1,w//2))
    elif icon_type == 'basketball':
        draw.ellipse([cx-s//4, cy-s//4, cx+s//4, cy+s//4], outline=color, width=w)
        draw.line([cx-s//4, cy, cx+s//4, cy], fill=color, width=max(1,w//2))
        draw.arc([cx-s//8, cy-s//4, cx+s//8, cy+s//4], 90, 270, fill=color, width=max(1,w//2))
    elif icon_type == 'tent':
        draw.polygon([(cx, cy-s//3), (cx-s//3, cy+s//3), (cx+s//3, cy+s//3)], outline=color, width=w)
        draw.line([cx, cy-s//3, cx, cy+s//3], fill=color, width=max(1,w//2))
    elif icon_type == 'backpack':
        rounded_rect(draw, [cx-s//5, cy-s//4, cx+s//5, cy+s//4], s//10, outline=color, width=w)
        draw.arc([cx-s//8, cy-s//4, cx+s//8, cy-s//8], 180, 0, fill=color, width=max(1,w//2))
        draw.rounded_rectangle([cx-s//10, cy-s//6, cx+s//10, cy+s//10], radius=s//16, outline=color, width=max(1,w//2))
    elif icon_type == 'swimming_goggles':
        for dx in [-1, 1]:
            draw.ellipse([cx+dx*s//6-s//10, cy-s//8, cx+dx*s//6+s//10, cy+s//8], outline=color, width=w)
        draw.line([cx-s//3, cy-s//10, cx+s//3, cy-s//10], fill=color, width=w)
    elif icon_type == 'boxing_gloves':
        for dx in [-1, 1]:
            draw.ellipse([cx+dx*s//5-s//8, cy-s//6, cx+dx*s//5+s//8, cy+s//6], outline=color, width=w)
            draw.arc([cx+dx*s//5-s//6, cy-s//4, cx+dx*s//5+s//6, cy+s//10], 0, 180, fill=color, width=max(1,w//2))
    elif icon_type == 'serum':
        rounded_rect(draw, [cx-s//10, cy-s//4, cx+s//10, cy+s//8], s//8, outline=color, width=w)
        draw.line([cx, cy+s//8, cx, cy+s//5], fill=color, width=max(1,w//2))
        draw.ellipse([cx-s//12, cy-s//6-s//10, cx+s//12, cy-s//6+s//10], fill=color)
    elif icon_type == 'cream_jar':
        rounded_rect(draw, [cx-s//6, cy-s//8, cx+s//6, cy+s//4], s//10, outline=color, width=w)
        rounded_rect(draw, [cx-s//8, cy-s//4, cx+s//8, cy-s//8], s//8, outline=color, width=w)
    elif icon_type == 'hair_tool':
        rounded_rect(draw, [cx-s//6, cy-s//6, cx+s//6, cy+s//4], s//10, outline=color, width=w)
        draw.arc([cx-s//8, cy-s//4, cx+s//8, cy], 180, 0, fill=color, width=w)
    elif icon_type == 'moisturizer':
        rounded_rect(draw, [cx-s//6, cy-s//8, cx+s//6, cy+s//4], s//10, outline=color, width=w)
        draw.line([cx, cy-s//8, cx, cy-s//4], fill=color, width=w)
        draw.line([cx-s//10, cy-s//4, cx+s//10, cy-s//4], fill=color, width=w)
    elif icon_type == 'makeup_brushes':
        rounded_rect(draw, [cx-s//8, cy-s//4, cx+s//8, cy+s//4], s//10, outline=color, width=w)
        for i in range(5):
            x = cx - s//10 + i * s//16
            draw.line([x, cy-s//4, x, cy-s//6], fill=color, width=max(1,w//3))
    elif icon_type == 'toothbrush':
        rounded_rect(draw, [cx-s//14, cy-s//4, cx+s//14, cy+s//4], s//8, outline=color, width=w)
        draw.line([cx, cy+s//4, cx, cy+s//3], fill=color, width=w)
    elif icon_type == 'perfume':
        rounded_rect(draw, [cx-s//10, cy-s//8, cx+s//10, cy+s//4], s//8, outline=color, width=w)
        draw.line([cx, cy-s//8, cx, cy-s//4], fill=color, width=w)
        draw.line([cx-s//10, cy-s//4, cx+s//10, cy-s//4], fill=color, width=w)
    elif icon_type == 'face_mask':
        rounded_rect(draw, [cx-s//5, cy-s//8, cx+s//5, cy+s//8], s//10, outline=color, width=w)
        draw.ellipse([cx-s//10, cy-s//6, cx+s//10, cy+s//6], outline=color, width=max(1,w//2))
    elif icon_type == 'nail_polish':
        rounded_rect(draw, [cx-s//14, cy-s//6, cx+s//14, cy+s//4], s//8, outline=color, width=w)
        draw.line([cx, cy-s//6, cx, cy-s//4], fill=color, width=w)
        draw.rounded_rectangle([cx-s//10, cy-s//4, cx+s//10, cy-s//6], radius=s//16, fill=color)
    elif icon_type == 'eye_shadow':
        rounded_rect(draw, [cx-s//5, cy-s//8, cx+s//5, cy+s//8], s//10, outline=color, width=w)
        for i in range(3):
            x = cx - s//8 + i * s//10
            draw.ellipse([x-s//24, cy-s//16, x+s//24, cy+s//16], fill=color)
    elif icon_type == 'lipstick':
        rounded_rect(draw, [cx-s//12, cy-s//6, cx+s//12, cy+s//4], s//8, outline=color, width=w)
        draw.polygon([(cx-s//10, cy-s//6), (cx+s//10, cy-s//6), (cx+s//14, cy-s//4), (cx-s//14, cy-s//4)], fill=color)
    elif icon_type == 'sunscreen':
        rounded_rect(draw, [cx-s//6, cy-s//8, cx+s//6, cy+s//4], s//10, outline=color, width=w)
        draw.line([cx-s//8, cy-s//4, cx+s//8, cy-s//4], fill=color, width=max(1,w//2))
        draw.line([cx-s//8, cy-s//6, cx+s//8, cy-s//6], fill=color, width=max(1,w//2))
    elif icon_type == 'shampoo':
        rounded_rect(draw, [cx-s//10, cy-s//6, cx+s//10, cy+s//4], s//8, outline=color, width=w)
        draw.line([cx, cy-s//6, cx, cy-s//4], fill=color, width=w)
    elif icon_type == 'body_lotion':
        draw_pump_bottle(draw, cx, cy, s, color, w)
    else:
        rounded_rect(draw, [cx-s//3, cy-s//3, cx+s//3, cy+s//3], s//10, outline=color, width=w)


def draw_pump_bottle(draw, cx, cy, s, color, w):
    rounded_rect(draw, [cx-s//8, cy-s//8, cx+s//8, cy+s//4], s//10, outline=color, width=w)
    draw.line([cx, cy-s//8, cx, cy-s//4], fill=color, width=w)
    draw.line([cx-s//10, cy-s//4, cx+s//10, cy-s//4], fill=color, width=w)


# ─── Real Product Images from Fake Store API ──────────────────
FAKE_STORE_PRODUCTS = None

def get_fake_store_products():
    """Fetch product data from Fake Store API."""
    global FAKE_STORE_PRODUCTS
    if FAKE_STORE_PRODUCTS is None:
        try:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            req = urllib.request.Request(
                'https://fakestoreapi.com/products',
                headers={'User-Agent': 'Mozilla/5.0'}
            )
            with urllib.request.urlopen(req, timeout=15, context=ctx) as response:
                FAKE_STORE_PRODUCTS = json.loads(response.read().decode())
                print(f"  Fetched {len(FAKE_STORE_PRODUCTS)} real product images from Fake Store API")
        except Exception as e:
            print(f"  Warning: Could not fetch Fake Store API: {e}")
            FAKE_STORE_PRODUCTS = []
    return FAKE_STORE_PRODUCTS


def download_real_image(url, product_id):
    """Download a real product image from URL and save locally."""
    path = os.path.join(IMG_DIR, f'product_{product_id}.jpg')
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20, context=ctx) as response:
            img_data = response.read()
        img = Image.open(io.BytesIO(img_data))
        img = img.convert('RGB')
        img = img.resize((600, 600), Image.LANCZOS)
        img.save(path, 'JPEG', quality=90)
        return path
    except Exception as e:
        print(f"  Warning: Could not download image for product {product_id}: {e}")
        return None


def generate_image(product_id, category_id, name, icon_type):
    """Generate a product image - uses real image if available."""
    # Try to get a real image first
    fake_products = get_fake_store_products()
    
    # Map product_id to fake store product index (cycles through 20 products)
    if fake_products:
        idx = (product_id - 1) % len(fake_products)
        fake_product = fake_products[idx]
        url = fake_product.get('image')
        if url:
            path = download_real_image(url, product_id)
            if path:
                print(f"  [{product_id:3d}] {name[:40]} -> REAL IMAGE")
                return path
    
    # Fall back to generated image
    size = 400
    img = Image.new('RGB', (size, size), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    pal = PALETTES.get(category_id, PALETTES[1])
    bg = pal['bgs'][product_id % len(pal['bgs'])]
    accent = pal['accent']
    icon_col = pal['icon']

    # Background gradient
    for y in range(size):
        t = y / size
        r = int(bg[0] * (1 - t * 0.3))
        g = int(bg[1] * (1 - t * 0.3))
        b = int(bg[2] * (1 - t * 0.3))
        draw.line([(0, y), (size, y)], fill=(max(0,r), max(0,g), max(0,b)))

    # Decorative shapes
    rng = random.Random(product_id * 37)
    overlay = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    for _ in range(4):
        x = rng.randint(-50, size)
        y = rng.randint(-50, size)
        r = rng.randint(60, 180)
        ov_draw.ellipse([x-r, y-r, x+r, y+r], fill=(*accent, 18))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    draw = ImageDraw.Draw(img)

    # Central icon frame
    m = 50
    rounded_rect(draw, [m, m, size-m, size-m], 24, outline=(*icon_col[:3],), width=2)

    # Product icon
    draw_product_icon(draw, icon_type, size//2, size//2 - 15, 140, icon_col)

    # Product name
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except:
        font = ImageFont.load_default()
        small_font = font

    short = name[:22]
    bbox = draw.textbbox((0, 0), short, font=font)
    tw = bbox[2] - bbox[0]
    if tw > size - 40:
        short = name[:18] + ".."
        bbox = draw.textbbox((0, 0), short, font=font)
        tw = bbox[2] - bbox[0]
    draw.text(((size - tw) // 2, size - 50), short, fill=icon_col, font=font)

    cat_label = pal['label']
    bbox = draw.textbbox((0, 0), cat_label, font=small_font)
    tw = bbox[2] - bbox[0]
    draw.text(((size - tw) // 2, size - 28), cat_label, fill=accent, font=small_font)

    path = os.path.join(IMG_DIR, f'product_{product_id}.jpg')
    img.save(path, 'JPEG', quality=88)
    return path


# ─── All 108 Products ──────────────────────────────────────────
PRODUCTS = [
    # Electronics (20 products)
    (1, 1, 'Wireless Bluetooth Headphones', 'headphones'),
    (2, 1, 'Smartphone X Pro', 'phone'),
    (3, 1, 'Ultra-Slim Laptop 15"', 'laptop'),
    (4, 1, '4K Ultra HD Smart TV 55"', 'tv'),
    (5, 1, 'Wireless Charging Pad', 'charger'),
    (6, 1, 'Mechanical Gaming Keyboard', 'keyboard'),
    (7, 1, 'Wireless Gaming Mouse', 'mouse'),
    (8, 1, 'Portable Bluetooth Speaker', 'speaker'),
    (9, 1, 'Smart Watch Series 5', 'watch'),
    (10, 1, 'Wireless Earbuds Pro', 'earbuds'),
    (11, 1, 'USB-C Hub 7-in-1', 'hub'),
    (12, 1, 'Drone Camera 4K', 'drone'),
    (13, 1, 'Action Camera Waterproof', 'camera'),
    (14, 1, 'Smart Home Hub', 'home_appliance'),
    (15, 1, 'Tablet Pro 11"', 'tablet'),
    (64, 1, '27" 4K Monitor IPS', 'monitor'),
    (65, 1, 'All-in-One Printer', 'printer'),
    (66, 1, 'WiFi Router AX6000', 'router'),
    (67, 1, '128GB USB Flash Drive', 'usb_drive'),
    (68, 1, '20000mAh Power Bank', 'powerbank'),
    (69, 1, 'HD Webcam 1080p', 'webcam'),
    (70, 1, 'Studio Condenser Microphone', 'microphone'),
    (71, 1, 'USB-C Cable 6ft Braided', 'cable'),
    (72, 1, 'Wireless Game Controller', 'gamepad'),
    (73, 1, 'Smart Plug Mini', 'smartplug'),

    # Clothing (20 products)
    (16, 2, 'Classic Denim Jacket', 'jacket'),
    (17, 2, 'Premium Cotton T-Shirt', 'tshirt'),
    (18, 2, 'Slim Fit Chinos', 'pants'),
    (19, 2, 'Wool Blend Sweater', 'sweater'),
    (20, 2, 'Running Sneakers', 'sneakers'),
    (21, 2, 'Leather Belt Classic', 'belt'),
    (22, 2, 'Summer Dress Floral', 'dress'),
    (23, 2, 'Hoodie Pullover', 'hoodie'),
    (24, 2, 'Formal Dress Shirt', 'polo'),
    (25, 2, 'Yoga Leggings', 'leggings'),
    (26, 2, 'Down Puffer Jacket', 'coat'),
    (27, 2, 'Canvas Sneakers', 'sneakers'),
    (74, 2, 'Ankle Boots Leather', 'boots'),
    (75, 2, 'High Heel Pumps', 'heels'),
    (76, 2, 'Wide Brim Sun Hat', 'hat'),
    (77, 2, 'Cashmere Scarf', 'scarf'),
    (78, 2, 'Athletic Shorts', 'shorts'),
    (79, 2, 'Cotton Crew Socks 6-Pack', 'socks'),
    (80, 2, 'Fleece Vest', 'vest'),
    (81, 2, 'Linen Blazer', 'jacket'),
    (82, 2, 'Polo Shirt Classic', 'polo'),
    (83, 2, 'Cargo Pants Relaxed', 'pants'),

    # Books (18 products)
    (28, 3, 'The Art of Programming', 'book_code'),
    (29, 3, 'Mindful Living Guide', 'book'),
    (30, 3, 'Science Fiction Anthology', 'book'),
    (31, 3, 'Financial Freedom Blueprint', 'book'),
    (32, 3, 'World Cuisine Cookbook', 'book'),
    (33, 3, 'History of the World', 'book'),
    (34, 3, 'Python Data Science Handbook', 'book_code'),
    (35, 3, 'Creative Writing Masterclass', 'book'),
    (36, 3, 'Photography Fundamentals', 'book'),
    (37, 3, 'Self-Improvement Collection', 'book_set'),
    (84, 3, 'Machine Learning A-Z', 'book_code'),
    (85, 3, 'JavaScript: The Good Parts', 'book_code'),
    (86, 3, 'Atomic Habits', 'book'),
    (87, 3, 'The Great Gatsby', 'book'),
    (88, 3, 'Becoming by Michelle Obama', 'book'),
    (89, 3, 'Sapiens: A Brief History', 'book'),
    (90, 3, 'Clean Code', 'book_code'),
    (91, 3, 'Deep Work', 'book'),
    (92, 3, 'The Lean Startup', 'book'),
    (93, 3, 'Thinking, Fast and Slow', 'book'),

    # Home & Garden (18 products)
    (38, 4, 'Ceramic Plant Pot Set', 'plant_pot'),
    (39, 4, 'LED Desk Lamp', 'lamp'),
    (40, 4, 'Scented Candle Collection', 'candles'),
    (41, 4, 'Throw Blanket Knit', 'blanket'),
    (42, 4, 'Wall Art Canvas Set', 'wall_art'),
    (43, 4, 'Kitchen Organizer Set', 'kitchen_org'),
    (44, 4, 'Robot Vacuum Cleaner', 'vacuum'),
    (45, 4, 'Air Purifier HEPA', 'air_purifier'),
    (46, 4, 'Garden Tool Set', 'garden_tools'),
    (47, 4, 'Smart Coffee Maker', 'coffee_maker'),
    (94, 4, 'Decorative Throw Pillow', 'pillow'),
    (95, 4, 'Blackout Curtain Pair', 'curtain'),
    (96, 4, 'Wall Mirror Round', 'mirror'),
    (97, 4, 'Area Rug Bohemian', 'rug'),
    (98, 4, 'Storage Basket Set', 'storage'),
    (99, 4, 'Wall Clock Modern', 'clock'),
    (100, 4, 'Ceramic Vase Set', 'vase'),
    (101, 4, 'Bath Towel Set Egyptian', 'towel'),
    (102, 4, 'Spice Rack Rotating', 'kitchen_org'),

    # Sports (18 products)
    (48, 5, 'Yoga Mat Premium', 'yoga_mat'),
    (49, 5, 'Resistance Bands Set', 'resistance_bands'),
    (50, 5, 'Stainless Steel Water Bottle', 'water_bottle'),
    (51, 5, 'Adjustable Dumbbells Set', 'dumbbell'),
    (52, 5, 'Cycling Helmet Pro', 'helmet'),
    (53, 5, 'Jump Rope Speed', 'jump_rope'),
    (54, 5, 'Tennis Racket Pro', 'tennis_racket'),
    (55, 5, 'Camping Tent 4-Person', 'tent'),
    (103, 5, 'Cast Iron Kettlebell 20kg', 'kettlebell'),
    (104, 5, 'Soccer Ball Official', 'soccer_ball'),
    (105, 5, 'Basketball Official Size', 'basketball'),
    (106, 5, 'Hiking Backpack 40L', 'backpack'),
    (107, 5, 'Swimming Goggles Pro', 'swimming_goggles'),
    (108, 5, 'Boxing Gloves 16oz', 'boxing_gloves'),
    (109, 5, 'Foam Roller Recovery', 'yoga_mat'),
    (110, 5, 'Pull-Up Bar Doorway', 'dumbbell'),
    (111, 5, 'Trekking Poles Carbon', 'tent'),
    (112, 5, 'Gym Gloves Training', 'shorts'),
    (113, 5, 'Balance Board Wobble', 'yoga_mat'),

    # Beauty (18 products)
    (56, 6, 'Vitamin C Serum', 'serum'),
    (57, 6, 'Retinol Night Cream', 'cream_jar'),
    (58, 6, 'Hair Styling Kit', 'hair_tool'),
    (59, 6, 'Organic Face Moisturizer', 'moisturizer'),
    (60, 6, 'Makeup Brush Set 15pc', 'makeup_brushes'),
    (61, 6, 'Electric Toothbrush', 'toothbrush'),
    (62, 6, 'Perfume Collection Set', 'perfume'),
    (63, 6, 'Sheet Masks Pack 10', 'face_mask'),
    (114, 6, 'Nail Polish Set 12 Colors', 'nail_polish'),
    (115, 6, 'Eye Shadow Palette 18 Shades', 'eye_shadow'),
    (116, 6, 'Matte Lipstick Collection', 'lipstick'),
    (117, 6, 'SPF 50 Sunscreen Lotion', 'sunscreen'),
    (118, 6, 'Argan Oil Hair Serum', 'serum'),
    (119, 6, 'Charcoal Face Mask', 'face_mask'),
    (120, 6, 'Hair Dryer Ionic 2200W', 'hair_tool'),
    (121, 6, 'Shampoo Rosemary Mint', 'shampoo'),
    (122, 6, 'Body Lotion Shea Butter', 'body_lotion'),
    (123, 6, 'Jade Roller & Gua Sha', 'face_mask'),
    (124, 6, 'Eyebrow Pencil Set', 'lipstick'),
]

# ─── Full Product Details for DB ───────────────────────────────
PRODUCT_DETAILS = [
    # (id, name, description, price, stock, category_id, featured, rating, reviews)
    # Electronics
    (1, 'Wireless Bluetooth Headphones', 'Premium over-ear headphones with active noise cancellation, 30-hour battery life, and crystal-clear sound. Bluetooth 5.3 with foldable design.', 79.99, 50, 1, 1, 4.5, 234),
    (2, 'Smartphone X Pro', 'Flagship 6.7" AMOLED display, 108MP camera, 12GB RAM, 256GB storage. 5G enabled with all-day battery and fast charging.', 999.99, 30, 1, 1, 4.7, 567),
    (3, 'Ultra-Slim Laptop 15"', 'Intel i7, 16GB RAM, 512GB SSD, 15.6" 4K display. Lightweight aluminum body, perfect for professionals.', 1299.99, 20, 1, 1, 4.6, 189),
    (4, '4K Ultra HD Smart TV 55"', '4K HDR10+ with Dolby Atmos, built-in streaming apps. Smart TV platform with voice control and screen mirroring.', 649.99, 15, 1, 0, 4.4, 312),
    (5, 'Wireless Charging Pad', 'Fast Qi wireless charger with LED indicator, overcharge protection. Compatible with all Qi-enabled devices.', 29.99, 200, 1, 0, 4.2, 456),
    (6, 'Mechanical Gaming Keyboard', 'RGB Cherry MX switches, programmable keys, aluminum frame. N-key rollover with dedicated media controls.', 129.99, 75, 1, 1, 4.8, 678),
    (7, 'Wireless Gaming Mouse', 'Ergonomic 16000 DPI sensor, 7 programmable buttons, 70-hour battery. Ultra-lightweight 65g design.', 59.99, 120, 1, 0, 4.5, 345),
    (8, 'Portable Bluetooth Speaker', 'IPX7 waterproof, 360-degree sound, 20-hour battery. Built-in microphone for calls.', 49.99, 90, 1, 0, 4.3, 234),
    (9, 'Smart Watch Series 5', 'Health monitoring, GPS, water resistance, 5-day battery. Heart rate, SpO2, sleep tracking.', 299.99, 40, 1, 1, 4.6, 423),
    (10, 'Wireless Earbuds Pro', 'ANC, transparency mode, spatial audio. 24-hour total battery with wireless charging case.', 149.99, 80, 1, 0, 4.7, 789),
    (11, 'USB-C Hub 7-in-1', 'HDMI 4K, 3x USB 3.0, SD/microSD reader, 100W PD. Compact aluminum body for travel.', 39.99, 150, 1, 0, 4.1, 167),
    (12, 'Drone Camera 4K', '4K/60fps camera, 3-axis gimbal, 40-min flight, obstacle avoidance. GPS return-to-home.', 499.99, 25, 1, 1, 4.5, 234),
    (13, 'Action Camera Waterproof', '4K 60fps, HyperSmooth stabilization, dual screens. Waterproof to 33ft without housing.', 199.99, 60, 1, 0, 4.4, 345),
    (14, 'Smart Home Hub', 'Central controller for 500+ smart devices. Voice control, automation, energy monitoring.', 99.99, 45, 1, 0, 4.3, 178),
    (15, 'Tablet Pro 11"', 'M2 chip, 11" Liquid Retina, 128GB, Apple Pencil support. All-day battery life.', 799.99, 35, 1, 0, 4.8, 567),
    (64, '27" 4K IPS Monitor', '27-inch 4K UHD IPS panel, 144Hz refresh rate, 1ms response. USB-C with 65W charging.', 449.99, 30, 1, 1, 4.6, 234),
    (65, 'All-in-One Printer', 'Print, scan, copy, fax. Wireless and USB connectivity. Auto-duplex printing with 250-sheet tray.', 179.99, 40, 1, 0, 4.2, 178),
    (66, 'WiFi Router AX6000', 'WiFi 6E tri-band, 6000Mbps speed. 8 antennas, mesh support, built-in VPN.', 149.99, 55, 1, 0, 4.4, 289),
    (67, '128GB USB Flash Drive', 'USB 3.2 Gen 1, read up to 200MB/s. Compact metal design with keyring loop.', 19.99, 300, 1, 0, 4.3, 567),
    (68, '20000mAh Power Bank', '20,000mAh capacity, 65W PD fast charging. Dual USB-C and USB-A ports with LED display.', 49.99, 100, 1, 1, 4.5, 345),
    (69, 'HD Webcam 1080p', '1080p at 60fps, auto-focus, built-in mic with noise cancellation. Plug-and-play USB-C.', 69.99, 70, 1, 0, 4.3, 234),
    (70, 'Studio Condenser Microphone', 'Professional USB condenser mic with 192kHz/24bit. Touch-muted LED, boom arm compatible.', 119.99, 45, 1, 0, 4.6, 178),
    (71, 'USB-C Cable 6ft Braided', 'Nylon braided, 100W PD, 480Mbps data. USB 2.0 to USB-C, tested 15000+ bend cycles.', 12.99, 500, 1, 0, 4.4, 1234),
    (72, 'Wireless Game Controller', 'Bluetooth 5.0 and 2.4GHz dual mode. Hall-effect joysticks, 4 back buttons, 20hr battery.', 64.99, 85, 1, 1, 4.7, 456),
    (73, 'Smart Plug Mini', 'WiFi smart plug with energy monitoring. Voice control via Alexa/Google. Scheduling and timer.', 14.99, 200, 1, 0, 4.2, 678),

    # Clothing
    (16, 'Classic Denim Jacket', 'Timeless denim jacket with modern fit. Premium cotton with brass buttons and adjustable cuffs.', 89.99, 60, 2, 0, 4.4, 234),
    (17, 'Premium Cotton T-Shirt', '100% organic cotton, relaxed fit. Available in 12 colors. Pre-shrunk and fade-resistant.', 24.99, 300, 2, 0, 4.3, 567),
    (18, 'Slim Fit Chinos', 'Stretch cotton twill, perfect for casual and semi-formal. Wrinkle-resistant with hidden pocket.', 54.99, 150, 2, 0, 4.5, 345),
    (19, 'Wool Blend Sweater', 'Luxurious wool blend with ribbed cuffs. Warm, comfortable, perfect for layering.', 69.99, 80, 2, 1, 4.6, 178),
    (20, 'Running Sneakers', 'Lightweight with responsive cushioning, breathable mesh, durable rubber outsole.', 119.99, 100, 2, 1, 4.7, 456),
    (21, 'Leather Belt Classic', 'Handcrafted genuine leather, brushed nickel buckle. 1.25" width.', 34.99, 200, 2, 0, 4.2, 123),
    (22, 'Summer Dress Floral', 'A-line floral dress, lightweight breathable fabric. Flattering silhouette with side pockets.', 59.99, 90, 2, 0, 4.5, 234),
    (23, 'Hoodie Pullover', 'Cozy 350gsm cotton blend fleece, kangaroo pocket, adjustable drawstring hood.', 44.99, 180, 2, 0, 4.4, 345),
    (24, 'Formal Dress Shirt', 'Egyptian cotton, wrinkle-free, spread collar. Slim fit with stay-pressed technology.', 49.99, 120, 2, 0, 4.3, 189),
    (25, 'Yoga Leggings', 'High-waisted, 4-way stretch, moisture-wicking. Hidden pocket for phone/cards.', 39.99, 250, 2, 0, 4.6, 567),
    (26, 'Down Puffer Jacket', '700-fill-power down, water-resistant shell, packable design. Rated to -20F.', 149.99, 70, 2, 1, 4.7, 234),
    (27, 'Canvas Sneakers', 'Vulcanized rubber sole, cushioned insole. Classic style meets everyday comfort.', 44.99, 200, 2, 0, 4.3, 345),
    (74, 'Ankle Boots Leather', 'Full-grain leather, side zip, cushioned insole. 3" heel, perfect for all seasons.', 139.99, 55, 2, 1, 4.5, 234),
    (75, 'High Heel Pumps', 'Classic pointed-toe pumps, 3.5" heel, padded insole. Premium patent leather finish.', 79.99, 80, 2, 0, 4.4, 345),
    (76, 'Wide Brim Sun Hat', 'UPF 50+ protection, packable straw design. Adjustable chin strap with inner sweatband.', 34.99, 120, 2, 0, 4.3, 178),
    (77, 'Cashmere Scarf', '100% pure cashmere, ultra-soft and lightweight. Generous 70x200cm size.', 89.99, 60, 2, 0, 4.7, 234),
    (78, 'Athletic Shorts', 'Quick-dry moisture-wicking fabric, 7" inseam. Zippered side pockets with liner.', 29.99, 200, 2, 0, 4.4, 456),
    (79, 'Cotton Crew Socks 6-Pack', '80% combed cotton, reinforced heel/toe. Moisture-wicking with arch support.', 19.99, 400, 2, 0, 4.5, 789),
    (80, 'Fleece Vest', 'Lightweight polar fleece, full zip. Stand collar with zippered hand pockets.', 39.99, 100, 2, 0, 4.3, 167),
    (81, 'Linen Blazer', 'Relaxed fit linen blend, unlined for breathability. Two-button closure with patch pockets.', 119.99, 45, 2, 1, 4.5, 123),
    (82, 'Polo Shirt Classic', 'Pique cotton mesh, embroidered logo. Classic fit with ribbed collar and cuffs.', 39.99, 150, 2, 0, 4.4, 345),
    (83, 'Cargo Pants Relaxed', 'Relaxed fit with 6 pockets. Ripstop cotton blend, adjustable waist tabs.', 54.99, 100, 2, 0, 4.3, 234),

    # Books
    (28, 'The Art of Programming', 'Comprehensive guide covering algorithms, data structures, and design patterns. 800+ pages.', 39.99, 100, 3, 1, 4.8, 456),
    (29, 'Mindful Living Guide', 'Mindfulness practices, meditation techniques, journaling prompts, and daily exercises.', 18.99, 200, 3, 0, 4.5, 234),
    (30, 'Science Fiction Anthology', '20 award-winning sci-fi short stories from the best authors. 500+ pages.', 14.99, 150, 3, 0, 4.4, 345),
    (31, 'Financial Freedom Blueprint', 'Step-by-step wealth building, investing, and achieving financial independence.', 24.99, 120, 3, 1, 4.6, 567),
    (32, 'World Cuisine Cookbook', '200+ recipes with beautiful photography. Covers 50 countries.', 29.99, 80, 3, 0, 4.7, 234),
    (33, 'History of the World', 'Journey through civilization from ancient times to modern era. 800+ pages with illustrations.', 34.99, 60, 3, 0, 4.5, 178),
    (34, 'Python Data Science Handbook', 'Essential tools: NumPy, Pandas, Matplotlib, Scikit-learn. Hands-on projects included.', 44.99, 90, 3, 1, 4.9, 789),
    (35, 'Creative Writing Masterclass', 'Fiction, non-fiction, poetry, screenwriting from bestselling authors.', 22.99, 110, 3, 0, 4.3, 167),
    (36, 'Photography Fundamentals', 'Composition, lighting, editing, post-processing. 300+ example images.', 32.99, 70, 3, 0, 4.6, 234),
    (37, 'Self-Improvement Collection', 'Boxed set of 5 books: habits, productivity, communication, resilience, purpose.', 49.99, 50, 3, 0, 4.4, 345),
    (84, 'Machine Learning A-Z', 'Build 40+ real-world ML models. Python, TensorFlow, scikit-learn. Beginner to advanced.', 54.99, 85, 3, 1, 4.8, 567),
    (85, 'JavaScript: The Good Parts', 'The essential elements of JavaScript. Clean code patterns and best practices.', 34.99, 95, 3, 0, 4.7, 423),
    (86, 'Atomic Habits', 'Tiny changes, remarkable results. The proven framework for building good habits.', 16.99, 250, 3, 1, 4.9, 1234),
    (87, 'The Great Gatsby', 'F. Scott Fitzgerald masterpiece. The definitive edition with critical essays.', 12.99, 180, 3, 0, 4.6, 890),
    (88, 'Becoming by Michelle Obama', 'An intimate memoir by the former First Lady. Honest and inspiring.', 18.99, 130, 3, 0, 4.7, 567),
    (89, 'Sapiens: A Brief History', 'Yuval Noah Harari explores how Homo sapiens came to rule the world.', 19.99, 140, 3, 1, 4.8, 789),
    (90, 'Clean Code', 'A handbook of agile software craftsmanship. Principles, patterns, and practices.', 39.99, 75, 3, 0, 4.7, 456),
    (91, 'Deep Work', 'Rules for focused success in a distracted world. Cal Newport.', 16.99, 200, 3, 0, 4.6, 678),
    (92, 'The Lean Startup', 'How constant innovation creates radically successful businesses. Eric Ries.', 19.99, 160, 3, 0, 4.5, 534),
    (93, 'Thinking, Fast and Slow', 'Daniel Kahneman explores the two systems that drive the way we think.', 17.99, 170, 3, 0, 4.7, 623),

    # Home & Garden
    (38, 'Ceramic Plant Pot Set', 'Set of 3 minimalist pots with drainage holes and bamboo saucers. Perfect for indoor plants.', 34.99, 100, 4, 0, 4.5, 234),
    (39, 'LED Desk Lamp', '5 brightness levels, 3 color temperatures, USB charging port. Eye-caring flicker-free.', 44.99, 80, 4, 0, 4.4, 345),
    (40, 'Scented Candle Collection', '6 luxury candles: lavender, vanilla, jasmine, ocean, cedar, rose. 45hr burn time each.', 39.99, 120, 4, 1, 4.7, 567),
    (41, 'Throw Blanket Knit', 'Chunky knit, hypoallergenic. 50x60 inches, machine washable.', 49.99, 90, 4, 0, 4.6, 234),
    (42, 'Wall Art Canvas Set', '3 abstract prints, gallery-wrapped on wood frames. Ready to hang, 16x24 each.', 59.99, 60, 4, 0, 4.3, 178),
    (43, 'Kitchen Organizer Set', 'Spice rack, utensil holder, shelf organizer. Stainless steel, rust-resistant.', 54.99, 70, 4, 0, 4.5, 345),
    (44, 'Robot Vacuum Cleaner', 'LiDAR navigation, 5000Pa suction, self-emptying base. App-controlled scheduling.', 399.99, 30, 4, 1, 4.6, 456),
    (45, 'Air Purifier HEPA', 'True HEPA + activated carbon. Covers 500 sq ft, ultra-quiet with air quality sensor.', 149.99, 50, 4, 0, 4.5, 234),
    (46, 'Garden Tool Set', '12-piece with ergonomic handles, carrying bag. Stainless steel, rust-resistant.', 69.99, 80, 4, 0, 4.4, 167),
    (47, 'Smart Coffee Maker', 'WiFi-enabled, programmable brewing, temperature control, built-in grinder.', 199.99, 40, 4, 1, 4.7, 567),
    (94, 'Decorative Throw Pillow', 'Set of 2 velvet pillows, removable covers. 18x18 with hidden zipper.', 29.99, 150, 4, 0, 4.4, 345),
    (95, 'Blackout Curtain Pair', 'Thermal insulated, 95% blackout. 52x84 inch, machine washable. Grommet top.', 39.99, 100, 4, 0, 4.5, 456),
    (96, 'Wall Mirror Round', '24-inch round mirror, metal frame. HD reflection with shatter-proof backing.', 49.99, 65, 4, 0, 4.3, 234),
    (97, 'Area Rug Bohemian', '5x7 ft boho rug, soft polyester. Non-slip backing, machine washable.', 79.99, 45, 4, 0, 4.6, 178),
    (98, 'Storage Basket Set', 'Set of 3 woven baskets. Cotton rope, handles for easy carrying.', 34.99, 110, 4, 0, 4.4, 289),
    (99, 'Wall Clock Modern', '12-inch silent quartz movement. Minimalist design, easy to read.', 24.99, 130, 4, 0, 4.2, 345),
    (100, 'Ceramic Vase Set', 'Set of 3 minimalist vases. Matte finish, perfect for dried or fresh flowers.', 39.99, 75, 4, 0, 4.5, 167),
    (101, 'Bath Towel Set Egyptian', '6-piece set (2 bath, 2 hand, 2 wash). 100% Egyptian cotton, 700 GSM.', 49.99, 90, 4, 0, 4.6, 456),
    (102, 'Spice Rack Rotating', '360-degree rotating carousel, 20 jars included. Stainless steel with labels.', 44.99, 60, 4, 0, 4.3, 234),

    # Sports
    (48, 'Yoga Mat Premium', '6mm extra-thick, alignment lines. Eco-friendly TPE with carrying strap.', 34.99, 150, 5, 0, 4.5, 456),
    (49, 'Resistance Bands Set', '5 bands with different resistance. Door anchor, handles, ankle straps included.', 24.99, 200, 5, 0, 4.6, 567),
    (50, 'Stainless Steel Water Bottle', 'Double-wall vacuum insulated. 32oz, BPA-free, leak-proof. Cold 24hr, hot 12hr.', 29.99, 180, 5, 1, 4.7, 789),
    (51, 'Adjustable Dumbbells Set', '5-52.5 lbs per hand. Quick-change weight system with compact storage.', 349.99, 25, 5, 1, 4.8, 345),
    (52, 'Cycling Helmet Pro', 'Lightweight aerodynamic, MIPS protection, 22 vents, adjustable fit.', 79.99, 60, 5, 0, 4.5, 234),
    (53, 'Jump Rope Speed', 'Ball bearings, adjustable length, foam handles. Speed cable with anti-tangle.', 19.99, 250, 5, 0, 4.4, 456),
    (54, 'Tennis Racket Pro', 'Graphite composite, 100 sq in head, vibration dampening. Pre-strung.', 149.99, 40, 5, 0, 4.6, 178),
    (55, 'Camping Tent 4-Person', 'Waterproof, easy pop-up setup, ventilation. Built-in LED lantern.', 129.99, 50, 5, 0, 4.5, 345),
    (103, 'Cast Iron Kettlebell 20kg', 'Solid cast iron with smooth powder coating. Flat bottom for stability.', 59.99, 65, 5, 0, 4.7, 234),
    (104, 'Soccer Ball Official', 'FIFA-quality, machine-stitched PU leather. Size 5, water-resistant.', 29.99, 120, 5, 0, 4.4, 567),
    (105, 'Basketball Official Size', 'Composite leather, deep channel design. Indoor/outdoor, size 7.', 34.99, 100, 5, 0, 4.5, 345),
    (106, 'Hiking Backpack 40L', 'Waterproof nylon, ergonomic suspension. Hydration compatible, rain cover included.', 89.99, 55, 5, 1, 4.6, 234),
    (107, 'Swimming Goggles Pro', 'Anti-fog mirrored lenses, UV protection. Adjustable silicone strap, leak-proof.', 24.99, 150, 5, 0, 4.4, 456),
    (108, 'Boxing Gloves 16oz', 'Pre-curved foam padding, breathable mesh palm. Full wrist support with hook-and-loop.', 44.99, 70, 5, 0, 4.5, 234),
    (109, 'Foam Roller Recovery', 'High-density EVA foam, textured surface. 18-inch for deep tissue massage.', 24.99, 130, 5, 0, 4.3, 345),
    (110, 'Pull-Up Bar Doorway', 'Multi-grip positions, 300lb capacity. Padded handles, easy assembly.', 34.99, 80, 5, 0, 4.4, 178),
    (111, 'Trekking Poles Carbon', 'Ultralight carbon fiber, 3-section collapsible. Cork grips with wrist straps.', 59.99, 60, 5, 0, 4.5, 167),
    (112, 'Gym Gloves Training', 'Silicone palm grip, wrist support. Breathable mesh back, machine washable.', 19.99, 200, 5, 0, 4.3, 456),
    (113, 'Balance Board Wobble', 'Anti-slip surface, 15-degree tilt. Great for core strength and rehab.', 29.99, 90, 5, 0, 4.4, 234),

    # Beauty
    (56, 'Vitamin C Serum', 'Professional-grade with hyaluronic acid. Brightens skin, reduces dark spots.', 34.99, 120, 6, 1, 4.6, 567),
    (57, 'Retinol Night Cream', 'Anti-aging with peptides and ceramides. Reduces fine lines while you sleep.', 44.99, 90, 6, 0, 4.5, 345),
    (58, 'Hair Styling Kit', 'Ceramic flat iron, curling wand, heat-resistant glove. Salon results at home.', 79.99, 60, 6, 0, 4.4, 234),
    (59, 'Organic Face Moisturizer', 'Lightweight with SPF 30. Hydrates without clogging pores.', 29.99, 150, 6, 0, 4.7, 456),
    (60, 'Makeup Brush Set 15pc', 'Synthetic bristles, wooden handles, vegan leather case. Professional quality.', 39.99, 100, 6, 0, 4.5, 567),
    (61, 'Electric Toothbrush', '5 cleaning modes, 2-minute smart timer, 30-day battery. 8 replacement heads.', 59.99, 80, 6, 1, 4.6, 345),
    (62, 'Perfume Collection Set', '5 signature fragrances: floral, oriental, fresh, woody, citrus. Travel-size.', 49.99, 70, 6, 0, 4.4, 234),
    (63, 'Sheet Masks Pack 10', 'Korean-inspired variety pack. Hydrating, brightening, and soothing formulas.', 24.99, 200, 6, 0, 4.5, 678),
    (114, 'Nail Polish Set 12 Colors', 'Quick-dry, chip-resistant, non-toxic formula. 12 trendy shades.', 19.99, 130, 6, 0, 4.4, 345),
    (115, 'Eye Shadow Palette 18 Shades', 'Matte and shimmer, highly pigmented. Includes mirror and dual-ended brush.', 29.99, 100, 6, 1, 4.7, 456),
    (116, 'Matte Lipstick Collection', '6 long-lasting matte lipsticks. Velvet finish, hydrating formula.', 24.99, 110, 6, 0, 4.5, 567),
    (117, 'SPF 50 Sunscreen Lotion', 'Broad spectrum SPF 50, water-resistant 80min. Lightweight, non-greasy.', 18.99, 180, 6, 0, 4.6, 789),
    (118, 'Argan Oil Hair Serum', 'Cold-pressed pure argan oil. Frizz control, shine boost, split end repair.', 22.99, 100, 6, 0, 4.5, 234),
    (119, 'Charcoal Face Mask', 'Deep pore cleansing, activated charcoal + kaolin clay. 10-sheet box.', 19.99, 140, 6, 0, 4.3, 345),
    (120, 'Hair Dryer Ionic 2200W', 'Ionic technology, 3 heat + 2 speed settings. Concentrator and diffuser included.', 69.99, 55, 6, 0, 4.5, 234),
    (121, 'Shampoo Rosemary Mint', 'Sulfate-free, promotes hair growth. Rosemary and peppermint essential oils.', 14.99, 160, 6, 0, 4.4, 456),
    (122, 'Body Lotion Shea Butter', 'Deep hydration with shea butter and vitamin E. Non-greasy, fast-absorbing.', 16.99, 140, 6, 0, 4.6, 567),
    (123, 'Jade Roller & Gua Sha Set', 'Natural jade stone, reduces puffiness. Includes canvas storage pouch.', 19.99, 120, 6, 0, 4.5, 678),
    (124, 'Eyebrow Pencil Set', 'Dual-ended with brush. 4 shades, waterproof, long-wearing formula.', 14.99, 150, 6, 0, 4.3, 345),
]


def main():
    print("=== Generating Product Images ===")
    for pid, cat_id, name, icon in PRODUCTS:
        path = generate_image(pid, cat_id, name, icon)
        print(f"  [{pid:3d}] {name}")
    print(f"\nTotal: {len(PRODUCTS)} images generated")

    # Update database
    print("\n=== Updating Database ===")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    # Clear existing products and re-insert
    conn.execute('DELETE FROM order_items')
    conn.execute('DELETE FROM reviews')
    conn.execute('DELETE FROM wishlist')
    conn.execute('DELETE FROM orders')
    conn.execute('DELETE FROM products')

    for pid, name, desc, price, stock, cat_id, featured, rating, reviews in PRODUCT_DETAILS:
        img_path = f'/static/img/products/product_{pid}.jpg'
        conn.execute('''
            INSERT INTO products (id, name, description, price, stock, category_id, image, rating, review_count, featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (pid, name, desc, price, stock, cat_id, img_path, rating, reviews, featured))

    # Re-insert sample orders
    sample_orders = [
        ('ORD-202401001', 1, None, None, 'Delivered', 1079.98, 108.00, 9.99, 1197.97, '123 Main St', 'New York', 'NY', '10001', 'USA', '555-0101', 'express', 'Cash on Delivery'),
        ('ORD-202401002', 2, None, None, 'Shipped', 54.99, 5.50, 0.00, 60.49, '456 Oak Ave', 'Los Angeles', 'CA', '90001', 'USA', '555-0102', 'standard', 'Cash on Delivery'),
        ('ORD-202401003', None, 'guest@email.com', 'Guest User', 'Pending', 299.99, 30.00, 0.00, 329.99, '789 Pine Rd', 'Chicago', 'IL', '60601', 'USA', '555-0103', 'standard', 'Simulated Payment'),
        ('ORD-202401004', 1, None, None, 'Pending', 149.99, 15.00, 9.99, 174.98, '321 Elm St', 'Houston', 'TX', '77001', 'USA', '555-0104', 'express', 'Simulated Payment'),
        ('ORD-202401005', None, 'john@email.com', 'John Smith', 'Shipped', 39.99, 4.00, 0.00, 43.99, '654 Maple Dr', 'Phoenix', 'AZ', '85001', 'USA', '555-0105', 'standard', 'Cash on Delivery'),
    ]
    for o in sample_orders:
        try:
            conn.execute('''
                INSERT INTO orders (order_number, user_id, guest_email, guest_name, status, subtotal, tax, shipping_cost, total,
                    shipping_address, city, state, zip_code, country, phone, delivery_method, payment_method)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', o)
        except:
            pass

    # Re-insert order items
    order_items = [
        (1, 1, 'Wireless Bluetooth Headphones', 79.99, 1),
        (1, 3, 'Ultra-Slim Laptop 15"', 1299.99, 1),
        (2, 18, 'Slim Fit Chinos', 54.99, 1),
        (3, 9, 'Smart Watch Series 5', 299.99, 1),
        (4, 10, 'Wireless Earbuds Pro', 149.99, 1),
        (5, 28, 'The Art of Programming', 39.99, 1),
    ]
    conn.executemany('INSERT OR IGNORE INTO order_items (order_id, product_id, product_name, product_price, quantity) VALUES (?, ?, ?, ?, ?)', order_items)

    # Re-insert reviews
    reviews = [
        (1, 1, 5, 'Amazing sound quality! The noise cancellation is top-notch.'),
        (1, 2, 4, 'Great headphones, very comfortable for long sessions.'),
        (2, 1, 5, 'Best phone I have ever used. Camera is incredible.'),
        (2, 2, 4, 'Solid phone but battery could be better.'),
        (3, 1, 5, 'Perfect laptop for work. Fast and lightweight.'),
        (6, 1, 5, 'Best mechanical keyboard I have owned. Cherry MX switches are perfect.'),
        (9, 1, 5, 'Beautiful display and smooth performance. Health tracking is accurate.'),
        (28, 1, 5, 'Must-read for every programmer! Comprehensive and well-written.'),
        (34, 1, 5, 'The definitive Python data science guide. Practical and thorough.'),
        (36, 2, 4, 'Life-changing book, highly recommended.'),
        (47, 1, 5, 'Best coffee maker I have owned. WiFi scheduling is genius.'),
        (50, 1, 5, 'Keeps drinks cold for 24 hours. No leaks at all.'),
        (56, 1, 5, 'My skin looks amazing after just 2 weeks of use.'),
        (61, 1, 5, 'Dentist recommended. My teeth have never been cleaner.'),
        (86, 2, 5, 'This book changed my life. Simple but powerful principles.'),
    ]
    conn.executemany('INSERT OR IGNORE INTO reviews (product_id, user_id, rating, comment) VALUES (?, ?, ?, ?)', reviews)

    conn.commit()

    # Stats
    for cat in conn.execute('SELECT * FROM categories ORDER BY id').fetchall():
        count = conn.execute('SELECT COUNT(*) FROM products WHERE category_id = ?', (cat['id'],)).fetchone()[0]
        print(f"  {cat['name']}: {count} products")
    total = conn.execute('SELECT COUNT(*) FROM products').fetchone()[0]
    print(f"  TOTAL: {total} products")
    conn.close()

    print("\nDone! All images generated and database updated.")


if __name__ == '__main__':
    main()
