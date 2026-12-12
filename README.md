# Couch.Tools
*A web app for summarising YouTube and other videos, with user accounts and paid subscriptions.*

## Context
Built between 2023 and 2025. I had the idea but could not yet build a full web app at the time, so I saved money from a part-time job and paid a freelancer to build it. It became redundant quickly once video summarisation was built into larger AI products.

## What it does
- Accepts a YouTube or other video link and transcribes the audio using OpenAI's Whisper models
- Generates a text summary of the transcription
- Supports user accounts and recurring subscriptions via Stripe

## Built with
Django, Python, OpenAI API, Stripe, deployed with a Procfile.

## Running it
1. Install dependencies: `pip install -r requirements.txt`
2. Configure the required environment variables
3. Start the development server: `python manage.py runserver`

## Status
No longer running or maintained.
