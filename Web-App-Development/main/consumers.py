import json
import base64
import cv2
import numpy as np
from channels.generic.websocket import AsyncWebsocketConsumer
from ultralytics import YOLO
from asgiref.sync import sync_to_async
import os
import time
from WRIST_POSE_ESTIMATION.settings import BASE_DIR

# تحميل النموذج مرة واحدة فقط
model_path = os.path.join(BASE_DIR, 'main/best.pt')
model = YOLO(model_path)

def calculate_angle(p1, p2, p3):
    """حساب الزاوية بين ثلاث نقاط"""
    try:
        """ تحويل النقاط إلى متجهات """
        v1 = np.array([p1[0] - p2[0], p1[1] - p2[1]])
        v2 = np.array([p3[0] - p2[0], p3[1] - p2[1]])
        
        """ حساب طول كل متجه """
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)
        
        if norm1 == 0 or norm2 == 0: return 0
        
        """ تحويل المتجهات إلى متجهات وحدة """
        unit_v1 = v1 / norm1
        unit_v2 = v2 / norm2

        """ حساب الجداء النقطي """
        dot_product = np.dot(unit_v1, unit_v2)
        
        """ حساب الزاوية """
        angle = np.arccos(np.clip(dot_product, -1.0, 1.0))
        return np.degrees(angle)
    except:
        return 0



class BasicWristPoseEstimationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            image_b64 = data.get('image')
            exercise = data.get('exercise')

            print(exercise)

            EXERCISES = {
                1: {"name": "Wrist Flexion",   "min": 30,  "max": 80},
                2: {"name": "Wrist Extension", "min": 100, "max": 160},
            }

            exercise_data = EXERCISES.get(exercise, EXERCISES[1])

            if not image_b64:
                await self.send(json.dumps({'error': 'No image'}))
                return

            # decode image
            image_bytes = base64.b64decode(image_b64)
            np_arr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            if frame is None:
                await self.send(json.dumps({'error': 'Invalid image'}))
                return

            # 🔥 نفس السكريبت
            # frame = self.enhance(frame)

            angle = 0
            label = "لا يوجد يد"

            results = model(frame, conf=0.5, verbose=False, device='cuda')
            # results = model(frame, conf=0.5, verbose=False, device='cpu')

            for r in results:
                if r.keypoints is None:
                    continue

                xy = r.keypoints.xy
                if xy.shape[0] == 0 or xy.shape[1] < 3:
                    continue

                kpts = xy[0].cpu().numpy()

                angle = self.calc_angle(kpts[0], kpts[1], kpts[2])
                in_range = exercise_data["min"] <= angle <= exercise_data["max"]

                color = (0, 200, 0) if in_range else (0, 0, 220)
                label = "صحيحة" if in_range else "خاطئة"

                # رسم
                for pt in kpts:
                    cv2.circle(frame, tuple(pt.astype(int)), 6, color, -1)

                cv2.line(frame, tuple(kpts[0].astype(int)), tuple(kpts[1].astype(int)), (255,255,255), 2)
                cv2.line(frame, tuple(kpts[1].astype(int)), tuple(kpts[2].astype(int)), (255,255,255), 2)

                # HUD
                # cv2.putText(frame, exercise_data["name"], (15,30),
                #             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)

                # cv2.putText(frame, f"Angle: {int(angle)}", (15,60),
                #             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

                # cv2.putText(frame, label, (15,90),
                #             cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

            # encode
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 100])
            processed_b64 = base64.b64encode(buffer).decode('utf-8')

            await self.send(json.dumps({
                'processed_image': processed_b64,
                'angle': int(angle),
                'label': label
            }))

        except Exception as e:
            await self.send(json.dumps({'error': str(e)}))
    
    def enhance(self, frame):
        frame = cv2.convertScaleAbs(frame, alpha=1.1, beta=10)
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(l)
        frame = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
        return cv2.GaussianBlur(frame, (3, 3), 0)

    def calc_angle(self, p1, p2, p3):
        v1, v2 = p1 - p2, p3 - p2
        n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
        if n1 == 0 or n2 == 0:
            return 0.0
        return float(np.degrees(np.arccos(np.clip(np.dot(v1/n1, v2/n2), -1, 1))))

class PremiumWristPoseEstimationConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        await self.accept()

        # STATE
        self.total_frames = 0
        self.correct_frames = 0
        self.reps = 0
        self.was_in_range = False
        self.start_time = time.time()

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)

            EXERCISES = {
                1: {"name": "Wrist Flexion",   "min": 30,  "max": 80},
                2: {"name": "Wrist Extension", "min": 100, "max": 160},
            }

            image_b64 = data.get('image')
            exercise_id = data.get('exercise')
            print(exercise_id)
            exercise = EXERCISES.get(exercise_id)

            if not image_b64:
                await self.send(json.dumps({'error': 'No image'}))
                return

            # decode
            image_bytes = base64.b64decode(image_b64)
            np_arr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            if frame is None:
                await self.send(json.dumps({'error': 'Invalid image'}))
                return

            # تحسين الأداء
            # frame = cv2.resize(frame, (320, 240))

            angle = 0
            label = "No hand"
            feedback = "No detection"
            in_range = False

            results = model(frame, conf=0.5, verbose=False, device='cuda')

            detected = False

            for r in results:
                if r.keypoints is None:
                    continue

                xy = r.keypoints.xy
                if xy.shape[0] == 0 or xy.shape[1] < 3:
                    continue

                kpts = xy[0].cpu().numpy()

                angle = self.calc_angle(kpts[0], kpts[1], kpts[2])
                in_range = exercise["min"] <= angle <= exercise["max"]

                color = (0, 255, 0) if in_range else (0, 0, 220)
                
                for pt in kpts:
                    cv2.circle(frame, tuple(pt.astype(int)), 8, color, -1)
                    cv2.circle(frame, tuple(pt.astype(int)), 10, (255, 255, 255), 1)
                cv2.line(frame, tuple(kpts[0].astype(int)), tuple(kpts[1].astype(int)), (255, 255, 255), 2)
                cv2.line(frame, tuple(kpts[1].astype(int)), tuple(kpts[2].astype(int)), (255, 255, 255), 2)

                detected = True

                # tracking
                self.total_frames += 1
                if in_range:
                    self.correct_frames += 1

                if in_range and not self.was_in_range:
                    self.reps += 1

                self.was_in_range = in_range

                # label + feedback
                if in_range:
                    label = "صحيحة"
                    feedback = "ثبت الوضعية"
                elif angle < exercise["min"]:
                    label = "خاطئة"
                    feedback = "زيد افتح يدك"
                else:
                    label = "خاطئة"
                    feedback = "نقص الزاوية"

            if not detected:
                self.was_in_range = False

            # stats
            elapsed = time.time() - self.start_time

            accuracy = (
                (self.correct_frames / self.total_frames) * 100
                if self.total_frames > 0 else 0
            )

            # 🔥 progress bar data (هذا المهم)
            progress = {
                "value": min(angle, 180),     # current angle
                "min": exercise["min"],       # target start
                "max": exercise["max"],       # target end
                "range_max": 180              # full scale
            }

            # encode image (اختياري)
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 100])
            processed_b64 = base64.b64encode(buffer).decode('utf-8')

            await self.send(json.dumps({
                "processed_image": processed_b64,
                "angle": int(angle),
                "label": label,
                "feedback": feedback,
                "accuracy": round(accuracy, 1),
                "reps": self.reps,
                "time": int(elapsed),

                # 👇 هذا اللي تحتاجه في frontend
                "progress": progress
            }))

        except Exception as e:
            await self.send(json.dumps({'error': str(e)}))

    def calc_angle(self, p1, p2, p3):
        v1, v2 = p1 - p2, p3 - p2
        n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)

        if n1 == 0 or n2 == 0:
            return 0.0

        return float(np.degrees(
            np.arccos(np.clip(np.dot(v1/n1, v2/n2), -1, 1))
        ))