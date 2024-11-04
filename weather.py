import requests
from config import Config

# Weather API key setup
weather_api_key = Config.WEATHER_API_KEY

# Function to get weather information
def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api_key}&units=metric&lang=kr"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        if 'main' in data and 'weather' in data:
            temp = data['main'].get('temp')
            feels_like = data['main'].get('feels_like')
            temp_min = data['main'].get('temp_min')
            temp_max = data['main'].get('temp_max')
            weather_description = data['weather'][0].get('description')

            return temp, feels_like, temp_min, temp_max, weather_description
        else:
            print("날씨 정보를 가져오는 데 문제가 발생했습니다.")
            return None, None, None, None, None
    else:
        # Enhanced error message
        error_message = response.json().get("message", "API 요청이 실패했습니다.")
        print(f"Error {response.status_code}: {error_message}")
        return None, None, None, None, None