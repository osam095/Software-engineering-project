#!/usr/bin/env python3
"""Generate product images for the e-commerce store using Pillow."""
import os
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'static', 'img', 'products')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Color palettes per category
CATEGORY_COLORS = {
    1: {  # Electronics
        'bg_colors': [(30, 41, 59), (15, 23, 42), (30, 58, 138), (51, 65, 85)],
        'accent': (99, 102, 241),  # indigo
        'icon_color': (165, 180, 252),
    },
    2: {  # Clothing
        'bg_colors': [(190, 24, 93), (157, 23, 77), (131, 24, 67), (225, 29, 72)],
        'accent': (251, 113, 133),
        'icon_color': (254, 205, 211),
    },
    3: {  # Books
        'bg_colors': [(120, 53, 15), (146, 64, 14), (180, 83, 9), (154, 52, 18)],
        'accent': (251, 191, 36),
        'icon_color': (254, 243, 199),
    },
    4: {  # Home & Garden
        'bg_colors': [(6, 78, 59), (4, 120, 87), (5, 150, 105), (16, 185, 129)],
        'accent': (52, 211, 153),
        'icon_color': (167, 243, 208),
    },
    5: {  # Sports
        'bg_colors': [(185, 28, 28), (220, 38, 38), (202, 138, 4), (234, 88, 12)],
        'accent': (252, 165, 165),
        'icon_color': (254, 226, 226),
    },
    6: {  # Beauty
        'bg_colors': [(168, 85, 247), (139, 92, 246), (147, 51, 234), (192, 132, 252)],
        'accent': (232, 121, 249),
        'icon_color': (243, 232, 255),
    },
}

# Product image config: (product_id, category_id, name, emoji, icon_shape)
PRODUCTS = [
    (1, 1, "Wireless Headphones", "headphones", "circle"),
    (2, 1, "Smartphone X Pro", "phone", "rounded_rect"),
    (3, 1, "Ultra-Slim Laptop", "laptop", "rounded_rect"),
    (4, 1, "4K Smart TV", "tv", "rounded_rect"),
    (5, 1, "Wireless Charger", "charger", "circle"),
    (6, 1, "Gaming Keyboard", "keyboard", "rounded_rect"),
    (7, 1, "Gaming Mouse", "mouse", "circle"),
    (8, 1, "Bluetooth Speaker", "speaker", "circle"),
    (9, 1, "Smart Watch", "watch", "circle"),
    (10, 1, "Wireless Earbuds", "earbuds", "circle"),
    (11, 1, "USB-C Hub", "hub", "rounded_rect"),
    (12, 1, "Drone Camera", "drone", "circle"),
    (13, 1, "Action Camera", "camera", "rounded_rect"),
    (14, 1, "Smart Home Hub", "home", "rounded_rect"),
    (15, 1, "Tablet Pro", "tablet", "rounded_rect"),
    (16, 2, "Denim Jacket", "jacket", "rounded_rect"),
    (17, 2, "Cotton T-Shirt", "shirt", "rounded_rect"),
    (18, 2, "Slim Fit Chinos", "pants", "rounded_rect"),
    (19, 2, "Wool Sweater", "sweater", "rounded_rect"),
    (20, 2, "Running Sneakers", "sneakers", "rounded_rect"),
    (21, 2, "Leather Belt", "belt", "rounded_rect"),
    (22, 2, "Summer Dress", "dress", "rounded_rect"),
    (23, 2, "Hoodie", "hoodie", "rounded_rect"),
    (24, 2, "Dress Shirt", "dress_shirt", "rounded_rect"),
    (25, 2, "Yoga Leggings", "leggings", "rounded_rect"),
    (26, 2, "Puffer Jacket", "puffer", "rounded_rect"),
    (27, 2, "Canvas Sneakers", "canvas_shoes", "rounded_rect"),
    (28, 3, "Programming Book", "book_code", "rounded_rect"),
    (29, 3, "Mindful Living", "book_mind", "rounded_rect"),
    (30, 3, "Sci-Fi Anthology", "book_scifi", "rounded_rect"),
    (31, 3, "Financial Freedom", "book_money", "rounded_rect"),
    (32, 3, "World Cuisine", "book_food", "rounded_rect"),
    (33, 3, "History of World", "book_history", "rounded_rect"),
    (34, 3, "Python Data Science", "book_python", "rounded_rect"),
    (35, 3, "Creative Writing", "book_write", "rounded_rect"),
    (36, 3, "Photography", "book_photo", "rounded_rect"),
    (37, 3, "Self-Improvement", "books_set", "rounded_rect"),
    (38, 4, "Ceramic Plant Pot", "plant_pot", "circle"),
    (39, 4, "LED Desk Lamp", "lamp", "rounded_rect"),
    (40, 4, "Scented Candles", "candles", "circle"),
    (41, 4, "Throw Blanket", "blanket", "rounded_rect"),
    (42, 4, "Wall Art Canvas", "art", "rounded_rect"),
    (43, 4, "Kitchen Organizer", "organizer", "rounded_rect"),
    (44, 4, "Robot Vacuum", "vacuum", "circle"),
    (45, 4, "Air Purifier", "purifier", "rounded_rect"),
    (46, 4, "Garden Tool Set", "tools", "rounded_rect"),
    (47, 4, "Smart Coffee Maker", "coffee", "rounded_rect"),
    (48, 5, "Yoga Mat", "yoga_mat", "rounded_rect"),
    (49, 5, "Resistance Bands", "bands", "circle"),
    (50, 5, "Water Bottle", "bottle", "rounded_rect"),
    (51, 5, "Adjustable Dumbbells", "dumbbell", "rounded_rect"),
    (52, 5, "Cycling Helmet", "helmet", "circle"),
    (53, 5, "Jump Rope", "rope", "rounded_rect"),
    (54, 5, "Tennis Racket", "racket", "rounded_rect"),
    (55, 5, "Camping Tent", "tent", "rounded_rect"),
    (56, 6, "Vitamin C Serum", "serum", "rounded_rect"),
    (57, 6, "Retinol Cream", "cream", "rounded_rect"),
    (58, 6, "Hair Styling Kit", "hair", "rounded_rect"),
    (59, 6, "Face Moisturizer", "moisturizer", "rounded_rect"),
    (60, 6, "Makeup Brush Set", "brushes", "rounded_rect"),
    (61, 6, "Electric Toothbrush", "toothbrush", "rounded_rect"),
    (62, 6, "Perfume Collection", "perfume", "rounded_rect"),
    (63, 6, "Sheet Masks", "masks", "rounded_rect"),
]


