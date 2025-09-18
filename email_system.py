import imaplib
import email
import speech_recognition as sr
import pyttsx3
import smtplib
import time
import tkinter as tk
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from bs4 import BeautifulSoup
import os

# Initialize text-to-speech engine
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Speed of speech
engine.setProperty('volume', 1)  # Volume level

# Global variables
current_status = None
status_label = None
root = None

def update_status(message, color="#BB86FC"):
    """Update status in the GUI if available"""
    if current_status and status_label:
        current_status.set(message)
        status_label.config(fg=color)
        root.update()
    print(message)

def speak(text):
    """Function to play system audio without using MP3 files."""
    if current_status:
        update_status("🔊 Speaking: " + text[:30] + "..." if len(text) > 30 else text)
    engine.say(text)
    engine.runAndWait()
    if current_status:
        update_status("Ready")

def listen():
    """Function to listen to user input and recognize speech."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        if current_status:
            update_status("🎤 Listening...", "#03DAC5")
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=1)
        audio = r.record(source, duration=5)
        try:
            if current_status:
                update_status("⚙️ Processing speech...", "#BB86FC")
            text = r.recognize_google(audio)
            print(f"You said: {text}")
            if current_status:
                update_status(f"✓ Recognized: {text}", "#03DAC5")
            speak(f"You said: {text}")
            return text.lower()
        except sr.UnknownValueError:
            if current_status:
                update_status("❌ Speech not recognized", "#CF6679")
            speak("Sorry, I could not understand. Please try again.")
            return listen()  # Retry
        except sr.RequestError:
            if current_status:
                update_status("❌ Speech recognition error", "#CF6679")
            speak("Could not connect to the speech recognition service.")
            return None

def generate_email_body(subject, details):
    """Function to generate formatted email body using NLP logic"""
    update_status("🧠 Generating email content with NLP...", "#BB86FC")
    
    # Extract basic information from the details
    details = details.lower()
    
    # Basic NLP templates based on subject keywords
    if "reschedule" in subject.lower() or "schedule" in subject.lower() or "meeting" in subject.lower():
        # Extract date and time if available
        time_mentioned = None
        date_mentioned = None
        
        # Simple extraction of time (very basic)
        time_indicators = ["am", "pm", "a.m", "p.m"]
        for indicator in time_indicators:
            if indicator in details:
                # Look for pattern like "X:XX am/pm"
                words = details.split()
                for i, word in enumerate(words):
                    if indicator in word and i > 0:
                        potential_time = words[i-1] + " " + word
                        if ":" in potential_time or any(char.isdigit() for char in potential_time):
                            time_mentioned = potential_time
        
        # Simple extraction of date (very basic)
        months = ["january", "february", "march", "april", "may", "june", "july", 
                 "august", "september", "october", "november", "december"]
        month_abbr = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
        
        for month in months + month_abbr:
            if month in details:
                words = details.split()
                for i, word in enumerate(words):
                    if month in word.lower():
                        # Look for date pattern
                        start_idx = max(0, i-1)
                        end_idx = min(len(words), i+2)
                        date_part = " ".join(words[start_idx:end_idx])
                        if any(char.isdigit() for char in date_part):
                            date_mentioned = date_part
                            break
        
        # Meeting with whom?
        with_person = "the team"
        if "with" in details:
            with_index = details.find("with")
            potential_person = details[with_index+5:with_index+30]
            potential_person = potential_person.split(" at ")[0] if " at " in potential_person else potential_person
            if potential_person and len(potential_person) > 2:
                with_person = potential_person
        
        # Generate appropriate email body
        body = f"""Dear Sir/Madam,

This is to inform you that the meeting with {with_person} has been """
        
        if "reschedule" in subject.lower():
            body += "rescheduled "
        else:
            body += "scheduled "
        
        if time_mentioned:
            body += f"to {time_mentioned} "
        
        if date_mentioned:
            body += f"on {date_mentioned}. "
        else:
            body += ". "
        
        body += """

Please make a note of this in your calendar. If you have any conflicts or questions, please let me know.

