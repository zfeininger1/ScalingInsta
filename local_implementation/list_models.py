import google.generativeai as genai
import os

api_key = "AIzaSyBPitG6-QGWQFSoZM_eeOJ7D-Gq1-iXqoE"
genai.configure(api_key=api_key)

try:
    print("Listing models...")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
except Exception as e:
    print(f"Error: {e}")
