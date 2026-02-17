import requests
import time

# Fixed values to create redundancy
values = [45, 45, 45, 60, 60, 72, 72, 72, 55 , 21, 45]

for v in values:
    data = {
        "sensor_id": "Temp_1",
        "value": v
    }

    r = requests.post("http://127.0.0.1:5000/sensor", json=data)
    print("Temp_1:", r.json())

    time.sleep(2)
