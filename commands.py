import datetime
import wikipedia
import webbrowser
import os
import requests
import pyjokes
import pyautogui
import time
import subprocess
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import sys
import threading
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL
from ctypes import cast, POINTER
import screen_brightness_control as sbc
from speak import speak
from listen import listen
from config import NEWS_API_KEY, WEATHER_API_KEY, APP_PATHS, WEBSITE_URLS, SPOTIPY_CLIENT_ID, SPOTIPY_CLIENT_SECRET, SPOTIPY_REDIRECT_URI, TODO_FILE, is_background_task_running

def _get_spotify_client_and_device():
    try:
        auth_manager = SpotifyOAuth(client_id=SPOTIPY_CLIENT_ID,
                                 client_secret=SPOTIPY_CLIENT_SECRET,
                                 redirect_uri=SPOTIPY_REDIRECT_URI,
                                 scope="user-modify-playback-state user-read-playback-state")
        sp = spotipy.Spotify(auth_manager=auth_manager)
        
        devices = sp.devices()
        if not devices or not devices['devices']:
            speak("No active Spotify device found. Please start playing music on a device first.")
            return None, None
            
        device_id = devices['devices'][0]['id']
        return sp, device_id
    except Exception as e:
        speak("Could not connect to Spotify. Please check your credentials in the config file.")
        print(f"Spotify Connection Error: {e}")
        return None, None

def _read_todos():
    if not os.path.exists(TODO_FILE):
        return []
    with open(TODO_FILE, "r") as f:
        tasks = [line.strip() for line in f.readlines() if line.strip()]
    return tasks

def _write_todos(tasks):
    with open(TODO_FILE, "w") as f:
        for task in tasks:
            f.write(task + "\n")

def add_todo(task):
    if not task:
        speak("I didn't hear a task to add.")
        return
    tasks = _read_todos()
    tasks.append(task)
    _write_todos(tasks)
    speak(f"Okay, I've added '{task}' to your list.")
    show_todos(speak_if_empty=False) 

def show_todos(speak_if_empty=True):
    tasks = _read_todos()
    if not tasks:
        print("\n--- Your To-Do List is empty. ---")
        if speak_if_empty:
            speak("Your to-do list is empty.")
    else:
        print("\n--- Your To-Do List ---")
        for i, task in enumerate(tasks, 1):
            print(f"{i}. {task}")
        print("------------------------")

def complete_todo(task_number_str):
    try:
        task_number = int(task_number_str)
        tasks = _read_todos()
        if 0 < task_number <= len(tasks):
            removed_task = tasks.pop(task_number - 1)
            _write_todos(tasks)
            speak(f"Completed: {removed_task}")
            show_todos(speak_if_empty=False) 
        else:
            speak("That task number is not on your list.")
    except ValueError:
        speak("Sorry, I didn't understand the task number.")
    except Exception as e:
        speak("Sorry, something went wrong while updating your list.")
        print(f"Error completing to-do: {e}")

def tell_time():
    str_time = datetime.datetime.now().strftime("%H:%M:%S")
    speak(f"Sir, the time is {str_time}")

def tell_date():
    today = datetime.date.today()
    speak(f"Today is {today.strftime('%B %d, %Y')}")

def tell_joke():
    joke = pyjokes.get_joke()
    speak(joke)

def search_wikipedia(query):
    speak("Searching Wikipedia...")
    try:
        results = wikipedia.summary(query, sentences=2)
        speak("According to Wikipedia")
        speak(results)
    except wikipedia.exceptions.PageError:
        speak(f"Sorry, I could not find any results for {query} on Wikipedia.")
    except wikipedia.exceptions.DisambiguationError:
        speak(f"{query} is a disambiguation page. Please be more specific.")

def get_weather(city="Delhi"):
    base_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    response = requests.get(base_url)
    data = response.json()
    if data["cod"] != "404":
        main = data["main"]
        weather = data["weather"][0]
        temperature = main["temp"]
        description = weather["description"]
        speak(f"The temperature in {city} is {temperature}°C with {description}.")
    else:
        speak("City not found.")

def open_app(app_name, app_paths):
    try:
        path = app_paths.get(app_name.lower())
        if not path:
            speak(f"Sorry, I don't have the path for {app_name}. Please add it to your config file.")
            return

        speak(f"Opening {app_name}")
        if ":" in path and not os.path.exists(path):
            os.system(f'start {path}')
        elif os.path.exists(path):
            os.startfile(path)
        else:
            speak(f"Sorry, the path for {app_name} seems to be invalid.")

    except Exception as e:
        speak(f"Sorry, I encountered an error while trying to open {app_name}.")
        print(f"Error in open_app: {e}")

def open_website(url):
    try:
        speak(f"Opening {url}")
        webbrowser.open(f"https://{url}")
    except Exception as e:
        speak(f"Sorry, I couldn't open the website {url}")
        print(f"Error in open_website: {e}")

def get_news():
    if not NEWS_API_KEY or NEWS_API_KEY == "YOUR_NEWS_API_KEY":
        speak("News API key is not configured. Please set it in the config.py file.")
        return
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        news_data = response.json()
        if news_data.get("status") == "ok":
            articles = news_data.get("articles", [])
            if articles:
                speak("Here are the top news headlines:")
                for i, article in enumerate(articles[:3]):
                    speak(f"Headline {i+1}: {article.get('title')}")
            else:
                speak("I couldn't find any top headlines at the moment.")
        else:
            speak("Sorry, I couldn't fetch the news. The API reported an error.")
    except Exception as e:
        speak("Sorry, something went wrong while fetching the news.")
        print(f"An unexpected error occurred in get_news: {e}")

