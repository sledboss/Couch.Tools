from django.urls import path
from .views import (
    DashboardView,
    VideoView,
    TagView,
    AccountView,
    VideoDetailView,
    SettingView,
    TagVideosView,
    VideoDeleteView,
)

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("videos/", VideoView.as_view(), name="videos"),
    path("video-detail/<int:id>", VideoDetailView.as_view(), name="video_detail"),
    path("video-delete/", VideoDeleteView.as_view(), name="video_delete"),
    path("tags/", TagView.as_view(), name="tags"),
    path("tag-videos/<int:id>", TagVideosView.as_view(), name="tag_videos"),
    path("accounts/", AccountView.as_view(), name="accounts"),
    path("setting/", SettingView.as_view(), name="setting"),
]
