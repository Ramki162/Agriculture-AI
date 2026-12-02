from flask import Flask, render_template, request, jsonify
import requests
from google import genai
import base64
from io import BytesIO
from PIL import Image

app = Flask(__name__)

# உங்களின் உண்மையான API Key-ஐ கீழே உள்ள "YOUR_GEMINI_API_KEY" என்ற இடத்தில் பேஸ்ட் செய்யவும்
client = genai.Client(api_key="AIzaSyBSdGWn5lLvPljPsqRLxfLM6AXSQ2jt0_s")

# நாம் டெர்மினலில் கண்டுபிடித்த லேட்டஸ்ட் மாடல்
MODEL_ID = 'gemini-2.5-flash'

@app.route('/')
def index():
    return render_template('index.html')

# 1. Live Environment (Time Series API)
@app.route('/api/environment', methods=['POST'])
def get_environment():
    data = request.json
    lat, lon = data.get('lat'), data.get('lon')
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation&hourly=temperature_2m,rain&timezone=auto"
    res = requests.get(url).json()
    return jsonify(res)

# 2. Master AI Route (Disease, Soil, Crop, Market)
@app.route('/api/ai_analyze', methods=['POST'])
def ai_analyze():
    data = request.json
    module = data.get('module')
    prompt = ""
    img = None

    # Handle Image if provided (Base64 to PIL Image)
    if 'image' in data and data['image']:
        img_data = data['image'].split(',')[1]
        img = Image.open(BytesIO(base64.b64decode(img_data)))

    try:
        if module == "disease":
            prompt = """Analyze this plant image. Provide output in Tamil. Format STRICTLY as JSON:
            {"plant_name": "...", "disease": "...", "report": "...", "artificial_fert": "...", "natural_fert": "...", "making_guide": "...", "youtube_links": ["https://youtube.com/results?search_query=..."]}"""
        
        elif module == "soil":
            prompt = f"""Act as a Soil Scientist for location {data.get('loc')}. Soil Info: {data.get('details')}. Suggest crops & fertilizers in Tamil. JSON strictly:
            {{"suggested_crop": "...", "profit_reason": "...", "artificial_fert": "...", "natural_fert": "...", "avoid": "..."}}"""
        
        elif module == "crop":
            prompt = f"""Location: {data.get('loc')}. Current Month: {data.get('month')}. Suggest high-profit crops in Tamil. JSON strictly:
            {{"recommendations": [{{"crop": "...", "reason": "...", "expected_profit": "..."}}]}}"""
        
        elif module == "market":
            prompt = f"""Act as a real-time market predictor for {data.get('market_name')} in {data.get('loc')} for {data.get('type')}. Provide current estimated price and future trend in Tamil. JSON strictly:
            {{"items": [{{"name": "...", "current_price": "...", "predicted_price": "...", "trend_reason": "..."}}]}}"""

        # Call AI using the NEW library syntax
        contents = [prompt, img] if img else [prompt]
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=contents
        )
        
        # Clean JSON output
        result_text = response.text.replace('```json', '').replace('```', '')
        return jsonify({"result": result_text})
        
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(debug=True)