import json
import math
import threading
import time
from collections import Counter, deque
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

MODEL_FILE = Path(__file__).parent / "models" / "hand_landmarker.task"
SHAPES_FILE = Path(__file__).with_name("hand_shapes.json")
FINGERS = {"index": (6, 8), "middle": (10, 12), "ring": (14, 16), "pinky": (18, 20)}
SHAPES = {
    (): "rock",
    ("index", "middle"): "scissors",
    ("index", "middle", "ring", "pinky"): "paper",
}
READ_SECONDS = 0.4
MIN_STRAIGHT = 0.8
MIN_GAP = 0.06
NEIGHBORS = 5
MIN_VOTES = 4
MIN_EXAMPLES = 10
GREEN = (95, 211, 141)


def distance(a, b):
    return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))


def straightness(points, base):
    bones = sum(distance(points[i], points[i + 1]) for i in range(base, base + 3))
    return distance(points[base], points[base + 3]) / bones if bones else 0


def is_scissors(points):
    index, middle, ring, pinky = (straightness(points, base) for base in (5, 9, 13, 17))
    raised = min(index, middle)
    return raised >= MIN_STRAIGHT and raised - max(ring, pinky) >= MIN_GAP


def classify(points):
    if is_scissors(points):
        return "scissors"
    wrist = points[0]
    up = tuple(
        name
        for name, (joint, tip) in FINGERS.items()
        if distance(points[tip], wrist) > distance(points[joint], wrist)
    )
    return SHAPES.get(up)


def describe(points):
    spots = np.array([(p.x, p.y, p.z) for p in points])
    gaps = np.linalg.norm(spots[:, None] - spots[None], axis=2)
    palm = gaps[0, 9] or 1
    return gaps[np.triu_indices(len(spots), 1)] / palm


class HandShapes:
    def __init__(self, path=SHAPES_FILE):
        self.path = path
        self.learned = None
        if path.exists():
            self.learn(json.loads(path.read_text()))

    def learn(self, examples):
        labels = [move for move, rows in examples.items() for _ in rows]
        self.learned = (np.array([row for rows in examples.values() for row in rows]), labels)

    def save(self, examples):
        plain = {move: [np.round(row, 4).tolist() for row in rows] for move, rows in examples.items()}
        self.path.write_text(json.dumps(plain))
        self.learn(plain)

    def predict(self, points):
        learned = self.learned
        if learned is None:
            return classify(points)
        rows, labels = learned
        nearest = np.argsort(np.linalg.norm(rows - describe(points), axis=1))[:NEIGHBORS]
        move, votes = Counter(labels[i] for i in nearest).most_common(1)[0]
        return move if votes >= MIN_VOTES else None


def pick_move(samples):
    clear = [move for move in samples if move]
    if not clear or len(clear) < len(samples) / 3:
        return None
    move, count = Counter(clear).most_common(1)[0]
    return move if count > len(clear) / 2 else None


def make_detector(mode=vision.RunningMode.VIDEO):
    return vision.HandLandmarker.create_from_options(
        vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(MODEL_FILE)),
            running_mode=mode,
            num_hands=1,
            min_hand_detection_confidence=0.3,
            min_hand_presence_confidence=0.3,
            min_tracking_confidence=0.3,
        )
    )


def draw_hand(frame, points):
    height, width = frame.shape[:2]
    spots = [(int(p.x * width), int(p.y * height)) for p in points]
    for line in vision.HandLandmarksConnections.HAND_CONNECTIONS:
        cv2.line(frame, spots[line.start], spots[line.end], GREEN, 2)
    for spot in spots:
        cv2.circle(frame, spot, 4, (255, 255, 255), -1)


class HandCamera:
    def __init__(self, index=0):
        self.index = index
        self.frame = None
        self.move = None
        self.hand_visible = False
        self.shapes = HandShapes()
        self.recording = None
        self.error = None
        self.samples = deque(maxlen=120)
        self.stopped = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        camera = cv2.VideoCapture(self.index, cv2.CAP_DSHOW)
        try:
            if not camera.isOpened():
                self.error = "Can't open the camera. Is another app using it?"
                return
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            with make_detector() as detector:
                self.watch(camera, detector)
        except Exception as error:
            self.error = f"Camera error: {error}"
        finally:
            camera.release()

    def watch(self, camera, detector):
        start = time.monotonic()
        last_stamp = -1
        while not self.stopped.is_set():
            ok, frame = camera.read()
            if not ok:
                self.error = "The camera stopped sending video."
                return
            now = time.monotonic()
            last_stamp = max(last_stamp + 1, int((now - start) * 1000))
            rgb = cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = detector.detect_for_video(image, last_stamp)
            move = None
            if result.hand_landmarks:
                points = result.hand_world_landmarks[0]
                move = self.shapes.predict(points)
                recording = self.recording
                if recording is not None:
                    recording.append(describe(points))
                draw_hand(rgb, result.hand_landmarks[0])
            self.hand_visible = bool(result.hand_landmarks)
            self.move = move
            self.samples.append((now, move))
            self.frame = rgb

    def read_move(self):
        cutoff = time.monotonic() - READ_SECONDS
        return pick_move([move for when, move in list(self.samples) if when >= cutoff])

    def close(self):
        self.stopped.set()
        self.thread.join(timeout=2)
