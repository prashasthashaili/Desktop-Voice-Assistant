from speak import speak
from listen import listen
import commands as cmd
import re
import time
from config import is_background_task_running, APP_PATHS

def main():

    speak("Initializing Assistant. How can I help you today?")
    
    while True:
        if not is_background_task_running:
            query = listen()

            if not query:
                speak("Sorry, I didn't catch that. Could you please repeat?")
                continue

            if 'hello' in query or 'hey' in query:
                speak("Hello Sir, how may I help you?")

            elif 'how are you' in query:
                speak("I am fine, Sir. What about you?")

            elif 'add' in query and ('list' in query or 'task' in query):
                task = query.split("add", 1)[1].replace('to my list', '').replace('task', '').strip()
                cmd.add_todo(task)
            
            elif ("what's on my" in query or 'show me my' in query or "what's in my" in query) and 'list' in query:
                cmd.show_todos()

            elif 'task' in query and ('completed' in query or 'complete' in query):
                match = re.search(r'task (\d+)', query)
                if match:
                    task_num = match.group(1)
                    cmd.complete_todo(task_num)
                else:
                    speak("Please specify which task number is completed.")

            elif 'music' in query:
                if 'pause' in query:
                    cmd.pause_music()
                elif 'next' in query:
                    cmd.next_track()
                elif 'play' in query:
                    song_name = query.replace('music', '').replace('play', '').strip()
                    if song_name:
                        cmd.play_song(song_name)
                    else:
                        cmd.resume_music()
                else:
                    song_name = query.replace('music', '').strip()
                    if song_name:
                        cmd.play_song(song_name)
                    else:
                        speak("What music would you like to play?")

            elif 'timer' in query:
                match = re.search(r'(\d+)\s+(second|seconds|minute|minutes)', query)
                if match:
                    duration_str = match.group(0)
                    cmd.set_timer(duration_str)
                else:
                    speak("I couldn't understand the timer duration.")

            elif 'calculate' in query or ("what is" in query and any(char.isdigit() for char in query)):
                calculation_query = query.replace('calculate', '').replace('what is', '').strip()
                cmd.calculate(calculation_query)

            elif 'search' in query:
                search_term = ""
                if " for " in query:
                    search_term = query.split(" for ")[-1].strip()
                else:
                    search_term = query.replace('search', '').strip()
                if search_term:
                    cmd.search_web(search_term)
                else:
                    speak("What would you like me to search for?")
                    follow_up = listen()
                    if follow_up:
                        cmd.search_web(follow_up)
            
            elif 'time' in query:
                cmd.tell_time()
            
            elif 'date' in query:
                cmd.tell_date()

            elif 'joke' in query:
                cmd.tell_joke()

            elif 'wikipedia' in query:
                speak("What should I search for on Wikipedia?")
                search_query = listen()
                if search_query:
                    cmd.search_wikipedia(search_query)
                else:
                    speak("I didn't hear a search query.")

            elif 'weather' in query:
                city = ""
                if " in " in query:
                    city = query.split(" in ")[-1].strip()
                if city:
                    cmd.get_weather(city)
                else:
                    speak("Which city's weather would you like to know?")
                    city_response = listen()
                    if city_response:
                        cmd.get_weather(city_response)
                    else:
                        speak("I didn't hear a city name.")
            
            elif 'news' in query:
                cmd.get_news()

            elif 'open' in query or 'start' in query:
                app_found = False
                for app_name in APP_PATHS.keys():
                    if app_name in query:
                        cmd.open_app(app_name, APP_PATHS) 
                        app_found = True
                        break
                
                if not app_found:
                    if 'google' in query:
                        cmd.open_website('google.com')
                    elif 'linkedin' in query:
                        cmd.open_website('linkedin.com')
                    elif 'youtube' in query:
                        cmd.open_website('youtube.com')
                    else:
                        speak("I don't know how to open that.")
            
            elif 'volume' in query:
                match = re.search(r'(\d+)', query)
                if match:
                    level = int(match.group(1))
                    if 0 <= level <= 100:
                        cmd.set_volume(level)
                    else:
                        speak("Please specify a volume level between 0 and 100.")
                else:
                    speak("I didn't understand the volume level. Please say, for example, 'set volume to 50'.")

            elif 'brightness' in query:
                match = re.search(r'(\d+)', query)
                if match:
                    level = int(match.group(1))
                    if 0 <= level <= 100:
                        cmd.set_brightness(level)
                    else:
                        speak("Please specify a brightness level between 0 and 100.")
                else:
                    speak("I didn't understand the brightness level. Please say, for example, 'set brightness to 75'.")
                    
            elif 'screenshot' in query:
                cmd.take_screenshot()
            
            elif 'restart' in query:
                cmd.restart_computer()
            
            elif 'sleep' in query:
                cmd.sleep_computer()
                
            elif 'shutdown' in query:
                cmd.shutdown_computer()

            elif 'goodbye' in query or 'exit' in query or 'stop' in query or 'bye' in query:
                speak("Goodbye Sir! Have a great day.")
                break

            else:
                speak("I am not sure how to respond to that.")
        else:
            time.sleep(0.1)

if __name__ == "__main__":
    main()

