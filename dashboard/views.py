# imports
from django.views.generic import View
from django.shortcuts import render, redirect
from django.contrib import messages
from tempfile import NamedTemporaryFile
from dashboard.openai_service import OpenAIService
from django.http import JsonResponse
from rest_framework import status
import os
from .serializers import TranscriptionSerializer
from django.db.models import Q
import mimetypes
from django.utils import timezone
import json
from django.db.models import Count

# models
from dashboard.models import Transcription, Tag


class DashboardView(View):
    open_ai = OpenAIService()

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            context = {}
            return render(request, "dashboard/dashboard.html", context=context)
        return redirect("users:login")

    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.email_verified:
                if (
                    request.user.transcribe_count >= 3
                    and request.user.is_subscribed == False
                ):
                    return JsonResponse(
                        {
                            "data": {},
                            "message": "Please subscribe to our plans, your free trial is ended.",
                        },
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )

                # Calculate the datetime for last 6 hours ago
                time = timezone.now() - timezone.timedelta(hours=6)

                # Count the number of entries for the given user within the last 6 hours
                entry_count = Transcription.objects.filter(
                    user=request.user, created_at__gte=time
                ).count()

                if entry_count >= 6:
                    return JsonResponse(
                        {
                            "data": {},
                            "message": "Cool down in progress, please try later.",
                        },
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )

                url = request.POST.get("url", None)
                file = request.FILES.get("file", None)
                temp_file_path = None
                if file:
                    # Check if the file is an audio or video file
                    allowed_types = ["audio", "video"]
                    file_type, encoding = mimetypes.guess_type(file.name)
                    if not any(
                        file_type.startswith(audio_type) for audio_type in allowed_types
                    ):
                        return JsonResponse(
                            {
                                "data": {},
                                "message": "Only audio and video files are allowed!",
                            },
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        )
                    with NamedTemporaryFile(delete=False) as temp_file:
                        temp_file_path = temp_file.name
                        temp_file.write(file.read())
                        temp_file.seek(0)
                data = self.open_ai.transcribe(
                    url, temp_file_path, user_id=request.user.id
                )

                if data:
                    transcription = Transcription.objects.get(id=data)
                    # transcription.duration = covert_time_into_seconds(transcription.duration)
                    serializer = TranscriptionSerializer(transcription)
                    return JsonResponse(
                        {"data": serializer.data}, status=status.HTTP_200_OK
                    )
                return JsonResponse(
                    {
                        "data": {},
                        "message": "The video you have supplied is either an unsupported video format, is on an unsupported platform, or is currently unavailable. We are sorry for any inconvenience.",
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            else:
                return JsonResponse(
                    {
                        "data": {},
                        "message": "Your account is not verified. Please visit your mailbox for the verification link.",
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
        return redirect("users:login")


class VideoView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            query = Q(user=request.user)
            title = request.GET.get("title")
            # search by title if the value is not none
            if title is not None:
                query &= Q(title__icontains=title)
            transcription_qs = Transcription.objects.filter(query)
            context = {
                "data": transcription_qs,
            }
            return render(request, "dashboard/videos.html", context)
        return redirect("users:login")


class VideoDetailView(View):
    def get(self, request, id, *args, **kwargs):
        if request.user.is_authenticated:
            video = Transcription.objects.filter(id=id).first()

            if video:
                context = {
                    "video": video,
                }
                return render(request, "dashboard/video-detail.html", context=context)
            else:
                return redirect("dashboard:dashboard")
        return redirect("users:login")


class VideoDeleteView(View):
    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            video_id = request.POST["video_id"]
            video = Transcription.objects.filter(id=video_id, user=request.user).first()
            if video:
                video.delete()
                messages.success(request, "Your video is deleted successfully.")
                return redirect("dashboard:videos")
            else:
                messages.error(request, "Invalid action")
                return redirect("dashboard:dashboard")
        return redirect("users:login")


class TagView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            name = request.GET.get("name")
            # search by title if the value is not none
            if name is not None:
                tags = Tag.objects.filter(
                    user=request.user, name__icontains=name
                ).annotate(transcription_count=Count("transcription_tags"))
            else:
                tags = Tag.objects.filter(user=request.user).annotate(
                    transcription_count=Count("transcription_tags")
                )
            context = {"tags": tags}
            return render(request, "dashboard/tags.html", context=context)
        return redirect("users:login")

    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.email_verified:
                old_tags = json.loads(request.POST.get("old_tags"))
                new_tags = json.loads(request.POST.get("new_tags"))
                deleted_tags = json.loads(request.POST.get("deleted_tags"))
                transcription_id = json.loads(request.POST.get("transcription_id"))
                transcription = Transcription.objects.filter(
                    id=transcription_id
                ).first()

                for i in new_tags:
                    if i:
                        if Tag.objects.filter(
                            name__icontains=i, user=request.user
                        ).exists():
                            tag = Tag.objects.filter(
                                name__icontains=i, user=request.user
                            ).first()
                        else:
                            tag = Tag.objects.create(name=i, user=request.user)
                        transcription.tags.add(tag)

                for i in deleted_tags:
                    if i and Tag.objects.filter(id=i, user=request.user).exists():
                        tag = Tag.objects.filter(id=i, user=request.user).first()
                        if tag:
                            transcription.tags.remove(tag)
                            tag.delete()

                if old_tags:
                    for tag_id, tag_value in old_tags.items():
                        if (
                            tag_id
                            and Tag.objects.filter(
                                id=tag_id, user=request.user
                            ).exists()
                        ):
                            Tag.objects.filter(id=tag_id, user=request.user).update(
                                name=tag_value
                            )

                return JsonResponse(
                    {
                        "data": {},
                        "message": "Tags are updated successfully!",
                    },
                    status=status.HTTP_200_OK,
                )
            else:
                return JsonResponse(
                    {
                        "data": {},
                        "message": "Your account is not verified. Please visit your mailbox for the verification link.",
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )


class TagVideosView(View):
    def get(self, request, id, *args, **kwargs):
        if request.user.is_authenticated:
            tag = Tag.objects.get(id=id, user=request.user)
            # Get all videos associated with the specific tag
            videos_with_tag = tag.transcription_tags.all()
            context = {"tag": tag, "videos": videos_with_tag}
            return render(request, "dashboard/tag-videos.html", context=context)
        return redirect("users:login")


class AccountView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            context = {}
            return render(request, "dashboard/account.html", context=context)
        return redirect("users:login")


class SettingView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            context = {}
            return render(request, "dashboard/setting.html", context=context)
        return redirect("users:login")
