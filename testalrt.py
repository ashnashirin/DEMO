import requests

url = "http://127.0.0.1:5000/send-alert"
data = {"type": "critical", "message": "Fire alarm in Zone A!"}

response = requests.post(url, json=data)  # <-- note the `json=data` here
print(response.json())