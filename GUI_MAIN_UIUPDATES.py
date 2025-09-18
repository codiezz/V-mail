import tkinter as tk
from tkinter import messagebox as ms
from tkinter import ttk
from PIL import Image, ImageTk
import time
import threading
import pyttsx3
import speech_recognition as sr

# Create the main window
# Global flag to signal listening threads to stop
should_stop_listening = False
root = tk.Tk()
root.title("Voice-Based Email System")
root.geometry("1600x900")
root.configure(bg="#121212")  # Dark background

# Global variables for status indicators
current_status = tk.StringVar()
current_status.set("Ready")

# Initialize Text-to-Speech engine
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Speed of speech
engine.setProperty('volume', 1.0)  # Volume (0.0 to 1.0)

# Initialize speech recognizer
recognizer = sr.Recognizer()
recognizer.energy_threshold = 4000  # Adjust based on environment

# ===== Custom Styles =====
COLORS = {
    "bg_dark": "#121212",
    "bg_medium": "#1E1E1E",
    "bg_light": "#2D2D2D",
    "accent": "#6200EE",
    "accent_light": "#BB86FC",
    "text_primary": "#FFFFFF",
    "text_secondary": "#B3B3B3",
    "success": "#03DAC5",
    "error": "#CF6679"
}

# ===== Status Indicator Functions =====
def update_status(message, color=COLORS["accent_light"]):
    current_status.set(message)
    status_label.config(fg=color)
    root.update()

def show_listening():
    update_status("🎤 Listening...", COLORS["success"])
    
def show_processing():
    update_status("⚙️ Processing...", COLORS["accent_light"])
    
def show_sending():
    update_status("📤 Sending email...", COLORS["accent_light"])
    
def show_reading():
    update_status("🔊 Reading emails...", COLORS["success"])
    
def show_completed():
    update_status("✅ Task completed", COLORS["success"])
    root.after(2000, lambda: update_status("Ready"))

# ===== Speech Functions =====
def speak(text):
    """Text to speech function"""
    update_status("🔊 Speaking...", COLORS["success"])
    threading.Thread(target=_speak_thread, args=(text,)).start()

def _speak_thread(text):
    """Handle speech in a separate thread to keep UI responsive"""
    engine.say(text)
    engine.runAndWait()
    update_status("Ready", COLORS["accent_light"])

def listen_for_command():
    """Listen for voice commands"""
    show_listening()
    
    # Use a separate thread for listening to keep UI responsive
    thread = threading.Thread(target=_listen_thread)
    thread.daemon = True
    thread.start()

def _listen_thread():
    """Background thread for listening to commands"""
    global should_stop_listening
    
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            # Check if we should stop before starting to listen
            if should_stop_listening:
                return
                
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        
        # Check again if we should stop before processing
        if should_stop_listening:
            return
            
        show_processing()
        try:
            command = recognizer.recognize_google(audio).lower()
            update_status(f"Command recognized: {command}", COLORS["success"])
            
            # Process the command
            if "login" in command:
                root.after(100, Login)
            elif "register" in command:
                root.after(100, Register)
            else:
                speak("Sorry, I didn't understand. Please say login or register.")
                root.after(2000, autostart_prompt)
        except sr.UnknownValueError:
            update_status("Could not understand audio", COLORS["error"])
            speak("Sorry, I didn't understand. Please try again.")
            root.after(2000, autostart_prompt)
        except sr.RequestError:
            update_status("Could not request results", COLORS["error"])
            speak("Sorry, there was a service error. Please use the buttons instead.")
    except Exception as e:
        update_status(f"Error: {str(e)}", COLORS["error"])
        speak("An error occurred. Please use the buttons.")
# ===== Navigation functions =====
def Login():
    update_status("🔒 Authenticating...", COLORS["accent_light"])
    speak("Starting login process")
    root.after(1000, lambda: update_status("🎤 Starting face recognition...", COLORS["success"]))
    root.after(2000, lambda: handle_login())

def handle_login():
    from subprocess import call
    call(["python", "face_login.py"])

def Register():
    update_status("📝 Starting registration...", COLORS["accent_light"])
    speak("Starting registration process")
    root.after(1000, lambda: handle_register())

def handle_register():
    from subprocess import call
    call(["python", "registration_new.py"])