def draw_rounded_rect(draw, bbox, radius, fill=None, outline=None, width=1):
    x1, y1, x2, y2 = bbox
    if fill:
        draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
        draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)
        draw.pieslice([x1, y1, x1 + 2*radius, y1 + 2*radius], 180, 270, fill=fill)
        draw.pieslice([x2 - 2*radius, y1, x2, y1 + 2*radius], 270, 360, fill=fill)
        draw.pieslice([x1, y2 - 2*radius, x1 + 2*radius, y2], 90, 180, fill=fill)
        draw.pieslice([x2 - 2*radius, y2 - 2*radius, x2, y2], 0, 90, fill=fill)
    if outline:
        draw.arc([x1, y1, x1 + 2*radius, y1 + 2*radius], 180, 270, fill=outline, width=width)
        draw.arc([x2 - 2*radius, y1, x2, y1 + 2*radius], 270, 360, fill=outline, width=width)
        draw.arc([x1, y2 - 2*radius, x1 + 2*radius, y2], 90, 180, fill=outline, width=width)
        draw.arc([x2 - 2*radius, y2 - 2*radius, x2, y2], 0, 90, fill=outline, width=width)
        draw.line([x1 + radius, y1, x2 - radius, y1], fill=outline, width=width)
        draw.line([x1 + radius, y2, x2 - radius, y2], fill=outline, width=width)
        draw.line([x1, y1 + radius, x1, y2 - radius], fill=outline, width=width)
        draw.line([x2, y1 + radius, x2, y2 - radius], fill=outline, width=width)


