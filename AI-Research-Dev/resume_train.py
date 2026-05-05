from ultralytics import YOLO

if __name__ == '__main__':

    model = YOLO(r'D:\Wrist Pose Estimation\runs\wrist_3pts_rehab\weights\last.pt')

    model.train(
        resume=True,
        batch=16,
        workers=2
    )