def take_screenshot():
    speak("Taking a screenshot.")
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-M-S")
    filename = f"screenshot_{timestamp}.png"
    screenshot = pyautogui.screenshot()
    screenshot.save(filename)
    speak(f"Screenshot saved as {filename}")

def _timer_countdown(duration):
    is_background_task_running = True
    try:
        if duration > 10:
            time.sleep(duration - 10)
        countdown_start = min(duration, 10)
        for i in range(countdown_start, 0, -1):
            speak(str(i))
            time.sleep(1)
        speak("Time's up!")
    finally:
        is_background_task_running = False

def set_timer(duration_str):
    try:
        parts = duration_str.split()
        duration = 0
        if "minute" in duration_str:
            duration = int(parts[0]) * 60
        elif "second" in duration_str:
            duration = int(parts[0])
        if duration > 0:
            speak(f"Timer set for {duration_str}.")
            thread = threading.Thread(target=_timer_countdown, args=(duration,), daemon=True)
            thread.start()
        else:
            speak("Sorry, I didn't understand the duration.")
    except Exception as e:
        speak("Sorry, I couldn't set the timer.")
        print(f"Timer Error: {e}")

def search_web(query):
    if query:
        speak(f"Searching the web for {query}...")
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(search_url)
    else:
        speak("What would you like me to search for?")

def play_song(song_name):
    sp, device_id = _get_spotify_client_and_device()
    if not sp or not device_id:
        return
    
    speak(f"Playing {song_name} on Spotify...")
    results = sp.search(q=song_name, limit=1, type='track')
    if results['tracks']['items']:
        track_uri = results['tracks']['items'][0]['uri']
        sp.start_playback(device_id=device_id, uris=[track_uri])
    else:
        speak(f"Sorry, I couldn't find the song {song_name} on Spotify.")

def pause_music():
    sp, device_id = _get_spotify_client_and_device()
    if not sp or not device_id:
        return
    
    speak("Pausing music.")
    sp.pause_playback(device_id=device_id)

def resume_music():
    sp, device_id = _get_spotify_client_and_device()
    if not sp or not device_id:
        return
        
    speak("Resuming music.")
    sp.start_playback(device_id=device_id)

def next_track():
    sp, device_id = _get_spotify_client_and_device()
    if not sp or not device_id:
        return
        
    speak("Playing next track.")
    sp.next_track(device_id=device_id)

def set_volume(level):
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        
        volume.SetMasterVolumeLevelScalar(level / 100.0, None)
        speak(f"Volume set to {level} percent.")
    except Exception as e:
        speak("I was unable to change the volume.")
        print(f"Volume control error: {e}")

def set_brightness(level):
    try:
        sbc.set_brightness(level)
        speak(f"Brightness set to {level} percent.")
    except Exception as e:
        speak("I was unable to change the brightness.")
        print(f"Brightness control error: {e}")

def shutdown_computer():
    speak("Are you sure you want to shut down the computer? Please say yes or no.")
    confirmation = listen()
    if confirmation and "yes" in confirmation.lower():
        speak("Shutting down the computer.")
        os.system("shutdown /s /t 1")
    elif confirmation and "no" in confirmation.lower():
        speak("Shutdown cancelled.")
    else:
        speak("I didn't understand. Shutdown cancelled.")

def restart_computer():
    speak("Are you sure you want to restart the computer? Please say yes or no.")
    confirmation = listen()
    if confirmation and "yes" in confirmation.lower():
        speak("Restarting the computer.")
        os.system("shutdown /r /t 1")
    elif confirmation and "no" in confirmation.lower():
        speak("Restart cancelled.")
    else:
        speak("I didn't understand. Restart cancelled.")

def sleep_computer():
    speak("Are you sure you want to put the computer to sleep? Please say yes or no.")
    confirmation = listen()
    if confirmation and "yes" in confirmation.lower():
        speak("Putting the computer to sleep.")
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
    elif confirmation and "no" in confirmation.lower():
        speak("Sleep command cancelled.")
    else:
        speak("I didn't understand. Sleep command cancelled.")

def calculate(query):

    query = query.replace("plus", "+")
    query = query.replace("minus", "-")
    query = query.replace("times", "*")
    query = query.replace("x", "*")
    query = query.replace("divided by", "/")
    
    query = query.replace("what is", "").strip()

    try:
        import re
        match = re.search(r'(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)', query)
        
        if match:
            num1 = float(match.group(1))
            operator = match.group(2)
            num2 = float(match.group(3))
            
            result = 0
            if operator == '+':
                result = num1 + num2
            elif operator == '-':
                result = num1 - num2
            elif operator == '*':
                result = num1 * num2
            elif operator == '/':
                if num2 == 0:
                    speak("Error: Cannot divide by zero.")
                    return
                result = num1 / num2
            

            if result.is_integer():
                speak(f"The result is {int(result)}")
            else:
                speak(f"The result is {result:.2f}")
        else:
            speak("I couldn't understand the calculation. Please say it like 'what is 5 times 3'.")
            
    except Exception as e:
        print(f"Calculation Error: {e}")
        speak("Sorry, I couldn't perform that calculation.")

        