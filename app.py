from flask import Flask, render_template, request, jsonify
import requests
from google import genai
from google.genai import types # முக்கிமான புதிய வரி
import base64
from io import BytesIO
from PIL import Image

app = Flask(__name__)

# உங்களின் உண்மையான API Key-ஐ இங்கே போடவும்
client = genai.Client(api_key="AIzaSyBSdGWn5lLvPljPsqRLxfLM6AXSQ2jt0_s")

MODEL_ID = 'gemini-2.5-flash'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/environment', methods=['POST'])
def get_environment():
    data = request.json
    lat, lon = data.get('lat'), data.get('lon')
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation&hourly=temperature_2m,rain&timezone=auto"
    res = requests.get(url).json()
    return jsonify(res)

@app.route('/api/ai_analyze', methods=['POST'])
def ai_analyze():
    data = request.json
    module = data.get('module')
    prompt = ""
    img = None

    if 'image' in data and data['image']:
        img_data = data['image'].split(',')[1]
        img = Image.open(BytesIO(base64.b64decode(img_data)))

    try:
        if module == "disease":
            prompt = """Analyze this plant image. Provide output in Tamil. Format STRICTLY as JSON without any markdown formatting:
            {"plant_name": "...", "disease": "...", "report": "...", "artificial_fert": "...", "natural_fert": "...", "making_guide": "...", "youtube_links": ["https://youtube.com/results?search_query=..."]}"""
        
        elif module == "soil":
            prompt = f"""Act as a Soil Scientist for location {data.get('loc')}. Soil Info: {data.get('details')}. Suggest crops & fertilizers in Tamil. Format STRICTLY as JSON without any markdown:
            {{"suggested_crop": "...", "profit_reason": "...", "artificial_fert": "...", "natural_fert": "...", "avoid": "..."}}"""
        
        elif module == "crop":
            prompt = f"""Location: {data.get('loc')}. Current Month: {data.get('month')}. Suggest high-profit crops in Tamil. Format STRICTLY as JSON without any markdown:
            {{"recommendations": [{{"crop": "...", "reason": "...", "expected_profit": "..."}}]}}"""
        
        elif module == "market":
            prompt = f"""Act as a real-time market predictor for {data.get('market_name')} in {data.get('loc')} for {data.get('type')}. Provide current estimated price and future trend in Tamil. Format STRICTLY as JSON without any markdown:
            {{"items": [{{"name": "...", "current_price": "...", "predicted_price": "...", "trend_reason": "..."}}]}}"""

        contents = [prompt, img] if img else [prompt]
        
        # Here is the magic fix: forcing JSON format at the API level
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            )
        )
        
        return jsonify({"result": response.text})
        
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(debug=True)