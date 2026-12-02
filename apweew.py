from flask import Flask, render_template, request, jsonify
import requests
import google.generativeai as genai
import os

app = Flask(__name__)

# உங்கள் இலவச Gemini API Key-ஐ இங்கே கொடுக்கவும் (Google AI Studio-வில் பெறலாம்)
genai.configure(api_key="AIzaSyD1UGiv_Yx9akVeuadi_ldTJ-mQQfAi14U")
model = genai.GenerativeModel('gemini-1.5-flash')

@app.route('/')
def index():
    return render_template('index.html')

# 1. Live Environment API (Open-Meteo)
@app.route('/api/environment', methods=['POST'])
def get_environment():
    data = request.json
    lat, lon = data.get('lat'), data.get('lon')
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation&hourly=rain&timezone=auto"
    res = requests.get(url).json()
    return jsonify(res)

# 2. AI Master Route (Disease, Soil, Crop, Market)
@app.route('/api/ai_analyze', methods=['POST'])
def ai_analyze():
    data = request.json
    module = data.get('module')
    prompt = ""

    if module == "disease":
        prompt = f"""You are an Agri-Expert. Analyze the plant disease. Provide JSON output ONLY: 
        {{"plant_name": "...", "disease_name_tamil": "...", "report_tamil": "...", "artificial_fertilizer_tamil": "...", "natural_fertilizer_tamil": "...", "youtube_search_queries": ["..."]}}"""
    
    elif module == "soil":
        prompt = f"""Analyze this soil data/image at Location: {data.get('loc')}. Provide JSON output ONLY:
        {{"recommended_crop": "...", "profit_reason": "...", "artificial_fertilizers": "...", "natural_fertilizers": "...", "avoid_fertilizers": "..."}}"""
    
    elif module == "crop":
        prompt = f"""Based on location {data.get('loc')} and current month, suggest crops. JSON output ONLY:
        {{"crops": [{"name": "...", "reason": "...", "expected_profit": "..."}]}}"""
    
    elif module == "market":
        prompt = f"""Act as a real-time market predictor for {data.get('loc')} for {data.get('type')} ({data.get('item')}). JSON output ONLY:
        {{"current_price": "...", "future_prediction": "...", "trend_reason": "..."}}"""

    # Call Gemini AI
    try:
        response = model.generate_content(prompt)
        # Clean JSON markdown if present
        result_text = response.text.replace('```json', '').replace('```', '')
        return jsonify({"result": result_text})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(debug=True)