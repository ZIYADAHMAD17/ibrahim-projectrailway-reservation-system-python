# WalkieTalkie 🎙️

A premium, full-stack real-time communication app powered by Firebase.

## Features
- **Push-to-Talk (PTT):** Hold the main button to record and send voice messages instantly.
- **Auto-Play:** Received messages play automatically without user interaction.
- **AI Voice (TTS):** Text messages sent to Firestore are automatically converted to AI voice via Cloud Functions.
- **Background Playback:** Support for Media Session API and PWA service worker for lock-screen controls.
- **Minimalist Design:** Bright yellow theme with Apple-style rounded cards and circular buttons.

## Tech Stack
- **Frontend:** Vanilla HTML/CSS/JS (PWA compatible)
- **Icons:** Lucide Icons
- **Backend:** Firebase (Auth, Firestore, Storage, Cloud Functions)
- **TTS:** Google Cloud Text-to-Speech

## Setup Instructions

### 1. Firebase Project Setup
1. Create a project in the [Firebase Console](https://console.firebase.google.com/).
2. Enable **Anonymous Authentication**.
3. Create a **Firestore Database** (start in test mode or use provided `firestore.rules`).
4. Enable **Cloud Storage** (use provided `storage.rules`).
5. Register a Web App and copy the `firebaseConfig` into `app.js`.

### 2. Cloud Functions (TTS)
1. Initialize Firebase Functions in the project directory:
   ```bash
   firebase init functions
   ```
2. Copy the content of `functions/index.js` to your functions directory.
3. Install dependencies:
   ```bash
   cd functions
   npm install @google-cloud/text-to-speech @google-cloud/storage
   ```
4. Deploy:
   ```bash
   firebase deploy --only functions
   ```

### 3. Local Development
Simply open `index.html` in a web browser. For full PTT and audio features, use a local server (e.g., Live Server or `npx serve .`) to enable `getUserMedia` over localhost.

## Project Structure
- `index.html`: Core structure and app shell.
- `style.css`: Design system and layout.
- `app.js`: Real-time logic, audio recording, and Firebase integration.
- `service-worker.js`: Background process for PWA and messaging.
- `functions/index.js`: Backend logic for AI voice conversion.
- `firestore.rules` & `storage.rules`: Security configuration.

## Design
The UI follows the strict requirement of a bright yellow background (`#FFD400`), a white floating card, and circular action buttons. The primary focus is the large PTT button at the bottom center.
