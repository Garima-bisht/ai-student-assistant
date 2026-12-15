import requests

response = requests.get("https://api.github.com")

print("Status Code:", response.status_code)
print("GitHub API Response:", response.json())