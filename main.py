#!/urs/bin/python
import os
import openai
import validators
from datetime import date
from pytube import YouTube
from moviepy.editor import *

openai.api_key = os.getenv("OPENAI_API_KEY") # OpenAI API key for testing

def _createNote(content, title, summary, defaulttag): # Creates a txt file with summarised output contents to display functionality
	file = open(f'notes/{title}.md', 'w')
	file.write("#### Date made: " + str(date.today()) + f"\n#### Hashtags: {str(defaulttag)} " + "\n### Content summary:\n" + str(summary) + "\n### Content/transcription:\n" + str(content))


def _videoConfirm(location):
	if validators.url(str(location)) == True: # Confirms that the inputted link is a valid link
		print("Link confirmed.")
		return 1
	elif location.endswith('.mp3') == True: # If the input ends with .mp3, its a local file, and attempts to confirm that
		if os.path.exists(location) == False:
			print("Error in in file link or local path.") # Local path is not found
			return 3
		else:
			print("Local file path found.") # Local path is identified
			return 2
	elif location.endswith('.mp4') == True: # If the input ends with .mp4, its a local file, and attempts to confirm that
		if os.path.exists(location) == False:
			print("Error in in file link or local path.") # Local path is not found
			return 3
		else:
			print("Local file path found.") # Local path is identified
			return 2
	else:
		print("Error in in link or local path.") # Error catch
		return 3


def VideoTranscribe(): # Transcription module
	while True:
		_location = input("\nInput a YouTube link or local file video path to transcribe: ")
		_d = _videoConfirm(_location) # Passes the input to the previous link confirmation function
		if _d == 3:
			continue # Link is incorrect, as returning 3 is the error code
		if _d == 2: # Local file, so no download needed
			title = input("Input the title for the saved note containing the summary of the video: ") # Custom title

			print("\nStarting video transcription...")

			# Gets the transcript using OpenAI

			l = VideoFileClip(str(_location))
			l.audio.write_audiofile('Download_Temp/temp.mp3')

			with open('Download_Temp/temp.mp3', "rb") as audio_file:
				transcript = openai.Audio.transcribe(
					file=audio_file,
					model="whisper-1",
					response_format="text",
					language="en"
				)

			os.remove('Download_Temp/temp.mp3') # Remove the temp file used for transcription

			# Summarises the transcript

			contentSummary = openai.ChatCompletion.create(model="gpt-3.5-turbo",
			messages=[{"role": "user",
			"content": f"Summarise the video based off the script. Address the key points, clearly define them, and format it into an orderly format that can be easily read. Utilise markdown formatting, namely for lists (include a space after each point if utilising dot points in response to format for markdown): {transcript}"}])

			savedTitle = "VIDEO - " + title

			# Allows for the user to create custom tags for the video

			_defaulttags = input(
				"Enter a default classification tag for your saved note, without the # at the start (press enter to continue without any): ")
			defaulttags = ''
			if _defaulttags != '':
				dt = _defaulttags.strip(' ').strip(
					'#')
				defaulttags = f'#{dt}'

			# Create a note, for displaying functionality sake, containing transcript, summary, etc

			_createNote(transcript, savedTitle, contentSummary.choices[0].message.content, defaulttags)
			print("Video transcribed and saved successfully!\n")
			print("\n" + "-" * 50 + "\n")

			return

		if _d == 1: # For online videos such as YouTube, needs to download it

			# Download the file from the link supplied earlier

			location = _location
			data = YouTube(location)
			audio = data.streams.first()
			audio.download(output_path='Download_Temp', filename=f'Temp.mp3')

			print("Downloading... Please wait.\n")

			with open(f"Download_Temp/Temp.mp3", "rb") as audio_file:
				transcript = openai.Audio.transcribe(
					file=audio_file,
					model="whisper-1",
					response_format="text",
					language="en"
				)

			os.remove(f"Download_Temp/Temp.mp3")

			# Summarises the content using OpenAI

			contentSummary = openai.ChatCompletion.create(model="gpt-3.5-turbo",
			messages=[{"role": "user",
			"content": f"Summarise the video based off the script. Address the key points, clearly define them, and format it into an orderly format that can be easily read: {transcript}"}])

			# Option to create custom title

			title = input("Input the title for the saved note containing the summary of the video (press enter to use origianl title): ")
			if title == "":
				title = data.title
			savedTitle = "VIDEO - " + title

			# Option to add tags

			_defaulttags = input("Enter a default classification tag for your saved note, without the # at the start (press enter to continue without any): ")
			defaulttags = ''
			if _defaulttags != '':
				dt = _defaulttags.strip(' ').strip(
					'#')
				defaulttags = f'#{dt}'

			# Create note to display functionality of script

			_createNote(transcript, savedTitle, contentSummary.choices[0].message.content, defaulttags)
			print("Video transcribed and saved successfully!\n")
			print("\n" + "-" * 50 + "\n")

			return

while True:
		VideoTranscribe() # Entry into the program