def draw_icon(draw, icon_type, cx, cy, size, color):
    """Draw simple geometric product icons."""
    s = size
    if icon_type == "headphones":
        # Headband arc
        draw.arc([cx-s//2, cy-s//2, cx+s//2, cy+s//4], 180, 0, fill=color, width=max(3, s//12))
        # Ear cups
        r = s//6
        draw.ellipse([cx-s//2-r, cy-s//8, cx-s//2+r, cy+s//4], fill=color)
        draw.ellipse([cx+s//2-r, cy-s//8, cx+s//2+r, cy+s//4], fill=color)
    elif icon_type == "phone":
        draw_rounded_rect(draw, [cx-s//6, cy-s//2, cx+s//6, cy+s//2], s//10, outline=color, width=max(2, s//15))
        draw.line([cx-s//10, cy-s//3, cx+s//10, cy-s//3], fill=color, width=max(1, s//20))
        draw.ellipse([cx-s//10, cy+s//4, cx+s//10, cy+s//3], outline=color, width=max(1, s//25))
    elif icon_type == "laptop":
        # Screen
        draw_rounded_rect(draw, [cx-s//2, cy-s//3, cx+s//2, cy+s//8], s//12, outline=color, width=max(2, s//15))
        # Base
        draw.polygon([(cx-s//2-s//8, cy+s//8), (cx+s//2+s//8, cy+s//8), (cx+s//2+s//12, cy+s//4), (cx-s//2-s//12, cy+s//4)], outline=color, width=max(2, s//15))
    elif icon_type == "tv":
        draw_rounded_rect(draw, [cx-s//2, cy-s//3, cx+s//2, cy+s//6], s//12, outline=color, width=max(2, s//15))
        draw.line([cx-s//4, cy+s//4, cx+s//4, cy+s//4], fill=color, width=max(2, s//15))
        draw.line([cx, cy+s//6, cx, cy+s//4], fill=color, width=max(2, s//15))
    elif icon_type == "charger":
        draw_rounded_rect(draw, [cx-s//4, cy-s//6, cx+s//4, cy+s//6], s//10, outline=color, width=max(2, s//15))
        draw.line([cx, cy-s//6, cx, cy-s//3], fill=color, width=max(2, s//15))
        draw.line([cx-s//8, cy-s//3, cx+s//8, cy-s//3], fill=color, width=max(2, s//15))
    elif icon_type == "keyboard":
        draw_rounded_rect(draw, [cx-s//2, cy-s//6, cx+s//2, cy+s//6], s//12, outline=color, width=max(2, s//15))
        for row in range(3):
            for col in range(8):
                x = cx - s//2 + s//10 + col * s//9
                y = cy - s//10 + row * s//9
                draw.rectangle([x, y, x+s//14, y+s//14], fill=color)
    elif icon_type == "mouse":
        draw.ellipse([cx-s//5, cy-s//3, cx+s//5, cy+s//3], outline=color, width=max(2, s//15))
        draw.line([cx, cy-s//3, cx, cy], fill=color, width=max(1, s//20))
    elif icon_type == "speaker":
        draw_rounded_rect(draw, [cx-s//5, cy-s//3, cx+s//5, cy+s//3], s//8, outline=color, width=max(2, s//15))
        draw.ellipse([cx-s//8, cy-s//6, cx+s//8, cy+s//8], outline=color, width=max(1, s//20))
    elif icon_type == "watch":
        draw.ellipse([cx-s//4, cy-s//4, cx+s//4, cy+s//4], outline=color, width=max(2, s//15))
        draw.line([cx, cy-s//4, cx, cy-s//3-s//8], fill=color, width=max(2, s//12))
        draw.line([cx, cy+s//4, cx, cy+s//3+s//8], fill=color, width=max(2, s//12))
        draw.line([cx, cy, cx+s//8, cy-s//8], fill=color, width=max(1, s//20))
    elif icon_type == "earbuds":
        r = s//8
        draw.ellipse([cx-s//3-r, cy-r, cx-s//3+r, cy+r], fill=color)
        draw.ellipse([cx+s//3-r, cy-r, cx+s//3+r, cy+r], fill=color)
        draw.arc([cx-s//3-r, cy-s//2, cx-s//3+r, cy+r], 0, 180, fill=color, width=max(1, s//20))
        draw.arc([cx+s//3-r, cy-s//2, cx+s//3+r, cy+r], 0, 180, fill=color, width=max(1, s//20))
    elif icon_type == "camera":
        draw_rounded_rect(draw, [cx-s//3, cy-s//5, cx+s//3, cy+s//5], s//12, outline=color, width=max(2, s//15))
        draw.ellipse([cx-s//8, cy-s//8, cx+s//8, cy+s//8], outline=color, width=max(2, s//15))
        draw.ellipse([cx-s//12, cy-s//12, cx+s//12, cy+s//12], outline=color, width=max(1, s//20))
    elif icon_type == "drone":
        draw_rounded_rect(draw, [cx-s//5, cy-s//8, cx+s//5, cy+s//8], s//10, outline=color, width=max(2, s//15))
        draw.ellipse([cx-s//2, cy-s//4, cx-s//4, cy], outline=color, width=max(1, s//20))
        draw.ellipse([cx+s//4, cy-s//4, cx+s//2, cy], outline=color, width=max(1, s//20))
    elif icon_type == "hub":
        draw_rounded_rect(draw, [cx-s//3, cy-s//6, cx+s//3, cy+s//6], s//10, outline=color, width=max(2, s//15))
        for i in range(3):
            x = cx - s//6 + i * s//6
            draw.rectangle([x-s//20, cy-s//12, x+s//20, cy+s//12], fill=color)
    elif icon_type == "home":
        draw.polygon([(cx, cy-s//3), (cx-s//3, cy), (cx+s//3, cy)], outline=color, width=max(2, s//15))
        draw_rounded_rect(draw, [cx-s//5, cy, cx+s//5, cy+s//3], s//12, outline=color, width=max(2, s//15))
    elif icon_type == "tablet":
        draw_rounded_rect(draw, [cx-s//3, cy-s//4, cx+s//3, cy+s//4], s//10, outline=color, width=max(2, s//15))
        draw.ellipse([cx-max(1,s//25), cy+s//6-max(1,s//25), cx+max(1,s//25), cy+s//6+max(1,s//25)], fill=color)
    elif icon_type in ("jacket", "hoodie", "puffer", "dress_shirt", "shirt", "sweater"):
        # T-shirt/jacket shape
        draw.polygon([(cx, cy-s//3), (cx-s//4, cy-s//3), (cx-s//2, cy-s//6), (cx-s//3, cy), (cx-s//4, cy+s//3), (cx+s//4, cy+s//3), (cx+s//3, cy), (cx+s//2, cy-s//6), (cx+s//4, cy-s//3)], outline=color, width=max(2, s//15))
    elif icon_type == "pants":
        draw_rounded_rect(draw, [cx-s//4, cy-s//3, cx+s//4, cy+s//6], s//10, outline=color, width=max(2, s//15))
        draw.rectangle([cx-s//4, cy+s//6, cx-s//10, cy+s//3], outline=color, width=max(2, s//15))
        draw.rectangle([cx+s//10, cy+s//6, cx+s//4, cy+s//3], outline=color, width=max(2, s//15))
    elif icon_type in ("sneakers", "canvas_shoes"):
        draw.ellipse([cx-s//3, cy-s//6, cx+s//3, cy+s//6], outline=color, width=max(2, s//15))
        draw.line([cx-s//4, cy-s//8, cx+s//4, cy-s//8], fill=color, width=max(2, s//15))
    elif icon_type == "belt":
        draw_rounded_rect(draw, [cx-s//3, cy-s//10, cx+s//3, cy+s//10], s//20, outline=color, width=max(2, s//15))
        draw.rectangle([cx-s//10, cy-s//6, cx+s//10, cy+s//6], outline=color, width=max(1, s//20))
    elif icon_type == "dress":
        draw.polygon([(cx, cy-s//3), (cx-s//4, cy-s//3), (cx-s//3, cy-s//6), (cx-s//2, cy+s//3), (cx+s//2, cy+s//3), (cx+s//3, cy-s//6), (cx+s//4, cy-s//3)], outline=color, width=max(2, s//15))
    elif icon_type == "leggings":
        draw.polygon([(cx, cy-s//3), (cx-s//5, cy-s//3), (cx-s//4, cy), (cx-s//3, cy+s//3), (cx-s//10, cy+s//3), (cx-s//8, cy), (cx+s//8, cy), (cx+s//10, cy+s//3), (cx+s//3, cy+s//3), (cx+s//4, cy), (cx+s//5, cy-s//3)], outline=color, width=max(2, s//15))
    elif icon_type == "book_code":
        draw_rounded_rect(draw, [cx-s//4, cy-s//3, cx+s//4, cy+s//3], s//12, outline=color, width=max(2, s//15))
        draw.line([cx-s//6, cy-s//5, cx+s//6, cy-s//5], fill=color, width=max(1, s//20))
        draw.line([cx-s//6, cy, cx+s//6, cy], fill=color, width=max(1, s//20))
        draw.line([cx-s//6, cy+s//6, cx+s//6, cy+s//6], fill=color, width=max(1, s//20))
        draw.text((cx-s//8, cy-s//4), "</>", fill=color)
    elif icon_type.startswith("book"):
        draw_rounded_rect(draw, [cx-s//4, cy-s//3, cx+s//4, cy+s//3], s//12, outline=color, width=max(2, s//15))
        draw.line([cx-s//6, cy-s//5, cx+s//6, cy-s//5], fill=color, width=max(1, s//20))
        draw.line([cx-s//6, cy, cx+s//6, cy], fill=color, width=max(1, s//20))
        draw.line([cx-s//6, cy+s//6, cx+s//6, cy+s//6], fill=color, width=max(1, s//20))
    elif icon_type == "plant_pot":
        draw.polygon([(cx-s//6, cy-s//3), (cx+s//6, cy-s//3), (cx+s//4, cy-s//6), (cx-s//4, cy-s//6)], outline=color, width=max(2, s//15))
        draw_rounded_rect(draw, [cx-s//4, cy-s//6, cx+s//4, cy+s//4], s//10, outline=color, width=max(2, s//15))
        draw.arc([cx-s//3, cy-s//2, cx+s//3, cy+s//10], 180, 0, fill=color, width=max(1, s//20))
    elif icon_type == "lamp":
        draw.polygon([(cx, cy-s//3), (cx-s//5, cy-s//8), (cx+s//5, cy-s//8)], outline=color, width=max(2, s//15))
        draw.line([cx, cy-s//8, cx, cy+s//4], fill=color, width=max(2, s//15))
        draw.ellipse([cx-s//4, cy+s//4, cx+s//4, cy+s//3], outline=color, width=max(1, s//20))
    elif icon_type == "candles":
        for i in range(3):
            x = cx - s//5 + i * s//5
            draw_rounded_rect(draw, [x-s//12, cy-s//8, x+s//12, cy+s//4], s//20, outline=color, width=max(1, s//20))
            draw.line([x, cy-s//8, x, cy-s//5], fill=color, width=max(1, s//25))
    elif icon_type == "blanket":
        draw_rounded_rect(draw, [cx-s//3, cy-s//4, cx+s//3, cy+s//4], s//12, outline=color, width=max(2, s//15))
        for i in range(4):
            y = cy - s//6 + i * s//8
            draw.line([cx-s//4, y, cx+s//4, y], fill=color, width=max(1, s//25))
    elif icon_type == "art":
        draw_rounded_rect(draw, [cx-s//3, cy-s//4, cx+s//3, cy+s//4], s//12, outline=color, width=max(2, s//15))
        draw.polygon([(cx-s//6, cy+s//8), (cx, cy-s//8), (cx+s//6, cy+s//8)], outline=color, width=max(1, s//20))
        draw.ellipse([cx-s//10, cy-s//10, cx+s//10, cy+s//10], outline=color, width=max(1, s//25))
    elif icon_type == "organizer":
        draw_rounded_rect(draw, [cx-s//3, cy-s//6, cx+s//3, cy+s//6], s//10, outline=color, width=max(2, s//15))
        for i in range(4):
            x = cx - s//5 + i * s//7
            draw.rectangle([x-s//20, cy-s//10, x+s//20, cy+s//10], outline=color, width=max(1, s//25))
    elif icon_type == "vacuum":
        draw.ellipse([cx-s//5, cy+s//8-s//5, cx+s//5, cy+s//8+s//5], outline=color, width=max(2, s//15))
        draw.line([cx, cy-s//6, cx, cy-s//3], fill=color, width=max(2, s//12))
        draw.line([cx, cy-s//3, cx+s//6, cy-s//4], fill=color, width=max(2, s//12))
    elif icon_type == "purifier":
        draw_rounded_rect(draw, [cx-s//5, cy-s//3, cx+s//5, cy+s//3], s//10, outline=color, width=max(2, s//15))
        draw.arc([cx-s//4, cy-s//4, cx+s//4, cy+s//4], 0, 360, fill=color, width=max(1, s//20))
        draw.arc([cx-s//6, cy-s//6, cx+s//6, cy+s//6], 0, 360, fill=color, width=max(1, s//20))
    elif icon_type == "tools":
        draw.line([cx-s//4, cy-s//3, cx-s//6, cy+s//3], fill=color, width=max(2, s//15))
        draw.line([cx+s//4, cy-s//3, cx+s//6, cy+s//3], fill=color, width=max(2, s//15))
        draw.line([cx-s//3, cy-s//6, cx+s//3, cy-s//6], fill=color, width=max(2, s//15))
    elif icon_type == "coffee":
        draw_rounded_rect(draw, [cx-s//5, cy-s//6, cx+s//5, cy+s//4], s//10, outline=color, width=max(2, s//15))
        draw.arc([cx-s//8, cy-s//4, cx+s//8, cy-s//8], 180, 0, fill=color, width=max(1, s//20))
        draw.arc([cx+s//5, cy, cx+s//3, cy+s//6], 270, 90, fill=color, width=max(1, s//20))
    elif icon_type == "yoga_mat":
        draw_rounded_rect(draw, [cx-s//3, cy-s//6, cx+s//3, cy+s//6], s//8, outline=color, width=max(2, s//15))
        draw_rounded_rect(draw, [cx-s//4, cy-s//10, cx+s//4, cy+s//10], s//10, outline=color, width=max(1, s//20))
    elif icon_type == "bands":
        for i in range(3):
            r = s//4 - i * s//12
            draw.arc([cx-r, cy-r, cx+r, cy+r], 30, 330, fill=color, width=max(2, s//18))
    elif icon_type == "bottle":
        draw_rounded_rect(draw, [cx-s//6, cy-s//3, cx+s//6, cy+s//4], s//8, outline=color, width=max(2, s//15))
        draw_rounded_rect(draw, [cx-s//8, cy-s//3-s//6, cx+s//8, cy-s//3], s//8, outline=color, width=max(2, s//15))
    elif icon_type == "dumbbell":
        draw.line([cx-s//3, cy, cx+s//3, cy], fill=color, width=max(3, s//12))
        draw_rounded_rect(draw, [cx-s//3-s//10, cy-s//5, cx-s//3+s//10, cy+s//5], s//12, outline=color, width=max(2, s//15))
        draw_rounded_rect(draw, [cx+s//3-s//10, cy-s//5, cx+s//3+s//10, cy+s//5], s//12, outline=color, width=max(2, s//15))
    elif icon_type == "helmet":
        draw.arc([cx-s//3, cy-s//4, cx+s//3, cy+s//4], 180, 0, fill=color, width=max(2, s//15))
        draw.line([cx-s//3, cy, cx+s//3, cy], fill=color, width=max(2, s//15))
    elif icon_type == "rope":
        draw.ellipse([cx-s//3, cy-s//4, cx+s//3, cy+s//4], outline=color, width=max(2, s//15))
        draw.line([cx-s//3, cy, cx+s//3, cy], fill=color, width=max(2, s//15))
    elif icon_type == "racket":
        draw.ellipse([cx-s//4, cy-s//3, cx+s//4, cy+s//6], outline=color, width=max(2, s//15))
        draw.line([cx, cy+s//6, cx, cy+s//3], fill=color, width=max(2, s//12))
    elif icon_type == "tent":
        draw.polygon([(cx, cy-s//3), (cx-s//2, cy+s//3), (cx+s//2, cy+s//3)], outline=color, width=max(2, s//15))
        draw.line([cx, cy-s//3, cx, cy+s//3], fill=color, width=max(1, s//20))
    elif icon_type == "serum":
        draw_rounded_rect(draw, [cx-s//8, cy-s//3, cx+s//8, cy+s//6], s//8, outline=color, width=max(2, s//15))
        draw.line([cx, cy+s//6, cx, cy+s//4], fill=color, width=max(1, s//20))
        # Droplet shape for serum
        r = s // 10
        draw.ellipse([cx-r, cy-s//6-r//2, cx+r, cy-s//6+r//2], fill=color)
        draw.polygon([(cx-r, cy-s//6), (cx, cy-s//6-r), (cx+r, cy-s//6)], fill=color)
    elif icon_type == "cream":
        draw_rounded_rect(draw, [cx-s//5, cy-s//6, cx+s//5, cy+s//4], s//10, outline=color, width=max(2, s//15))
        draw_rounded_rect(draw, [cx-s//6, cy-s//3, cx+s//6, cy-s//6], s//8, outline=color, width=max(2, s//15))
    elif icon_type == "hair":
        draw_rounded_rect(draw, [cx-s//5, cy-s//6, cx+s//5, cy+s//4], s//10, outline=color, width=max(2, s//15))
        draw.arc([cx-s//6, cy-s//3, cx+s//6, cy], 180, 0, fill=color, width=max(2, s//15))
    elif icon_type == "moisturizer":
        draw_rounded_rect(draw, [cx-s//5, cy-s//6, cx+s//5, cy+s//4], s//10, outline=color, width=max(2, s//15))
        # Pump top for moisturizer
        draw.line([cx, cy-s//6, cx, cy-s//6-s//8], fill=color, width=max(2, s//12))
        draw.line([cx-s//10, cy-s//6-s//8, cx+s//10, cy-s//6-s//8], fill=color, width=max(2, s//12))
    elif icon_type == "brushes":
        draw_rounded_rect(draw, [cx-s//6, cy-s//3, cx+s//6, cy+s//3], s//10, outline=color, width=max(2, s//15))
        for i in range(5):
            x = cx - s//8 + i * s//20
            draw.line([x, cy-s//3, x, cy-s//4], fill=color, width=max(1, s//25))
    elif icon_type == "toothbrush":
        draw_rounded_rect(draw, [cx-s//12, cy-s//4, cx+s//12, cy+s//4], s//8, outline=color, width=max(2, s//15))
        draw.line([cx, cy+s//4, cx, cy+s//3], fill=color, width=max(2, s//12))
    elif icon_type == "perfume":
        draw_rounded_rect(draw, [cx-s//8, cy-s//6, cx+s//8, cy+s//4], s//8, outline=color, width=max(2, s//15))
        draw.line([cx, cy-s//6, cx, cy-s//3], fill=color, width=max(2, s//12))
        draw.line([cx-s//8, cy-s//3, cx+s//8, cy-s//3], fill=color, width=max(2, s//12))
    elif icon_type == "masks":
        draw_rounded_rect(draw, [cx-s//4, cy-s//6, cx+s//4, cy+s//6], s//10, outline=color, width=max(2, s//15))
        draw.ellipse([cx-s//8, cy-s//4, cx+s//8, cy+s//4], outline=color, width=max(1, s//20))
    else:
        # Generic product box
        draw_rounded_rect(draw, [cx-s//3, cy-s//3, cx+s//3, cy+s//3], s//10, outline=color, width=max(2, s//15))


def generate_product_image(product_id, category_id, name, icon_type, shape="rounded_rect"):
    """Generate a single product image."""
    img_size = 400
    img = Image.new('RGB', (img_size, img_size), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    colors = CATEGORY_COLORS.get(category_id, CATEGORY_COLORS[1])
    bg_color = colors['bg_colors'][product_id % len(colors['bg_colors'])]
    accent = colors['accent']
    icon_color = colors['icon_color']

    # Background
    draw.rectangle([0, 0, img_size, img_size], fill=bg_color)

    # Subtle gradient overlay
    for i in range(img_size):
        alpha = int(30 * (i / img_size))
        r = min(255, bg_color[0] + alpha)
        g = min(255, bg_color[1] + alpha)
        b = min(255, bg_color[2] + alpha)
        draw.line([(0, i), (img_size, i)], fill=(r, g, b))

    # Decorative circles
    import random
    random.seed(product_id * 42)
    for _ in range(3):
        x = random.randint(0, img_size)
        y = random.randint(0, img_size)
        r = random.randint(40, 120)
        overlay = Image.new('RGBA', (img_size, img_size), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        overlay_draw.ellipse([x-r, y-r, x+r, y+r], fill=(*accent, 25))
        img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
        draw = ImageDraw.Draw(img)

    # Central icon area
    margin = 60
    if shape == "circle":
        draw.ellipse([margin, margin, img_size-margin, img_size-margin], fill=None, outline=(*icon_color, 80), width=2)
    else:
        draw_rounded_rect(draw, [margin, margin, img_size-margin, img_size-margin], 30, outline=(*icon_color, 60), width=2)

    # Draw the product icon
    draw_icon(draw, icon_type, img_size//2, img_size//2 - 10, 120, icon_color)

    # Product name at bottom
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
        small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except:
        font = ImageFont.load_default()
        small_font = font

    # Short name for display
    short_name = name[:20]
    bbox = draw.textbbox((0, 0), short_name, font=font)
    text_w = bbox[2] - bbox[0]
    draw.text(((img_size - text_w) // 2, img_size - 55), short_name, fill=icon_color, font=font)

    # Category label
    cat_names = {1: "ELECTRONICS", 2: "CLOTHING", 3: "BOOKS", 4: "HOME", 5: "SPORTS", 6: "BEAUTY"}
    cat_label = cat_names.get(category_id, "")
    bbox = draw.textbbox((0, 0), cat_label, font=small_font)
    text_w = bbox[2] - bbox[0]
    draw.text(((img_size - text_w) // 2, img_size - 30), cat_label, fill=(*accent,), font=small_font)

    # Save
    filepath = os.path.join(OUTPUT_DIR, f'product_{product_id}.jpg')
    img.save(filepath, 'JPEG', quality=85)
    return filepath


def generate_favicon():
    """Generate a favicon for the store."""
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Purple gradient circle
    draw.ellipse([4, 4, 60, 60], fill=(124, 58, 237))
    draw.ellipse([8, 8, 56, 56], fill=(139, 92, 246))

    # "L" letter for Luxora
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except:
        font = ImageFont.load_default()
    draw.text((16, 12), "L", fill=(255, 255, 255), font=font)

    # Save as ICO
    favicon_path = os.path.join(os.path.dirname(__file__), 'static', 'img', 'favicon.ico')
    img.save(favicon_path, 'ICO', sizes=[(32, 32), (64, 64)])

    # Also save as PNG for modern browsers
    png_path = os.path.join(os.path.dirname(__file__), 'static', 'img', 'favicon.png')
    img.save(png_path, 'PNG')

    # Apple touch icon
    apple_img = Image.new('RGBA', (180, 180), (0, 0, 0, 0))
    apple_draw = ImageDraw.Draw(apple_img)
    apple_draw.ellipse([10, 10, 170, 170], fill=(124, 58, 237))
    apple_draw.ellipse([20, 20, 160, 160], fill=(139, 92, 246))
    try:
        apple_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 100)
    except:
        apple_font = font
    bbox = apple_draw.textbbox((0, 0), "L", font=apple_font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    apple_draw.text(((180 - tw) // 2, (180 - th) // 2 - 5), "L", fill=(255, 255, 255), font=apple_font)
    apple_path = os.path.join(os.path.dirname(__file__), 'static', 'img', 'apple-touch-icon.png')
    apple_img.save(apple_path, 'PNG')

    print(f"Favicon saved to {favicon_path}")
    print(f"Apple touch icon saved to {apple_path}")


if __name__ == '__main__':
    print("Generating product images...")
    for pid, cat_id, name, icon, shape in PRODUCTS:
        path = generate_product_image(pid, cat_id, name, icon, shape)
        print(f"  Generated: product_{pid}.jpg")
    print(f"\nTotal: {len(PRODUCTS)} product images generated in {OUTPUT_DIR}")

    print("\nGenerating favicon...")
    generate_favicon()
    print("\nDone!")
