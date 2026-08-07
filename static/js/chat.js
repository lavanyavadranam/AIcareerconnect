/**
 * chat.js — Handles the AI chat interface:
 *   • Sending messages via fetch()
 *   • Rendering user / assistant bubbles
 *   • Microphone (STT) integration via Web Speech API & Fallback Audio Recorder
 *   • TTS playback for assistant responses with audio caching and visual controls
 */

let currentSessionId = null;
let wasLastInputVoice = false;

const chatMessages = document.getElementById('chatMessages');
const chatInput = document.getElementById('chatInput');
const sendBtn = document.getElementById('sendBtn');
const micBtn = document.getElementById('micBtn');

// ── Send Message ──
function sendMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    appendMessage('user', text);
    chatInput.value = '';

    fetch('/chat/api/send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, session_id: currentSessionId }),
    })
        .then(r => r.json())
        .then(data => {
            currentSessionId = data.session_id;
            appendMessage('assistant', data.reply);
        })
        .catch(err => {
            appendMessage('assistant', '⚠️ Error: ' + err.message);
            wasLastInputVoice = false;
        });
}

sendBtn.addEventListener('click', sendMessage);
chatInput.addEventListener('keydown', e => { if (e.key === 'Enter') sendMessage(); });
chatInput.addEventListener('input', () => { wasLastInputVoice = false; });

// ── Append Bubble ──
function appendMessage(role, text) {
    const div = document.createElement('div');
    div.className = `msg msg-${role}`;

    const textSpan = document.createElement('span');
    textSpan.textContent = text;
    div.appendChild(textSpan);

    if (role === 'assistant') {
        const speakBtn = document.createElement('button');
        speakBtn.className = 'msg-speaker-btn';
        speakBtn.textContent = '🔊';
        speakBtn.title = 'Listen to response';

        let audioInstance = null;
        let isSpeaking = false;

        speakBtn.addEventListener('click', () => {
            if (isSpeaking) {
                if (audioInstance) {
                    audioInstance.pause();
                    isSpeaking = false;
                    speakBtn.textContent = '🔊';
                    speakBtn.classList.remove('speaking');
                }
            } else {
                speakBtn.textContent = '⏳';
                speakBtn.disabled = true;

                // Replay cache if audio already generated
                if (audioInstance) {
                    speakBtn.disabled = false;
                    speakBtn.textContent = '⏸️';
                    speakBtn.classList.add('speaking');
                    isSpeaking = true;
                    audioInstance.play();
                } else {
                    fetch('/speech/tts', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text: text }),
                    })
                        .then(res => {
                            if (!res.ok) throw new Error('Failed to generate speech');
                            return res.blob();
                        })
                        .then(blob => {
                            const url = URL.createObjectURL(blob);
                            audioInstance = new Audio(url);
                            audioInstance.addEventListener('ended', () => {
                                isSpeaking = false;
                                speakBtn.textContent = '🔊';
                                speakBtn.classList.remove('speaking');
                            });

                            speakBtn.disabled = false;
                            speakBtn.textContent = '⏸️';
                            speakBtn.classList.add('speaking');
                            isSpeaking = true;
                            audioInstance.play();
                        })
                        .catch(err => {
                            console.error('TTS Playback failed:', err);
                            speakBtn.textContent = '⚠️';
                            speakBtn.disabled = false;
                            setTimeout(() => { speakBtn.textContent = '🔊'; }, 2000);
                        });
                }
            }
        });

        div.appendChild(speakBtn);

        // Auto-play the response if user's input was a voice action
        if (wasLastInputVoice) {
            setTimeout(() => { speakBtn.click(); }, 150);
        }
    }

    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ── Speech-to-Text Setup ──
let recognition = null;
let isNativeSttActive = false;
let isFallbackSttActive = false;

let audioContext = null;
let scriptProcessor = null;
let audioStream = null;
let recordedSamples = [];

function resetMicButton() {
    isNativeSttActive = false;
    isFallbackSttActive = false;
    micBtn.textContent = '🎤';
    micBtn.classList.remove('pulse');
    chatInput.placeholder = 'Ask about careers, skills, interviews…';
}

// ── Native Speech-to-Text (Web Speech API) ──
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = false;

    recognition.onstart = () => {
        isNativeSttActive = true;
        micBtn.textContent = '🔴';
        micBtn.classList.add('pulse');
        chatInput.placeholder = 'Listening... Speak now!';
    };

    recognition.onresult = (event) => {
        const text = event.results[0][0].transcript;
        chatInput.value = text;
        wasLastInputVoice = true;
        sendMessage();
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        chatInput.placeholder = 'Speech recognition error: ' + event.error;
        resetMicButton();
    };

    recognition.onend = () => {
        resetMicButton();
    };
}

