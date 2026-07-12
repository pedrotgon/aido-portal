
// Centralized configuration as per architecture requirements
// Equivalent to app/config.py in the python backend

export const CONFIG = {
  // Agent Configuration
  AGENT_MODEL_NAME: "gemini-3.5-flash",
  
  // Local Transcription Simulation (Simulating Whisper + FFMPEG)
  TRANSCRIPTION_MODEL: "faster-whisper-small",
  
  // App Settings
  APP_NAME: "Aido",
  APP_VERSION: "1.0.0",
  ENV: "development",
  
  // Simulated Backend Config
  API_BASE_URL: import.meta.env.VITE_API_URL || "",
  DB_CONNECTION_STRING: "postgresql://user:pass@localhost:5432/aido_db"
};
