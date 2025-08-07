import os
import io
import requests
from flask import Flask, request, send_file, render_template_string
from dotenv import load_dotenv
from PIL import Image

# Charger la clé API
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

app = Flask(__name__)

HTML = '''
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>🎨 Générateur Travel Poster</title>
  <style>
    body { font-family: Arial, sans-serif; max-width:400px; margin:auto; padding:20px; }
    label, input, button { display:block; width:100%; margin-bottom:10px; }
    button { padding:10px; font-size:1rem; cursor:pointer; }
  </style>
</head>
<body>
  <h1>🚀 Travel Poster</h1>
  <form method="post" enctype="multipart/form-data">
    <label>🖼️ Image originale :</label>
    <input type="file" name="image" accept="image/*" required>
    <label>🏙️ Lieu (ligne 1) :</label>
    <input type="text" name="line1" placeholder="ex: Saint-Denis" required>
    <label>🏝️ Île (ligne 2) :</label>
    <input type="text" name="line2" placeholder="ex: Île de la Réunion" required>
    <label>📅 Date (ligne 3) :</label>
    <input type="text" name="line3" placeholder="ex: Mars 2025" required>
    <button type="submit">Générer</button>
  </form>
</body>
</html>
'''

BASE_PROMPT = (
    "A vintage-style travel poster illustration depicting a real scene from a photograph. "
    "The composition must match the original photo exactly: same perspective, elements, and framing. "
    "Clean vector-style rendering, no texture or grain. Thin sharp lines and bold color blocks. "
    "Format: A3 with a 20mm pure white border around. "
    "At the bottom center, include bold text: "
)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template_string(HTML)

    image_file = request.files['image']
    line1 = request.form['line1'].upper()
    line2 = request.form['line2'].upper()
    line3 = request.form['line3']

    # Lire l'image en bytes
    image_bytes = image_file.read()

    # Créer le prompt complet
    prompt = f"{BASE_PROMPT} 1. {line1}. 2. {line2}. 3. {line3}."

    # Envoi à l'API DALL·E 3 via OpenAI image edit endpoint (v1/images/generations)
    response = requests.post(
        "https://api.openai.com/v1/images/generations",
        headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "dall-e-3",
            "prompt": prompt,
            "n": 1,
            "size": "1024x1024"
        }
    )

    if response.status_code != 200:
        return f"Erreur DALL·E: {response.status_code} – {response.text}", 500

    image_url = response.json()['data'][0]['url']
    image_data = requests.get(image_url).content

    return send_file(io.BytesIO(image_data), mimetype='image/png', as_attachment=True, download_name='poster.png')

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=10000)
