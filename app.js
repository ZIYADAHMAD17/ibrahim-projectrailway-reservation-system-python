// Firebase Configuration
const firebaseConfig = {
    apiKey: "YOUR_API_KEY",
    authDomain: "YOUR_AUTH_DOMAIN",
    projectId: "YOUR_PROJECT_ID",
    storageBucket: "YOUR_STORAGE_BUCKET",
    messagingSenderId: "YOUR_MESSAGING_SENDER_ID",
    appId: "YOUR_APP_ID"
};

// Initialize Firebase
let db, storage, auth;
try {
    if (firebaseConfig.apiKey !== "YOUR_API_KEY") {
        firebase.initializeApp(firebaseConfig);
        db = firebase.firestore();
        storage = firebase.storage();
        auth = firebase.auth();
    }
} catch (e) { console.error(e); }

// UI Elements
const pttButton = document.getElementById('ptt-button');
const chatInput = document.getElementById('chat-input');
const ttsButton = document.getElementById('tts-btn');
const messageFeed = document.getElementById('message-feed');
const recordingOverlay = document.getElementById('recording-overlay');
const recTimer = document.querySelector('.rec-timer');
const recVisualizer = document.getElementById('rec-visualizer');

// State
let mediaRecorder;
let audioChunks = [];
let isRecording = false;
let startTime;
let timerInterval;

// Recording Logic
pttButton.addEventListener('mousedown', startRecording);
pttButton.addEventListener('touchstart', (e) => { e.preventDefault(); startRecording(); });
window.addEventListener('mouseup', stopRecording);
window.addEventListener('touchend', stopRecording);

async function startRecording() {
    if (isRecording) return;
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        isRecording = true;

        // UI toggle
        recordingOverlay.style.display = 'flex';
        pttButton.querySelector('i').setAttribute('data-lucide', 'send');
        lucide.createIcons();

        mediaRecorder = new MediaRecorder(stream);
        mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
        mediaRecorder.onstop = () => {
            const blob = new Blob(audioChunks, { type: 'audio/webm' });
            audioChunks = [];
            handleAudioMessage(blob);
        };

        mediaRecorder.start();
        startTimer();
        initVisualizer(stream);
    } catch (err) {
        console.error(err);
        alert("Microphone access denied.");
    }
}

function stopRecording() {
    if (!isRecording) return;
    isRecording = false;

    recordingOverlay.style.display = 'none';
    pttButton.querySelector('i').setAttribute('data-lucide', 'mic');
    lucide.createIcons();

    if (mediaRecorder && mediaRecorder.state !== 'inactive') mediaRecorder.stop();
    clearInterval(timerInterval);
}

// Timer
function startTimer() {
    startTime = Date.now();
    timerInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - startTime) / 1000);
        const mins = Math.floor(elapsed / 60);
        const secs = elapsed % 60;
        recTimer.innerText = `${mins}:${secs.toString().padStart(2, '0')}`;
    }, 100);
}

// Visualizer
function initVisualizer(stream) {
    const audioContext = new AudioContext();
    const source = audioContext.createMediaStreamSource(stream);
    const analyser = audioContext.createAnalyser();
    analyser.fftSize = 32;
    source.connect(analyser);
    const dataArray = new Uint8Array(analyser.frequencyBinCount);

    function draw() {
        if (!isRecording) return;
        requestAnimationFrame(draw);
        analyser.getByteFrequencyData(dataArray);
        recVisualizer.innerHTML = '';
        dataArray.forEach(val => {
            const bar = document.createElement('div');
            bar.className = 'rec-bar';
            bar.style.height = `${Math.max(4, val / 4)}px`;
            recVisualizer.appendChild(bar);
        });
    }
    draw();
}

// Handle Messages
async function handleAudioMessage(blob) {
    // Local preview for now
    addMessageToUI('voice', URL.createObjectURL(blob), 'sent');

    if (db && storage) {
        // Upload to Firebase Storage then save to Firestore
        const fileName = `voice_${Date.now()}.webm`;
        const ref = storage.ref().child(`messages/${fileName}`);
        const snapshot = await ref.put(blob);
        const url = await snapshot.ref.getDownloadURL();
        await db.collection('messages').add({
            type: 'voice',
            url: url,
            timestamp: firebase.firestore.FieldValue.serverTimestamp(),
            sender: 'Me'
        });
    }
}

// Text & AI Voice (TTS)
ttsButton.addEventListener('click', () => {
    const text = chatInput.value.trim();
    if (!text) return;

    // Send as Text Message that backend converts to TTS
    addMessageToUI('text', text, 'sent');
    if (db) {
        db.collection('messages').add({
            type: 'text',
            text: text,
            timestamp: firebase.firestore.FieldValue.serverTimestamp(),
            sender: 'Me'
        });
    }
    chatInput.value = '';
});

// UI Helper
function addMessageToUI(type, content, side) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${side}`;

    let innerHTML = '';
    if (type === 'voice') {
        innerHTML = `
            <div class="bubble">
                <div class="audio-msg">
                    <button class="play-btn" onclick="playAudio('${content}')"><i data-lucide="play"></i></button>
                    <div class="waveform-svg">${'<div class="wave-line" style="height:15px"></div>'.repeat(10)}</div>
                </div>
                <span class="timestamp">${new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
            </div>
        `;
    } else {
        innerHTML = `
            <div class="bubble">
                <p>${content}</p>
                <span class="timestamp">${new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
            </div>
        `;
    }

    msgDiv.innerHTML = innerHTML;
    messageFeed.appendChild(msgDiv);
    lucide.createIcons();
    messageFeed.scrollTop = messageFeed.scrollHeight;
}

window.playAudio = (url) => {
    const audio = new Audio(url);
    audio.play();
};

// Real-time Listener
if (db) {
    db.collection('messages').orderBy('timestamp').onSnapshot(snap => {
        snap.docChanges().forEach(change => {
            if (change.type === 'added') {
                const data = change.doc.data();
                if (data.sender !== 'Me' && data.timestamp) {
                    addMessageToUI(data.type, data.url || data.text, 'received');
                    if (data.type === 'voice') playAudio(data.url);
                }
            }
        });
    });
}
