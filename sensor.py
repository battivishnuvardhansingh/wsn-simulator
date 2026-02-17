import requests
import time

url = "http://127.0.0.1:5000/sensor"

# Same values to trigger redundancy

sensor_data = [
    {"sensor_id": "TEMP_1", "value": 28},
    {"sensor_id": "TEMP_2", "value": 34},
    {"sensor_id": "TEMP_3", "value": 42},

    {"sensor_id": "HUM_1", "value": 45},
    {"sensor_id": "HUM_2", "value": 68},
    {"sensor_id": "HUM_3", "value": 82},

    {"sensor_id": "AQI_1", "value": 55},
    {"sensor_id": "AQI_2", "value": 72},
    {"sensor_id": "AQI_3", "value": 110},

    {"sensor_id": "NOISE_1", "value": 40},
    {"sensor_id": "NOISE_2", "value": 65},
    {"sensor_id": "NOISE_3", "value": 85},

    {"sensor_id": "TRAFFIC_1", "value": 30},
    {"sensor_id": "TRAFFIC_2", "value": 75},
    {"sensor_id": "TRAFFIC_3", "value": 95}
]

for sensor in sensor_data:
    response = requests.post(url, json=sensor)
    result = response.json()
    print(result["message"])
    time.sleep(1)