# ===== Refresh function =====
def refresh_program():
    """Reset the program and restart the voice prompt"""
    update_status("🔄 Refreshing...", COLORS["accent_light"])
    
    # Stop any ongoing processes
    # Stop speech if it's active
    engine.stop()
    
    # Interrupt any active listening threads
    # Set a flag that can be checked by _listen_thread
    global should_stop_listening
    should_stop_listening = True
    
    # Give a short delay to ensure processes are stopped
    time.sleep(0.5)
    should_stop_listening = False
    
    # Restart the program flow with voice prompt
    root.after(1000, lambda: update_status("Ready", COLORS["accent_light"]))
    root.after(1500, autostart_prompt)

# ===== Auto-start function =====
def autostart_prompt():
    """Function to automatically start the voice prompt after 1 second"""
    speak("Welcome to the Voice Assistant Email System. Do you want to login or register?")
    root.after(3000, listen_for_command)  # Extended wait time (3 seconds) before listening

# ===== UI Helper Functions =====
def create_rounded_frame(parent, width, height, bg_color, corner_radius=10):
    frame = tk.Frame(parent, width=width, height=height, bg=parent["bg"], bd=0, highlightthickness=0)
    
    # Create rounded rectangle on canvas
    canvas = tk.Canvas(frame, width=width, height=height, bg=parent["bg"], highlightthickness=0)
    canvas.pack()
    
    # Draw rounded rectangle
    canvas.create_roundrectangle = (lambda x1, y1, x2, y2, radius=25, **kwargs:
        canvas.create_polygon(
            x1+radius, y1,
            x2-radius, y1,
            x2, y1+radius,
            x2, y2-radius,
            x2-radius, y2,
            x1+radius, y2,
            x1, y2-radius,
            x1, y1+radius,
            smooth=True, **kwargs))
    
    canvas.create_roundrectangle(0, 0, width, height, radius=corner_radius, fill=bg_color, outline="")
    
    # Create a frame for content
    content_frame = tk.Frame(frame, bg=bg_color)
    canvas.create_window(width/2, height/2, window=content_frame)
    
    return frame, content_frame

# Hover effect for buttons
def on_hover(widget, enter_color, leave_color):
    widget.bind("<Enter>", lambda e: widget.config(bg=enter_color))
    widget.bind("<Leave>", lambda e: widget.config(bg=leave_color))

# Create pulsing effect for the microphone icon
def pulse_microphone():
    global pulse_growing, pulse_size
    
    if pulse_growing:
        pulse_size += 1
        if pulse_size >= 25:
            pulse_growing = False
    else:
        pulse_size -= 1
        if pulse_size <= 15:
            pulse_growing = True
    
    mic_label.config(font=("Segoe UI Symbol", pulse_size))
    root.after(100, pulse_microphone)

# ===== Main Layout =====
# Header with title
header_frame = tk.Frame(root, bg=COLORS["bg_dark"], height=80)
header_frame.pack(fill="x", pady=(0, 20))

# Create a refresh button with icon in the top-right corner
refresh_frame = tk.Frame(header_frame, bg=COLORS["bg_dark"])
refresh_frame.pack(side="right", padx=20)

# Create the refresh button with a refresh icon
refresh_btn = tk.Button(
    refresh_frame, 
    text="🔄", 
    font=("Segoe UI Symbol", 16),
    bg=COLORS["bg_dark"],
    fg=COLORS["accent_light"],
    activebackground=COLORS["bg_medium"],
    activeforeground=COLORS["accent"],
    bd=0,
    padx=10,
    pady=5,
    cursor="hand2",
    command=refresh_program
)
refresh_btn.pack(side="right")

# Add hover effect to the refresh button
on_hover(refresh_btn, COLORS["bg_medium"], COLORS["bg_dark"])

# Optional tooltip for the refresh button
tooltip = ttk.Label(refresh_frame, text="Refresh and restart voice prompt", 
                   background=COLORS["bg_light"], foreground=COLORS["text_primary"],
                   relief="solid", borderwidth=1)

def show_tooltip(event):
    x, y, _, _ = refresh_btn.bbox("insert")
    x += refresh_btn.winfo_rootx() + 25
    y += refresh_btn.winfo_rooty() + 25
    tooltip.place(x=x, y=y)

def hide_tooltip(event):
    tooltip.place_forget()

refresh_btn.bind("<Enter>", show_tooltip)
refresh_btn.bind("<Leave>", hide_tooltip)

title_label = tk.Label(header_frame, 
                      text="Voice Assistant Email System",
                      font=("Segoe UI", 28, "bold"), 
                      fg=COLORS["accent_light"], 
                      bg=COLORS["bg_dark"])
title_label.pack(pady=20)

# Main content area
content_frame = tk.Frame(root, bg=COLORS["bg_dark"])
content_frame.pack(fill="both", expand=True, padx=50)

