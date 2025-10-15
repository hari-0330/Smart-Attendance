#!/usr/bin/env python3
"""
Stop and restart screenshot automation
"""
import requests

base_url = "http://127.0.0.1:8000"

print("Stopping existing automation...")
response = requests.post(f"{base_url}/screenshot/stop")
print(f"Stop response: {response.status_code} - {response.json()}")

print("\nStarting automation...")
response = requests.post(f"{base_url}/screenshot/start")
print(f"Start response: {response.status_code} - {response.json()}")

print("\nChecking status...")
response = requests.get(f"{base_url}/screenshot/status")
print(f"Status: {response.json()}")

print("\n✅ Done! Check backend console for logs.")
