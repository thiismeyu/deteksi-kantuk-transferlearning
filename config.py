# -*- coding: utf-8 -*-

# =============================
# MODEL CONFIG
# =============================
IMG_SIZE = (96, 96)
NUM_CLASSES = 3
CLASS_NAMES = ["open_eye", "closed_eye", "yawn"]

CONFIDENCE_MIN = 0.5

# =============================
# PERCLOS CONFIG
# =============================
PERCLOS_WINDOW = 30
PERCLOS_THRESHOLD = 0.70
YAWN_THRESHOLD = 2
ALARM_COOLDOWN = 3.0

# =============================
# ROI LANDMARK (OPTIONAL)
# =============================
LEFT_EYE_IDX = [33, 160, 158, 133, 153, 144]
RIGHT_EYE_IDX = [362, 385, 387, 263, 373, 380]
MOUTH_IDX = [61, 185, 40, 39, 37, 267, 269, 270, 409, 291]

ROI_PADDING_EYE = 0.25
ROI_PADDING_MOUTH = 0.35

# =============================
# IMAGE ENHANCEMENT
# =============================
CLAHE_CLIP = 2.0
CLAHE_GRID = (4, 4)