# Left panel - Microphone visualization
left_panel, left_content = create_rounded_frame(content_frame, 350, 500, COLORS["bg_medium"])
left_panel.pack(side="left", padx=(0, 20), fill="y")

# Microphone icon
mic_frame = tk.Frame(left_content, bg=COLORS["bg_medium"], height=300)
mic_frame.pack(fill="x", expand=True)

pulse_size = 20
pulse_growing = True
mic_label = tk.Label(mic_frame, text="🎤", font=("Segoe UI Symbol", 30), 
                    fg=COLORS["accent_light"], bg=COLORS["bg_medium"])
mic_label.pack(expand=True)
pulse_microphone()

# Status label
status_frame = tk.Frame(left_content, bg=COLORS["bg_medium"], height=100)
status_frame.pack(fill="x")

status_label = tk.Label(status_frame, textvariable=current_status,
                       font=("Segoe UI", 14), 
                       fg=COLORS["accent_light"], 
                       bg=COLORS["bg_medium"])
status_label.pack(pady=20)

# Right panel - Controls
right_panel, right_content = create_rounded_frame(content_frame, 800, 500, COLORS["bg_medium"])
right_panel.pack(side="right", fill="both", expand=True)

# Welcome message
welcome_label = tk.Label(right_content, text="Welcome to Voice Mail Portal",
                        font=("Segoe UI", 22, "bold"), 
                        fg=COLORS["text_primary"], 
                        bg=COLORS["bg_medium"])
welcome_label.pack(pady=(75, 20))

# Instruction text
instruction_label = tk.Label(right_content, 
                           text="Use voice commands or buttons below to navigate",
                           font=("Segoe UI", 14), 
                           fg=COLORS["text_secondary"], 
                           bg=COLORS["bg_medium"])
instruction_label.pack(pady=(0, 40))

# Buttons frame
buttons_frame = tk.Frame(right_content, bg=COLORS["bg_medium"])
buttons_frame.pack(pady=20)  # Increased vertical padding for more spacing above/below

# Enhanced button style
button_style = {
    "font": ("Segoe UI", 16, "bold"),  # Increased text size
    "fg": COLORS["text_primary"],
    "bg": COLORS["bg_light"],
    "activebackground": COLORS["accent"],
    "activeforeground": COLORS["text_primary"],
    "bd": 3,  # Thicker border
    "highlightthickness": 3,  # Visual border
    "highlightbackground": COLORS["accent"],  # Border color (same as hover)
    "padx": 25,
    "pady": 14,
    "width": 18,  # Wider button
    "cursor": "hand2",
    "relief": "flat"
}

login_button = tk.Button(buttons_frame, text="🔐 Login", command=Login, **button_style)
login_button.pack(pady=12)  # Slightly increased spacing between buttons

register_button = tk.Button(buttons_frame, text="📝 Register", command=Register, **button_style)
register_button.pack(pady=12)

on_hover(login_button, COLORS["accent"], COLORS["bg_light"])
on_hover(register_button, COLORS["accent"], COLORS["bg_light"])


# Info section
info_frame = tk.Frame(right_content, bg=COLORS["bg_medium"], width=800)
info_frame.pack(fill="x", pady=20)

info_title = tk.Label(info_frame, text="📢 About the System",
                     font=("Segoe UI", 16, "bold"), 
                     bg=COLORS["bg_medium"], 
                     fg=COLORS["text_primary"])
info_title.pack(pady=5)

info_text = tk.Label(info_frame,
                    text="This voice-based email system is designed for visually impaired users.\n"
                         "They can send, receive, and manage emails using just voice commands.\n"
                         "Speech-to-text enables composing emails, while text-to-speech reads them aloud.",
                    font=("Segoe UI", 12), 
                    bg=COLORS["bg_medium"], 
                    fg=COLORS["text_secondary"],
                    justify="center",
                    wraplength=760)  # Ensures the text wraps neatly inside the width
info_text.pack(padx=20)


# Footer with version info
footer_frame = tk.Frame(root, bg=COLORS["bg_dark"], height=40)
footer_frame.pack(fill="x", side="bottom")

version_label = tk.Label(footer_frame, text="v1.0.0", 
                        font=("Segoe UI", 10), 
                        fg=COLORS["text_secondary"], 
                        bg=COLORS["bg_dark"])
version_label.pack(side="right", padx=20, pady=10)

# Start the autostart function after 1 second
root.after(1000, autostart_prompt)

# Run the application
root.mainloop()