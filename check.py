from google import genai

# குறிப்பு: கீழே உள்ள "AIza..." என்று தொடங்கும் இடத்தில் உங்களின் உண்மையான API Key-ஐ சரியாகப் பேஸ்ட் செய்யவும்.
client = genai.Client(api_key="AIzaSyBSdGWn5lLvPljPsqRLxfLM6AXSQ2jt0_s")

print("உங்களுக்கு சப்போர்ட் ஆகும் மாடல்களின் பட்டியல்:")
for model in client.models.list():
    print(model.name)

'''import google.generativeai as genai

# உங்களின் உண்மையான API Key-ஐ இங்கே போடவும்
genai.configure(api_key="AIzaSyBSdGWn5lLvPljPsqRLxfLM6AXSQ2jt0_s")

print("உங்களுக்கு சப்போர்ட் ஆகும் மாடல்களின் பட்டியல்:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)'''