Thank you,
Parinita Patil"""

    elif "application" in subject.lower():
        position = "the position" 
        for word in details.split():
            if len(word) > 3 and word not in ["for", "the", "your", "application"]:
                position = word
                break
                
        body = f"""Dear Hiring Manager,

I am writing to express my interest in {position} position at your esteemed organization. 

{details}

I believe my skills and experiences make me a strong candidate for this role. Please find my resume attached for your review.

Thank you for considering my application. I look forward to the opportunity to discuss how I can contribute to your team.

Sincerely,
Parinita Patil"""

    elif "thank" in subject.lower() or "thanks" in subject.lower():
        body = f"""Dear Recipient,

I wanted to take a moment to express my sincere thanks for {details}.

Your support/help/guidance has been invaluable, and I truly appreciate the time and effort you've dedicated.

Best regards,
Parinita Patil"""

    else:
        # Generic template for other types of emails
        body = f"""Dear Recipient,

I'm writing regarding {subject}.

{details}

Thank you for your attention to this matter.

Best regards,
Parinita Patil"""

    return body

def compose_email():
    """Function to compose and send an email"""
    try:
        update_status("📝 Composing new email...", "#BB86FC")
        speak("Please enter subject")
        print("Please enter subject")
        subject = listen()
        
        speak("Please mention the specific details to add")
        print("Please mention the specific details to add")
        details = listen()
        
        # Use NLP to generate email body
        body = generate_email_body(subject, details)
        
        # Let user know what was generated
        update_status("✏️ Email draft generated", "#03DAC5")
        speak("I've drafted an email based on your input. Here's what I've written:")
        
        # Preview the first 50 words or so
        preview_words = body.split()[:30]
        preview = " ".join(preview_words) + ("..." if len(body.split()) > 30 else "")
        speak(preview)
        
        speak("Would you like to send this email as is, edit it, or start over?")
        choice = listen()
        
        if "edit" in choice:
            speak("Please say what you'd like the email to say instead")
            body = listen()
        elif "start" in choice or "over" in choice:
            return compose_email()  # Start over
        elif "send" not in choice and "yes" not in choice and "ok" not in choice:
            speak("I'll assume you want to proceed with the current draft")
        
        speak("Please say the receiver's email ID")
        print("Receiver Email ID:")
        receiver_input = listen().replace(" ", "")
        receiver_email = receiver_input if "@" in receiver_input else receiver_input + "@gmail.com"
        
        speak("Do you want to attach a file? Say yes or no")
        print("Do you want to attach a file? (Yes/No)")
        attach_choice = listen()
        
        update_status("⚙️ Preparing email...", "#BB86FC")
        msg = MIMEMultipart()
        msg['From'] = "vmailsys123@gmail.com"
        msg['To'] = receiver_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, "plain"))
        
        # Only proceed with attachment if user says yes
        if attach_choice.lower() in ["yes", "yeah", "sure", "ok", "okay"]:
            speak("Please say the file name you want to attach without the extension")
            print("Please say the file name (without extension)")
            file_name = listen()
            
            speak("Please specify the file type. Say PDF, Word, Image, or Other")
            print("Please specify: PDF, Word, Image, or Other")
            file_type = listen().lower()
            
            # Define the base directory
            base_dir = "D:/FinalYearProject/100% code/100% code/"
            
            # Handle different file types
            if file_type in ["pdf", "document", "pdf document"]:
                file_path = f"{base_dir}{file_name}.pdf"
                file_extension = "pdf"
            elif file_type in ["word", "doc", "docx", "word document"]:
                # Try both doc and docx extensions
                if os.path.exists(f"{base_dir}{file_name}.docx"):
                    file_path = f"{base_dir}{file_name}.docx"
                    file_extension = "docx"
                else:
                    file_path = f"{base_dir}{file_name}.doc"
                    file_extension = "doc"
            elif file_type in ["image", "picture", "photo", "jpg", "jpeg", "png"]:
                # Try common image formats
                file_extension = None
                for ext in [".jpg", ".jpeg", ".png", ".gif"]:
                    if os.path.exists(f"{base_dir}{file_name}{ext}"):
                        file_path = f"{base_dir}{file_name}{ext}"
                        file_extension = ext.replace(".", "")
                        break
                if file_extension is None:  # If no matching file is found
                    speak("Image file not found. Please try again.")
                    print("Image file not found.")
                    # Continue sending without attachment instead of returning
                    update_status("📤 Sending email without attachment...", "#BB86FC")
            elif file_type in ["other", "different"]:
                speak("Please say the file extension without the dot")
                print("Please say the file extension (without the dot)")
                file_extension = listen().lower().replace(".", "")
                file_path = f"{base_dir}{file_name}.{file_extension}"
            else:
                # Default to PDF if no clear type is specified
                file_path = f"{base_dir}{file_name}.pdf"
                file_extension = "pdf"
            
            # Update status and attach the file
            update_status("📎 Attaching file...", "#BB86FC")
            try:
                with open(file_path, "rb") as attachment:
                    # Set appropriate MIME type based on file extension
                    if file_extension in ["jpg", "jpeg", "png", "gif"]:
                        mime_type = f"image/{file_extension}"
                    elif file_extension in ["pdf"]:
                        mime_type = "application/pdf"
                    elif file_extension in ["doc", "docx"]:
                        mime_type = "application/msword"
                    else:
                        mime_type = "application/octet-stream"
                    
                    part = MIMEBase(*mime_type.split("/"))
                    part.set_payload(attachment.read())
                    encoders.encode_base64(part)
                    part.add_header("Content-Disposition", f"attachment; filename={file_name}.{file_extension}")
                    msg.attach(part)
                    speak(f"File {file_name}.{file_extension} attached successfully.")
                    print(f"File attached: {file_name}.{file_extension}")
            except FileNotFoundError:
                speak(f"File {file_name}.{file_extension} not found. Sending email without attachment.")
                print(f"File not found: {file_path}")
        else:
            speak("No attachment selected. Proceeding to send email.")
            print("No attachment selected.")
        
        # Send the email (moved outside the attachment logic)
        update_status("📤 Sending email...", "#BB86FC")
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login("vmailsys123@gmail.com", "hxudbpvrjezatckp")
        server.sendmail("vmailsys123@gmail.com", receiver_email, msg.as_string())
        server.quit()
        
        update_status("✅ Email sent successfully!", "#03DAC5")
        speak("Congratulations! Your mail has been sent.")
        print("Mail sent successfully!")
        return True
    except Exception as e:
        update_status(f"❌ Error: {str(e)}", "#CF6679")
        print("Error:", str(e))
        speak("An error occurred. Please try again.")
        return False
def check_inbox():
    """Function to check inbox"""
    try:
        update_status("📩 Connecting to inbox...", "#BB86FC")
        # Connect to Gmail IMAP Server
        mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
        mail.login('vmailsys123@gmail.com', 'hxudbpvrjezatckp')  # Use App Password

        # Select inbox
        mail.select("Inbox")

        # Count total emails
        status, total_mails = mail.search(None, 'ALL')
        total_count = len(total_mails[0].split())

        # Count unseen (unread) emails
        status, unseen_mails = mail.search(None, 'UNSEEN')
        unseen_count = len(unseen_mails[0].split()) if unseen_mails[0] else 0

        update_status(f"📊 Found {total_count} total, {unseen_count} unread emails", "#03DAC5")
        # Speak email counts
        speak(f"You have {total_count} total emails.")
        speak(f"You have {unseen_count} unread emails.")

        print(f"Total Emails: {total_count}")
        print(f"Unread Emails: {unseen_count}\n")

        # Fetch the latest emails (up to 5)
        mail_ids = unseen_mails[0].split()[:5] if unseen_mails[0] else []
        
        if not mail_ids:
            update_status("📭 No new emails found", "#BB86FC")
            speak("You have no new emails.")
            print("No new emails found.")
        else:
            update_status(f"📬 Reading {len(mail_ids)} unread emails...", "#BB86FC")
            speak(f"Reading {len(mail_ids)} unread emails.")
            print(f"Fetching {len(mail_ids)} unread emails...")
        
        for i, num in enumerate(mail_ids, 1):
            update_status(f"📧 Reading email {i} of {len(mail_ids)}...", "#BB86FC")
            status, email_data = mail.fetch(num, "(RFC822)")
            
            if not email_data or email_data[0] is None:
                print(f"Failed to fetch email {num}")
                continue
        
            raw_email = email_data[0][1]
            email_message = email.message_from_bytes(raw_email)
        
            sender = email_message["From"]
            subject = email_message["Subject"] or "(No subject)"
        
            speak(f"Email {i}. From: {sender}. Subject: {subject}.")
            print(f"From: {sender}")
            print(f"Subject: {subject}")
        
            # Extract email body
            body_text = None
            for part in email_message.walk():
                if part.get_content_type() == "text/plain":
                    charset = part.get_content_charset() or "utf-8"
                    body_text = part.get_payload(decode=True).decode(charset, errors="ignore")
                    break
        
            if body_text:
                preview_body = body_text[:200]  # Limit to 200 characters
                speak(f"Email Body Preview: {preview_body}")
                print(f"Body Preview:\n{preview_body}\n")
                
                speak("Do you want me to read the full email? Say yes or no.")
                full_read = listen()
                if full_read in ["yes", "yeah", "sure"]:
                    update_status("📖 Reading full email...", "#BB86FC")
                    speak(f"Full email body: {body_text}")
            else:
                speak("This email does not contain plain text content.")
                print("No plain text content found.")
                
            # Ask if user wants to continue to next email
            if i < len(mail_ids):
                speak("Do you want to continue to the next email? Say yes or no.")
                continue_choice = listen()
                if continue_choice not in ["yes", "yeah", "sure"]:
                    break
        
        mail.logout()
        update_status("✅ Finished reading emails", "#03DAC5")
        return True
    except Exception as e:
        update_status(f"❌ Error: {str(e)}", "#CF6679")
        print("Error:", str(e))
        speak("An error occurred while checking emails.")
        return False

def delete_email():
    """Function to delete an email"""
    try:
        update_status("🗑️ Preparing to delete email...", "#BB86FC")
        imap = imaplib.IMAP4_SSL("imap.gmail.com")
        imap.login('vmailsys123@gmail.com', 'hxudbpvrjezatckp')
        imap.select("INBOX")
        
        speak("Please speak the subject of the email you want to delete")
        subject_to_delete = listen()
        
        update_status(f"🔍 Searching for emails with subject: {subject_to_delete}", "#BB86FC")
        status, messages = imap.search(None, f'SUBJECT "{subject_to_delete}"')
        messages = messages[0].split()
        
        if not messages:
            speak("No emails found with that subject. Please try again.")
            update_status("❌ No matching emails found", "#CF6679")
            imap.close()
            imap.logout()
            return False
        
        speak(f"Found {len(messages)} emails with that subject. Deleting now.")
        update_status(f"🗑️ Deleting {len(messages)} emails...", "#BB86FC")
        for mail_id in messages:
            imap.store(mail_id, "+FLAGS", "\\Deleted")
        
        imap.expunge()
        imap.close()
        imap.logout()
        
        update_status("✅ Emails deleted successfully", "#03DAC5")
        speak(f"{len(messages)} emails have been successfully deleted.")
        return True
    except Exception as e:
        update_status(f"❌ Error: {str(e)}", "#CF6679")
        print("Error:", str(e))
        speak("An error occurred while deleting the email.")
        return False

def email_system(root_window=None, status_var=None, status_widget=None):
    """Main function to run the email system"""
    global root, current_status, status_label
    
    # Set up GUI connection if available
    if root_window and status_var and status_widget:
        root = root_window
        current_status = status_var
        status_label = status_widget
    
    # Announce Project Name
    speak("Voice Email System for Blind People")
    print("Voice Email System for Blind People")
    
    running = True
    
    while running:
        # Menu options
        speak("Option 1. Compose your mail")
        print("1. Compose Your Mail")

        speak("Option 2. Check your inbox")
        print("2. Check Your Inbox")

        speak("Option 3. Delete your mail")
        print("3. Delete Your Mail")

        speak("Please speak your choice")
        choice = listen()

        if choice in ['1', 'one', 'when', 'compose', 'compose mail', 'send', 'send mail']:
            compose_email()
        elif choice in ['2', 'two', 'to', 'Tu', '2 2', 'Option 2. Check your inbox', 'Option 2', 'check', 'inbox']:
            check_inbox()
        elif choice in ['3', 'three', 'tree', 'delete', 'remove']:
            delete_email()
        elif choice in ['exit', 'quit', 'close', 'end']:
            # Immediately close the application when exit/quit is said
            update_status("👋 Ending session", "#03DAC5")
            speak("Thank you for using Voice Email System. Goodbye!")
            if root_window:
                root_window.after(1000, root_window.destroy)  # Wait 1 second to finish speaking then close
            return False
        else:
            update_status("❌ Invalid choice", "#CF6679")
            speak("Invalid choice. Please try again.")
            continue
            
        # Ask if user wants to continue
        update_status("🤔 Waiting for next action...", "#BB86FC")
        speak("Would you like to continue with the same activity, change your choice, or end the session?")
        speak("Say 'continue' to repeat the same action, 'change' to select a different option, or 'end' to quit.")
        
        continuation = listen()
        
        if continuation in ['end', 'quit', 'exit', 'close', 'finish']:
            update_status("👋 Ending session", "#03DAC5")
            speak("Thank you for using Voice Email System. Goodbye!")
            if root_window:
                root_window.after(1000, root_window.destroy)  # Wait 1 second to finish speaking then close
            running = False
        elif continuation in ['change', 'different', 'new', 'another']:
            update_status("🔄 Changing option", "#BB86FC")
            speak("Let's try a different option.")
            # The loop will continue and show the menu again
        elif continuation in ['continue', 'same', 'repeat', 'again']:
            update_status("🔁 Repeating the same action", "#BB86FC")
            speak("Repeating your previous action.")
            # Repeat the same action
            if choice in ['1', 'one', 'when', 'compose', 'compose mail', 'send', 'send mail']:
                compose_email()
            elif choice in ['2', 'two', 'to', 'Tu', '2 2', 'Option 2. Check your inbox', 'Option 2', 'check', 'inbox']:
                check_inbox()
            elif choice in ['3', 'three', 'tree', 'delete', 'remove']:
                delete_email()
        else:
            update_status("🔄 Returning to main menu", "#BB86FC")
            speak("I didn't understand your choice. Let's go back to the main menu.")
            # The loop will continue and show the menu again
    
    # Return to main menu or close as needed
    if root_window:
        update_status("Ready")
    return

def main():
    """Main function to set up GUI and call email system"""
    global root, current_status, status_label
    
    # Create GUI
    root = tk.Tk()
    root.title("Voice Email System for Blind People")
    root.geometry("800x600")
    root.configure(bg="#121212")  # Dark theme
    
    # Status variable
    current_status = tk.StringVar()
    current_status.set("Welcome to Voice Email System")
    
    # Main frame
    main_frame = tk.Frame(root, bg="#121212", padx=20, pady=20)
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Title
    title_label = tk.Label(main_frame, text="Voice Email System for Blind People", 
                          font=("Arial", 24, "bold"), bg="#121212", fg="#BB86FC")
    title_label.pack(pady=20)
    
    # Status display
    status_frame = tk.Frame(main_frame, bg="#1E1E1E", bd=2, relief=tk.GROOVE, padx=10, pady=10)
    status_frame.pack(fill=tk.X, pady=20)
    
    status_label = tk.Label(status_frame, textvariable=current_status, font=("Arial", 14),
                           bg="#1E1E1E", fg="#BB86FC", justify=tk.LEFT)
    status_label.pack(fill=tk.X)
    
    # Instructions
    instr_label = tk.Label(main_frame, text="The system will automatically start and guide you through voice commands.\n"
                          "Say 'exit' or 'quit' at any time to close the application.",
                          font=("Arial", 12), bg="#121212", fg="#FFFFFF", justify=tk.LEFT)
    instr_label.pack(pady=20)
    
    # Auto-start the email system after a short delay (to allow window to fully render)
    root.after(1000, lambda: email_system(root, current_status, status_label))
    
    return root

# If run directly (not imported)
if __name__ == "__main__":
    root = main()
    root.mainloop()