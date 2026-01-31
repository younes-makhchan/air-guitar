import serial
import time
import subprocess
import os
from collections import deque

# ================= AUDIO =================
SOUNDS_DIR = "sounds"

def play_sound(note):
    # We now play the 'fast_' version we just created
    file_path = os.path.join(SOUNDS_DIR, f"fast_{note}.wav")
    
    # Check if file exists, if not fallback to normal
    if not os.path.exists(file_path):
        file_path = os.path.join(SOUNDS_DIR, f"{note}.wav")
        
    # Basic aplay command (Robust & Fast)
    subprocess.Popen(["aplay", "-q", file_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# ================= SERIAL =================
try:
    ser = serial.Serial("/dev/ttyUSB0", 115200, timeout=0.01)
except:
    print("⚠️ Could not open Serial Port /dev/ttyUSB0")
    print("Plug in your Arduino and try again.")
    exit()

# ================= SETTINGS =================
STRUM_THRESHOLD = 3.0   
COOLDOWN = 0.3          
last_strum = 0

# Higher buffer = More relaxed/stable note changing
TILT_BUFFER_SIZE = 15   
tilt_history = deque(maxlen=TILT_BUFFER_SIZE)

def get_note_from_tilt(ay):
    if ay < 3: return "E"   
    if ay < 4: return "A"
    if ay < 5: return "D"   
    if ay < 6: return "F"   
    if ay < 7: return "C"
    return "B"               

print("\n🎸 Air Guitar Ready (Fast Audio Mode)")
print("Play sound test...")
play_sound("E") # Test sound on startup

# ================= MAIN LOOP =================
while True:
    line = ser.readline().decode(errors="ignore").strip()
    if not line: continue

    try:
        parts = [float(x) for x in line.split(",")]
        raw_ay = parts[1]  
        gz = parts[5] 
    except (ValueError, IndexError):
        continue

    now = time.time()
    tilt_history.append(raw_ay)
    
    avg_tilt = sum(tilt_history) / len(tilt_history)

    # Detect Strum
    if abs(gz) > STRUM_THRESHOLD and (now - last_strum) > COOLDOWN:
        current_note = get_note_from_tilt(avg_tilt)
        play_sound(current_note)
        
        print(f"🎵 {current_note} | Tilt: {avg_tilt:.2f}")
        last_strum = now