// ── Web Audio PCM WAV Fallback Recording ──
async function startWavFallbackRecording() {
    try {
        audioStream = await navigator.mediaDevices.getUserMedia({ audio: true });
        audioContext = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
        const source = audioContext.createMediaStreamSource(audioStream);

        // mono script processor, 4096 buffer size
        scriptProcessor = audioContext.createScriptProcessor(4096, 1, 1);
        recordedSamples = [];

        scriptProcessor.onaudioprocess = (e) => {
            if (!isFallbackSttActive) return;
            const inputData = e.inputBuffer.getChannelData(0);
            recordedSamples.push(new Float32Array(inputData));
        };

        source.connect(scriptProcessor);
        scriptProcessor.connect(audioContext.destination);

        isFallbackSttActive = true;
        micBtn.textContent = '🔴';
        micBtn.classList.add('pulse');
        chatInput.placeholder = 'Recording... click Mic again to finish!';
    } catch (err) {
        console.error('Fallback recording initialization failed:', err);
        chatInput.placeholder = 'Could not access mic: ' + err.message;
        resetMicButton();
    }
}

function stopWavFallbackRecordingAndUpload() {
    isFallbackSttActive = false;

    if (scriptProcessor) scriptProcessor.disconnect();
    if (audioStream) audioStream.getTracks().forEach(track => track.stop());
    if (audioContext) audioContext.close();

    micBtn.textContent = '⏳';
    chatInput.placeholder = 'Transcribing recorded audio...';

    // Flatten chunks
    let totalLength = recordedSamples.reduce((acc, chunk) => acc + chunk.length, 0);
    let flattened = new Float32Array(totalLength);
    let offset = 0;
    for (let chunk of recordedSamples) {
        flattened.set(chunk, offset);
        offset += chunk.length;
    }

    // Convert PCM to 16-bit Mono WAV Blob
    const wavBlob = encodeWavMono16(flattened, 16000);

    const formData = new FormData();
    formData.append('audio', wavBlob, 'recording.wav');

    fetch('/speech/stt', {
        method: 'POST',
        body: formData,
    })
        .then(res => res.json())
        .then(data => {
            if (data.success && data.text) {
                chatInput.value = data.text;
                wasLastInputVoice = true;
                sendMessage();
            } else {
                console.error('STT Fallback transcription failed:', data.error);
                chatInput.placeholder = 'Could not recognize: ' + (data.error || 'Server error');
            }
            resetMicButton();
        })
        .catch(err => {
            console.error('STT Fallback upload error:', err);
            chatInput.placeholder = 'Transcription server error: ' + err.message;
            resetMicButton();
        });
}

function encodeWavMono16(samples, sampleRate) {
    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const view = new DataView(buffer);

    // RIFF header
    writeStringBytes(view, 0, 'RIFF');
    view.setUint32(4, 36 + samples.length * 2, true);
    writeStringBytes(view, 8, 'WAVE');

    // fmt chunk
    writeStringBytes(view, 12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true); // PCM Format code
    view.setUint16(22, 1, true); // Mono
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true); // Byte rate
    view.setUint16(32, 2, true); // Block align
    view.setUint16(34, 16, true); // Bits per sample

    // data chunk
    writeStringBytes(view, 36, 'data');
    view.setUint32(40, samples.length * 2, true);

    // float to 16-bit PCM conversion
    let index = 44;
    for (let i = 0; i < samples.length; i++) {
        let s = Math.max(-1, Math.min(1, samples[i]));
        view.setInt16(index, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
        index += 2;
    }

    return new Blob([buffer], { type: 'audio/wav' });
}

function writeStringBytes(view, offset, string) {
    for (let i = 0; i < string.length; i++) {
        view.setUint8(offset + i, string.charCodeAt(i));
    }
}

// ── Mic Button Click Trigger ──
micBtn.addEventListener('click', () => {
    if (recognition) {
        if (isNativeSttActive) {
            recognition.stop();
        } else {
            wasLastInputVoice = true;
            recognition.start();
        }
    } else {
        if (isFallbackSttActive) {
            stopWavFallbackRecordingAndUpload();
        } else {
            wasLastInputVoice = true;
            startWavFallbackRecording();
        }
    }
});
