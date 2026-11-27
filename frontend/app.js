class VoiceAgentClient {
    constructor() {
        this.ws = null;
        this.mediaRecorder = null;
        this.audioChunks = [];
        this.isRecording = false;
        this.isRecognizing = false;
        this.isSpeaking = false;
        this.isCallActive = false;
        this.audioContext = null;
        this.currentAudio = null;
        this.recognition = null;
        
        // UI Elements
        this.startCallBtn = document.getElementById('startCallBtn');
        this.endCallBtn = document.getElementById('endCallBtn');
        this.statusDot = document.getElementById('statusDot');
        this.statusText = document.getElementById('statusText');
        this.connectionStatus = document.getElementById('connectionStatus');
        this.conversationContainer = document.getElementById('conversationContainer');
        this.errorPanel = document.getElementById('errorPanel');
        this.errorText = document.getElementById('errorText');
        this.dismissErrorBtn = document.getElementById('dismissErrorBtn');
        this.textInput = document.getElementById('textInput');
        this.sendTextBtn = document.getElementById('sendTextBtn');
        this.pushToSpeakBtn = document.getElementById('pushToSpeakBtn');
        this.voiceSelect = document.getElementById('voiceSelect');
        this.refreshVoicesBtn = document.getElementById('refreshVoicesBtn');
        this.voiceStatus = document.getElementById('voiceStatus');
        this.voiceStatusText = document.getElementById('voiceStatusText');
        this.selectedVoice = null;
        
        // Initialize
        this.initializeEventListeners();
    }
    
    initializeEventListeners() {
        this.startCallBtn.addEventListener('click', () => this.startCall());
        this.endCallBtn.addEventListener('click', () => this.endCall());
        this.dismissErrorBtn.addEventListener('click', () => this.dismissError());
        this.sendTextBtn.addEventListener('click', () => this.sendTextMessage());
        this.textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendTextMessage();
        });
        this.pushToSpeakBtn.addEventListener('click', () => this.handlePushToSpeak());
        this.voiceSelect.addEventListener('change', () => this.handleVoiceChange());
        this.refreshVoicesBtn.addEventListener('click', () => this.loadVoices());
        
        // Load available voices (simple version)
        this.loadVoices();
    }
    
    loadVoices() {
        console.log('Loading voices...');
        this.voiceSelect.innerHTML = '<option value="">Loading voices...</option>';
        
        // Simple approach - just try once and set up event
        const voices = window.speechSynthesis.getVoices();
        console.log(`Found ${voices.length} voices`);
        
        if (voices.length > 0) {
            this.populateVoiceList(voices);
        } else {
            // Set up the voiceschanged event
            window.speechSynthesis.onvoiceschanged = () => {
                console.log('Voices changed event fired');
                const updatedVoices = window.speechSynthesis.getVoices();
                if (updatedVoices.length > 0) {
                    this.populateVoiceList(updatedVoices);
                }
            };
            
            // Fallback after delay
            setTimeout(() => {
                const delayedVoices = window.speechSynthesis.getVoices();
                if (delayedVoices.length > 0) {
                    this.populateVoiceList(delayedVoices);
                } else {
                    this.voiceSelect.innerHTML = '<option value="">Default Voice</option>';
                }
            }, 2000);
        }
    }
    
    populateVoiceList(voices) {
        if (!voices) {
            voices = window.speechSynthesis.getVoices();
        }
        
        this.voiceSelect.innerHTML = '';
        
        // Add default option
        const defaultOption = document.createElement('option');
        defaultOption.value = '';
        defaultOption.textContent = 'Default Voice';
        this.voiceSelect.appendChild(defaultOption);
        
        // Group voices by language
        const englishVoices = voices.filter(voice => voice.lang.startsWith('en'));
        const otherVoices = voices.filter(voice => !voice.lang.startsWith('en'));
        
        // Add English voices first
        if (englishVoices.length > 0) {
            const englishGroup = document.createElement('optgroup');
            englishGroup.label = 'English Voices';
            englishVoices.forEach(voice => {
                const option = document.createElement('option');
                option.value = voice.name;
                option.textContent = `${voice.name} (${voice.lang})`;
                if (voice.default) {
                    option.textContent += ' - Default';
                    option.selected = true;
                    this.selectedVoice = voice;
                }
                englishGroup.appendChild(option);
            });
            this.voiceSelect.appendChild(englishGroup);
        }
        
        // Add other voices
        if (otherVoices.length > 0) {
            const otherGroup = document.createElement('optgroup');
            otherGroup.label = 'Other Voices';
            otherVoices.forEach(voice => {
                const option = document.createElement('option');
                option.value = voice.name;
                option.textContent = `${voice.name} (${voice.lang})`;
                otherGroup.appendChild(option);
            });
            this.voiceSelect.appendChild(otherGroup);
        }
        
        console.log(`Loaded ${voices.length} voices`);
    }
    
    handleVoiceChange() {
        const selectedVoiceName = this.voiceSelect.value;
        const voices = window.speechSynthesis.getVoices();
        this.selectedVoice = voices.find(voice => voice.name === selectedVoiceName) || null;
        console.log('Selected voice:', this.selectedVoice ? this.selectedVoice.name : 'Default');
    }
    
    async startCall() {
        try {
            // Request microphone permission
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            // Set call as active
            this.isCallActive = true;
            console.log('Call started, isCallActive set to true');
            
            // Connect to WebSocket
            this.connectWebSocket();
            
            // Update UI
            this.startCallBtn.disabled = true;
            this.endCallBtn.disabled = false;
            this.pushToSpeakBtn.disabled = false;
            this.clearConversation();
            this.resetRequirements();
            this.updateVoiceStatus('Connecting...');
            
        } catch (error) {
            console.error('Error starting call:', error);
            this.updateVoiceStatus('Error');
            this.showError('Microphone access denied. Please allow microphone access to use the voice agent.');
        }
    }
    
    endCall() {
        console.log('Ending call, isCallActive set to false');
        this.isCallActive = false;
        
        // Stop speech recognition
        if (this.recognition && this.isRecognizing) {
            this.recognition.stop();
            this.isRecognizing = false;
            console.log('Stopped speech recognition on call end');
        }
        
        // Stop any playing audio
        if (this.currentAudio) {
            this.currentAudio.pause();
            this.currentAudio = null;
        }
        
        // Update voice status
        this.updateVoiceStatus('Inactive');
        
        // Send end call message
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({ type: 'end_call' }));
        }
        
        // Close WebSocket
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
        
        // Update UI
        this.startCallBtn.disabled = false;
        this.endCallBtn.disabled = true;
        this.pushToSpeakBtn.disabled = true;
        this.updateStatus('idle');
        this.updateConnectionStatus('disconnected');
    }
    
    connectWebSocket() {
        const wsUrl = `ws://${window.location.host}/ws`;
        this.ws = new WebSocket(wsUrl);
        
        this.ws.onopen = () => {
            console.log('WebSocket connected');
            this.updateConnectionStatus('connected');
            this.updateVoiceStatus('Ready - Press Push to Speak');
            
            // Send start call message
            this.ws.send(JSON.stringify({ type: 'start_call' }));
        };
        
        this.ws.onmessage = (event) => {
            this.handleMessage(JSON.parse(event.data));
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            this.showError('Connection error. Please try again.');
        };
        
        this.ws.onclose = () => {
            console.log('WebSocket disconnected');
            this.updateConnectionStatus('disconnected');
            
            if (this.startCallBtn.disabled) {
                // If call was in progress, clean up
                this.endCall();
            }
        };
    }
    
    handleMessage(message) {
        switch (message.type) {
            case 'status':
                this.updateStatus(message.data.status);
                break;
                
            case 'user_transcript':
                this.addMessage('user', message.data.text);
                break;
                
            case 'assistant_response':
                this.addMessage('ai', message.data.text);
                break;
                
            case 'state_update':
                this.updateRequirements(message.data.state);
                break;
                
            case 'audio_chunk':
                this.playAudio(message.data.audio, message.data.format);
                break;
                
            case 'tts_text':
                console.log('Received TTS text:', message.data.text);
                this.speakText(message.data.text);
                break;
                
            case 'error':
                this.showError(message.data.message);
                break;
                
            default:
                console.log('Unknown message type:', message.type);
        }
    }
    

    updateVoiceStatus(status) {
        if (this.voiceStatusText) {
            this.voiceStatusText.textContent = 'Voice: ' + status;
            if (status === 'Listening') {
                this.voiceStatus.classList.add('listening');
            } else {
                this.voiceStatus.classList.remove('listening');
            }
        }
    }
    
    arrayBufferToBase64(buffer) {
        let binary = '';
        const bytes = new Uint8Array(buffer);
        const len = bytes.byteLength;
        for (let i = 0; i < len; i++) {
            binary += String.fromCharCode(bytes[i]);
        }
        return btoa(binary);
    }
    
    async playAudio(audioBase64, format) {
        try {
            // Stop any currently playing audio
            if (this.currentAudio) {
                this.currentAudio.pause();
                this.currentAudio = null;
            }
            
            // For Phase 1 POC, use Web Speech API for TTS (built into browser)
            // This avoids audio download issues and provides real speech
            if ('speechSynthesis' in window) {
                await this.speakText(audioBase64); // audioBase64 contains the text to speak
                return;
            }
            
            // Fallback to audio file playback
            const audioString = atob(audioBase64);
            const audioArray = new Uint8Array(audioString.length);
            for (let i = 0; i < audioString.length; i++) {
                audioArray[i] = audioString.charCodeAt(i);
            }
            
            // Create audio blob
            const audioBlob = new Blob([audioArray], { type: `audio/${format}` });
            const audioUrl = URL.createObjectURL(audioBlob);
            
            // Play audio
            this.currentAudio = new Audio(audioUrl);
            this.currentAudio.onended = () => {
                URL.revokeObjectURL(audioUrl);
                this.currentAudio = null;
            };
            
            await this.currentAudio.play();
            
        } catch (error) {
            console.error('Error playing audio:', error);
        }
    }
    
    async speakText(text) {
        // Use Web Speech API for text-to-speech
        console.log('Attempting to speak:', text);
        console.log('isCallActive:', this.isCallActive);
        
        if (!('speechSynthesis' in window)) {
            console.error('Speech synthesis not supported in this browser');
            return;
        }
        
        // Cancel any ongoing speech
        window.speechSynthesis.cancel();
        
        // Stop any recognition during speaking
        if (this.recognition && this.isRecognizing) {
            try {
                this.recognition.stop();
                this.isRecognizing = false;
                console.log('Stopped recognition before speaking');
            } catch (e) {
                console.log('Error stopping recognition:', e);
            }
        }
        
        // Mark as speaking
        this.isSpeaking = true;
        this.updateVoiceStatus('Speaking');
        
        return new Promise((resolve, reject) => {
            const utterance = new SpeechSynthesisUtterance(text);
            
            // Set selected voice if available
            if (this.selectedVoice) {
                utterance.voice = this.selectedVoice;
                console.log('Using voice:', this.selectedVoice.name);
            }
            
            utterance.onend = () => {
                console.log('Speech completed');
                this.isSpeaking = false;
                this.updateVoiceStatus('Ready - Press Push to Speak');
                resolve();
            };
            utterance.onerror = (error) => {
                console.error('Speech error:', error);
                this.isSpeaking = false;
                this.updateVoiceStatus('Ready - Press Push to Speak');
                // Don't reject - handle interruption gracefully
                resolve();
            };
            window.speechSynthesis.speak(utterance);
        });
    }
    
    sendTextMessage() {
        const text = this.textInput.value.trim();
        if (!text) return;
        
        // Don't send if AI is speaking
        if (this.isSpeaking) {
            console.log('Cannot send text - AI is speaking');
            this.showError('Please wait for the AI to finish speaking');
            return;
        }
        
        console.log('Sending text message:', text);
        
        // Add user message to conversation
        this.addMessage('user', text);
        
        // Send to server as if it were a transcription
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            console.log('WebSocket is open, sending message');
            this.ws.send(JSON.stringify({
                type: 'text_input',
                data: { text: text }
            }));
        } else {
            console.error('WebSocket is not open:', this.ws ? this.ws.readyState : 'null');
        }
        
        // Clear input
        this.textInput.value = '';
    }
    
    updateStatus(status) {
        this.statusText.textContent = status.charAt(0).toUpperCase() + status.slice(1);
        
        // Remove all status classes
        this.statusDot.classList.remove('listening', 'thinking', 'speaking', 'complete');
        
        // Add appropriate class
        if (status === 'listening') {
            this.statusDot.classList.add('listening');
            this.updateVoiceStatus('Ready to listen');
            // DON'T start recognition here - let speakText completion handle it
        } else if (status === 'thinking') {
            this.statusDot.classList.add('thinking');
            this.updateVoiceStatus('Processing');
        } else if (status === 'speaking') {
            this.statusDot.classList.add('speaking');
            this.updateVoiceStatus('Speaking');
        } else if (status === 'complete') {
            this.statusDot.classList.add('complete');
            this.updateVoiceStatus('Complete');
        }
    }
    
    updateConnectionStatus(status) {
        this.connectionStatus.textContent = status.charAt(0).toUpperCase() + status.slice(1);
        this.connectionStatus.classList.remove('connected', 'disconnected');
        this.connectionStatus.classList.add(status);
    }
    
    addMessage(sender, text) {
        // Remove placeholder if exists
        const placeholder = this.conversationContainer.querySelector('.conversation-placeholder');
        if (placeholder) {
            placeholder.remove();
        }
        
        // Create message element
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        const senderSpan = document.createElement('div');
        senderSpan.className = 'message-sender';
        senderSpan.textContent = sender === 'ai' ? 'AI' : 'You';
        
        const contentSpan = document.createElement('div');
        contentSpan.className = 'message-content';
        contentSpan.textContent = text;
        
        messageDiv.appendChild(senderSpan);
        messageDiv.appendChild(contentSpan);
        
        this.conversationContainer.appendChild(messageDiv);
        
        // Scroll to bottom
        this.conversationContainer.scrollTop = this.conversationContainer.scrollHeight;
    }
    
    updateRequirements(state) {
        const fields = ['destination', 'travel_dates', 'travellers', 'budget', 'trip_type'];
        
        fields.forEach(field => {
            const element = document.getElementById(`req-${field}`);
            const parent = element.closest('.requirement-item');
            
            // Check if field has a meaningful value (not null, not empty, not "from")
            const hasValue = state[field] && 
                           state[field] !== null && 
                           state[field] !== '' && 
                           state[field] !== 'from';
            
            if (hasValue) {
                element.textContent = state[field];
                element.classList.remove('pending');
                element.classList.add('collected');
                parent.classList.add('collected');
            } else {
                element.textContent = 'Pending';
                element.classList.add('pending');
                element.classList.remove('collected');
                parent.classList.remove('collected');
            }
        });
    }
    
    resetRequirements() {
        const fields = ['destination', 'travel_dates', 'travellers', 'budget', 'trip_type'];
        
        fields.forEach(field => {
            const element = document.getElementById(`req-${field}`);
            const parent = element.closest('.requirement-item');
            
            element.textContent = 'Pending';
            element.classList.add('pending');
            element.classList.remove('collected');
            parent.classList.remove('collected');
        });
    }
    
    clearConversation() {
        this.conversationContainer.innerHTML = `
            <div class="conversation-placeholder">
                Click "Start Call" to begin the conversation
            </div>
        `;
    }
    
    showError(message) {
        this.errorText.textContent = message;
        this.errorPanel.classList.remove('hidden');
    }
    
    dismissError() {
        this.errorPanel.classList.add('hidden');
    }
    
    handlePushToSpeak() {
        if (!this.isCallActive) {
            console.log('Cannot speak - call not active');
            return;
        }
        
        if (this.isSpeaking) {
            console.log('Cannot speak - AI is speaking');
            return;
        }
        
        if (this.isRecognizing) {
            console.log('Already recognizing');
            return;
        }
        
        console.log('Push to speak activated');
        this.setupSingleTurnRecognition();
    }
    
    setupSingleTurnRecognition() {
        console.log('Starting single-turn recognition');
        
        // Always create a fresh recognition instance
        if (this.recognition) {
            try {
                this.recognition.abort();
            } catch (e) {
                console.log('Error aborting old recognition:', e);
            }
            this.recognition = null;
        }
        
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-US';
            this.recognition.maxAlternatives = 1;
            
            this.recognition.onresult = (event) => {
                const transcript = event.results[event.results.length - 1][0].transcript;
                console.log('Speech recognized:', transcript);
                
                if (transcript && transcript.trim().length > 0) {
                    this.updateVoiceStatus('Heard: ' + transcript);
                    
                    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
                        this.ws.send(JSON.stringify({
                            type: 'text_input',
                            data: { text: transcript }
                        }));
                    }
                } else {
                    console.log('Empty transcript, ignoring');
                }
            };
            
            this.recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                this.updateVoiceStatus('Error: ' + event.error);
                this.isRecognizing = false;
                this.recognition = null;
            };
            
            this.recognition.onend = () => {
                console.log('Recognition ended');
                this.isRecognizing = false;
                this.updateVoiceStatus('Ready - Press Push to Speak');
                this.recognition = null;
            };
            
            try {
                this.recognition.start();
                this.isRecognizing = true;
                this.updateVoiceStatus('Listening...');
                console.log('Recognition started');
            } catch (e) {
                console.log('Recognition error:', e);
                this.isRecognizing = false;
            }
        } else {
            console.error('Speech recognition not supported');
            this.showError('Speech recognition not supported in this browser');
        }
    }
}

// Initialize the client when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.voiceAgent = new VoiceAgentClient();
});
