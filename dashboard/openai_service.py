# imports
from django.conf import settings
from django.core.files.base import ContentFile
from pytube import YouTube
import os
import tempfile
from moviepy.editor import VideoFileClip
from PIL import Image
from openai import OpenAI
from django.core.files import File
import requests
import markdown

# models
from .models import Transcription
from users.models import User


class OpenAIService:
    def __init__(self):
        self.client = OpenAI(api_key=settings.API_KEY)

    def format_duration(self, seconds):
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remaining_seconds = seconds % 60

        # Incorporating the logic of add_leading_zero directly
        hours_str = "0" + str(hours) if hours < 10 else str(hours)
        minutes_str = "0" + str(minutes) if minutes < 10 else str(minutes)
        remaining_seconds_str = (
            "0" + str(int(remaining_seconds))
            if remaining_seconds < 10
            else str(int(remaining_seconds))
        )

        return f"{hours_str}:{minutes_str}:{remaining_seconds_str}"

    def download_video(self, url=None):
        if url:
            # Download video using pytube
            youtube = YouTube(url)
            audio = youtube.streams.filter(only_audio=True).first()

            # Create a file in the Django base directory
            django_base_dir = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            temp_file_path = os.path.join(django_base_dir, "audio_temp.mp3")

            # Download audio stream to the Django base directory
            audio.download(output_path=django_base_dir, filename="audio_temp.mp3")

            return temp_file_path

    def transcribe(self, url=None, temp_file_path=None, user_id=None):
        # try:
        if url:
            audio_file_path = self.download_video(url)
            youtube = YouTube(url)

            # Get video duration in seconds
            duration = youtube.length

            # Get thumbnail URL
            thumbnail_url = youtube.thumbnail_url

            # Download thumbnail into a temporary file
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_thumb:
                response = requests.get(thumbnail_url)
                temp_thumb.write(response.content)

                # Set the path for the thumbnail image
                thumbnail_path = temp_thumb.name

                # Convert the thumbnail to a Django File object
                with open(thumbnail_path, "rb") as image_file:
                    django_image = ContentFile(image_file.read())
                    django_image.name = os.path.basename(thumbnail_path)

        elif temp_file_path:
            # Create a temporary file for audio
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
                audio_file_path = temp_file.name

                # Load the video file
                l = VideoFileClip(str(temp_file_path))

                # Get the duration of the video in seconds
                duration = l.duration

                # Get a thumbnail from the video
                thumbnail = l.get_frame(10)

                # Save the thumbnail to a temporary file
                with tempfile.NamedTemporaryFile(
                    suffix=".png", delete=False
                ) as temp_thumb:
                    thumbnail_path = temp_thumb.name
                    Image.fromarray(thumbnail).save(thumbnail_path)
                    # Open the file in binary mode
                    image_file = open(thumbnail_path, "rb")
                    # Create a Django Image instance from the file
                    django_image = ContentFile(image_file.read())
                    django_image.name = os.path.basename(thumbnail_path)

                # Write the audio from the video to the temporary file
                l.audio.write_audiofile(audio_file_path)

                # Close the video_clip to release resources
                l.close()
            os.remove(temp_file_path)

        # Transcribe audio using OpenAI
        with open(audio_file_path, "rb") as audio_file:
            response = self.client.audio.transcriptions.create(
                file=audio_file,
                model="whisper-1",
                response_format="text",
                language="en",
            )
            transcription_text = response
        # print("textttttt", response)
        # Close the file to release resources
        audio_file.close()

        title = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "user",
                    "content": f"provide me a title based on: {transcription_text}",
                },
            ],
            temperature=0,  # Set temperature to 0 for strict output
            max_tokens=500,  # Adjust max tokens based on your desired response length
        )

        content_summary = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "user",
                    "content": f"Summarise the video based off the script. Do not include title. Address the key points, clearly define them, and format it into an orderly format that can be easily read. Utilise markdown formatting, namely for lists (include a space after each point if utilising dot points in response to format for markdown): {transcription_text}",
                },
            ],
            temperature=0,  # Set temperature to 0 for strict output
            max_tokens=500,  # Adjust max tokens based on your desired response length
        )

        # print("content_summary", content_summary)

        user = User.objects.get(id=user_id)
        duration = self.format_duration(int(duration))

        summary = content_summary.choices[0].message.content
        title = title.choices[0].message.content

        # applying markdown
        summary = markdown.markdown(summary)

        transcription = Transcription.objects.create(
            user=user,
            title=title,
            youtube_link=url,
            image=django_image,
            transcription=transcription_text,
            summary=summary,
            duration=duration,
        )

        user.transcribe_count = user.transcribe_count + 1
        user.save()

        # Remove temporary files
        os.remove(audio_file_path)
        image_file.close()
        os.remove(thumbnail_path)
        return transcription.id

    # except Exception as ex:
    #     return None
