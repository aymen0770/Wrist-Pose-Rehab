from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path('ws/wrist-pose-estimation/', consumers.BasicWristPoseEstimationConsumer.as_asgi()),
    path('ws/premium-wrist-pose-estimation/', consumers.PremiumWristPoseEstimationConsumer.as_asgi()),
]