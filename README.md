# 🦾 Wrist-Pose-Rehab: AI-Powered Rehabilitation Monitoring
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25397591.svg)](https://doi.org/10.5281/zenodo.25397591)

This project is a comprehensive system designed to monitor and assist in **wrist rehabilitation** using Computer Vision and Web Technologies. It tracks wrist movements in real-time and provides feedback to patients and healthcare providers.

## 🌟 Key Features
*   **AI Pose Estimation:** Utilizing a custom-trained **YOLOv8** model to track 3 key points on the wrist with high precision.
*   **Web Dashboard:** A full-stack **Django** application for user management, progress tracking, and session visualization.
*   **Real-time Analysis:** Live feedback during rehabilitation exercises using OpenCV.
*   **Performance Metrics:** Detailed analysis of training performance, including loss curves and **mAP (mean Average Precision)**.


| Name | Role |
|------|------|
| ... | ML Engineer & Full-Stack Dev |
| .... | Data Scientist & ML Researcher |
| .... | Backend Engineer |
| Dr. Abderrahmane Khiat| Supervisor/Mentor | 

## 🛠️ Technical Stack
*   **AI/ML:** Python, YOLOv8, OpenCV.
*   **Backend:** Django (Python), SQLite (Development database).
*   **Frontend:** HTML5, CSS3, JavaScript (Websockets for real-time data).
*   **Tools:** Git, GitHub, VS Code, Roboflow (Dataset management).

## 📊 Model Performance
The AI model was trained on a custom dataset specifically curated for wrist positions. 
*   **Baseline Model:** Initial YOLOv8 training.
*   **Optimized Model:** Fine-tuned hyperparameters for better detection of small wrist movements.
