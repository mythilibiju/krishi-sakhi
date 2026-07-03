# Krishi Sakhi 

A Streamlit-based farming assistant built for Smart India Hackathon 2025 .

**Problem Statement:** AI-Powered Personal Farming Assistant for Kerala Farmers

Krishi Sakhi is meant to be a personal digital companion for Kerala farmers — helping with crop planning, weather-based advisories, government scheme discovery, pest detection, and more, with a focus on being simple enough for low-literacy and Malayalam-speaking users.

This is a hackathon prototype, so a lot of the "smart" features (pest detection, voice parsing, weather data) currently run on sample/mock data. The idea is to demonstrate the concept end-to-end, not to be production-ready.

## Features

- **Crop Calendar** – pick a crop and sowing date, get a fertilizer schedule, irrigation advice, and expected harvest date
- **Weather & Farming** – district-wise weather with farming recommendations (spray/irrigate/avoid field work etc.)
- **Government Schemes** – searchable/filterable list of central and state farming schemes, with CSV upload and export
- **Farmer Suite** – soil pH + type based crop advisor, crop guidelines, a demo disease detector, activity logging, and harvest estimation
- **Audio Input** – upload or record a voice note in Malayalam/English/Hindi and extract crop, soil, location, and sowing date using Whisper
- **Store** – simple marketplace tab for farmers to list produce for sale
- **Pest Detection** – upload a leaf image and get a (simulated) pest/disease diagnosis with advice

## Tech Stack

- **Frontend/App:** Streamlit
- **Data handling:** Pandas
- **Voice transcription:** OpenAI Whisper
- **Image handling:** Pillow

This is the hackathon prototype stack. A production version would move to React/Angular + Django/FastAPI + PostgreSQL/MongoDB, with AWS/Twilio for hosting and SMS/IVR notifications.

## Running Locally

Run the app:

```bash
streamlit run app.py
```


## Notes

- Login/signup is currently in-memory only (session state) — no persistence, no real auth.
- Weather and scheme data are sample datasets embedded in the code; CSV upload is supported for schemes.
- Pest/disease detection is randomly simulated for demo purposes — it isn't running a real model on the uploaded image yet.
- Whisper's `small` model is used for transcription, so first run may take a bit to download.
