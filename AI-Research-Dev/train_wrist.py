from ultralytics import YOLO
import torch

if __name__ == '__main__':

    data_path = r'D:\Wrist Pose Estimation\dataset\data.yaml'
    model = YOLO('yolov8s-pose.yaml') 

    model.train(
        data=data_path,
        epochs=100,              
        imgsz=640,               
        batch=32,                
        device=0,                
        workers=4,               
        project='D:/Wrist Pose Estimation/runs',
        name='wrist_3pts_rehab',  
        exist_ok=True,           
        optimizer='SGD',         
        lr0=0.01,                
        amp=True                
    )

    print("Train Finished")