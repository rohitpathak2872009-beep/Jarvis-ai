# JARVIS AI starter
Android voice assistant + Gemini backend. This is a starter, not a finished autonomous agent.
It supports voice input, spoken replies, chat, code proposals, and an explicit approval step
before proposed code is saved. It never executes generated code.

## Setup
1. Create a Gemini API key in Google AI Studio.
2. Deploy `backend/` on an HTTPS Python host. Set server environment variables
   `GEMINI_API_KEY` and `JARVIS_API_TOKEN` (a long random secret).
3. In Android Studio, create `local.properties`:
   `sdk.dir=/path/to/Android/Sdk`
   `JARVIS_API_BASE_URL=https://YOUR-BACKEND`
   `JARVIS_API_TOKEN=YOUR_LONG_RANDOM_TOKEN`
4. Open/sync this project in Android Studio. Generate the Gradle wrapper using
   Android Studio's Gradle wrapper task, then commit wrapper files.
5. Upload to GitHub. Add Actions variable `JARVIS_API_BASE_URL` and secret
   `JARVIS_API_TOKEN`, then run Actions -> Build JARVIS APK.

Keep Gemini API key only on the backend. Never commit secrets. Free hosting has quotas
and may sleep. Speech recognition languages depend on the Android phone.
