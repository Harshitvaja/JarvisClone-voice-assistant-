import speech_recognition as sr
import pyttsx3
import webbrowser
import os
import subprocess
import datetime
import sys
import platform

class JarvisClone:
    def __init__(self):
        """Initialize the voice assistant"""
        self.engine = pyttsx3.init()
        self.setup_voice()
        
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        with self.microphone as source:
            print("Adjusting for ambient noise... Please wait.")
            self.recognizer.adjust_for_ambient_noise(source)
            print("Ready!")
    
    def setup_voice(self):
        """Configure the text-to-speech engine"""
        voices = self.engine.getProperty('voices')
        if len(voices) > 1:
            self.engine.setProperty('voice', voices[1].id) 
        else:
            self.engine.setProperty('voice', voices[0].id)  
        
        self.engine.setProperty('rate', 180)  
        self.engine.setProperty('volume', 0.9)  
    
    def speak(self, text):
        """Convert text to speech"""
        print(f"Jarvis: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
    
    def take_command(self):
        """Listen for voice commands and convert to text"""
        try:
            with self.microphone as source:
                print("Listening...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            print("Recognizing...")
            
            # Try online recognition with better error handling
            try:
                query = self.recognizer.recognize_google(audio, language='en-US')
                print(f"User said: {query}")
                return query.lower()
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
                if "getaddrinfo failed" in str(e) or "network" in str(e).lower():
                    self.speak("I cannot connect to the speech service. Please check your internet connection.")
                else:
                    self.speak("Sorry, I'm having trouble with the speech service.")
                return "error"
            except sr.UnknownValueError:
                print("Could not understand audio")
                self.speak("Sorry, I didn't catch that. Could you please repeat?")
                return "error"
            
        except sr.WaitTimeoutError:
            print("Listening timeout")
            return "timeout"
        except Exception as e:
            print(f"Error: {e}")
            return "error"
    
    def get_current_time(self):
        """Get and speak the current time"""
        now = datetime.datetime.now()
        time_string = now.strftime("%I:%M %p")
        date_string = now.strftime("%A, %B %d, %Y")
        
        response = f"The current time is {time_string} on {date_string}"
        self.speak(response)
    
    def open_application(self, app_name):
        """Open applications based on the operating system"""
        system = platform.system().lower()
        
        try:
            if "chrome" in app_name:
                if system == "windows":
                    subprocess.run(["start", "chrome"], shell=True, check=True)
                elif system == "darwin":  
                    subprocess.run(["open", "-a", "Google Chrome"], check=True)
                else:  
                    subprocess.run(["google-chrome"], check=True)
                self.speak("Opening Google Chrome")
                
            elif "notepad" in app_name:
                if system == "windows":
                    subprocess.run(["notepad"], check=True)
                elif system == "darwin":  
                    subprocess.run(["open", "-a", "TextEdit"], check=True)
                else:  
                    subprocess.run(["gedit"], check=True)
                self.speak("Opening Notepad")
                
            elif "vs code" in app_name or "visual studio code" in app_name:
                if system == "windows":
                    subprocess.run(["code"], check=True)
                elif system == "darwin": 
                    subprocess.run(["open", "-a", "Visual Studio Code"], check=True)
                else:  
                    subprocess.run(["code"], check=True)
                self.speak("Opening Visual Studio Code")
                
            elif "calculator" in app_name:
                if system == "windows":
                    subprocess.run(["calc"], check=True)
                elif system == "darwin": 
                    subprocess.run(["open", "-a", "Calculator"], check=True)
                else: 
                    subprocess.run(["gnome-calculator"], check=True)
                self.speak("Opening Calculator")
                
            else:
                self.speak(f"Sorry, I don't know how to open {app_name}")
                
        except subprocess.CalledProcessError:
            self.speak(f"Sorry, I couldn't open {app_name}. Please make sure it's installed.")
        except FileNotFoundError:
            self.speak(f"Sorry, I couldn't find {app_name} on your system.")
    
    def search_web(self, query):
        """Search the web using the default browser"""
        try:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            self.speak(f"Searching for {query} on Google")
        except Exception as e:
            print(f"Error opening browser: {e}")
            self.speak("Sorry, I couldn't open the browser for the search.")
    
    def greet_user(self):
        """Greet the user based on the time of day"""
        hour = datetime.datetime.now().hour
        
        if 0 <= hour < 12:
            greeting = "Good morning!"
        elif 12 <= hour < 17:
            greeting = "Good afternoon!"
        else:
            greeting = "Good evening!"
        
        welcome_message = f"{greeting} I am Jarvis, your personal voice assistant. How can I help you today?"
        self.speak(welcome_message)
    
    def process_command(self, command):
        """Process and execute voice commands"""
        if command in ["error", "timeout"]:
            return True 
        
        if any(word in command for word in ["exit", "quit", "bye", "goodbye", "jay shri krishna"]):
            self.speak(f"{command}! Have a great day!")
            return False
        
        elif "time" in command:
            self.get_current_time()
        
        elif "open" in command:
            app_name = command.replace("open", "").strip()
            if app_name:
                self.open_application(app_name)
            else:
                self.speak("What would you like me to open?")
        
        elif "search" in command:
            search_query = command.replace("search", "").strip()
            if search_query:
                self.search_web(search_query)
            else:
                self.speak("What would you like me to search for?")
        
        elif "help" in command:
            help_text = """I can help you with the following commands:
            - Open applications like Chrome, Notepad, or VS Code
            - Search the web by saying 'search' followed by your query
            - Tell you the current time
            - Say 'exit' or 'quit' to stop the assistant"""
            self.speak(help_text)
        
        else:
            self.speak("I'm not sure how to help with that. Try saying 'help' to see what I can do.")
        
        return True 
    
    def run(self):
        """Main loop for the voice assistant"""
        self.greet_user()
        
        while True:
            try:
                command = self.take_command()
                if not self.process_command(command):
                    break 
            except KeyboardInterrupt:
                self.speak("Goodbye!")
                break
            except Exception as e:
                print(f"Unexpected error: {e}")
                self.speak("Sorry, something went wrong. Let me try again.")

def main():
    """Main function to start the voice assistant"""
    try:
        jarvis = JarvisClone()
        jarvis.run()
    except KeyboardInterrupt:
        print("\nProgram interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Failed to initialize Jarvis: {e}")
        print("Please make sure all required libraries are installed.")
        sys.exit(1)

if __name__ == "__main__":
    main()