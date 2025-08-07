import os
import io
from flask import Flask, request, send_file, render_template_string
from dotenv import load_dotenv
from PIL import Image
import openai
from urllib.request import urlopen

# ⚙️ Chargement de la clé API depuis .env
load_dotenv()
openai.api_key = os.getenv('OPENAI_API_KEY')

app = Flask(__name__)

# HTML embarqué (une seule page)
HTML = '''
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>Generateur Travel Poster</title>
  <style>
    body { font-family: Arial, sans-serif; max-width:400px; margin:auto; padding:20px; }
    label, input, button { display:block; width:100%; margin-bottom:10px; }
    button { padding:10px; font-size:1rem; cursor:pointer; }
  </style>
</head>
<body>
  <h1>Travel Poster</h1>
  <form method="post" enctype="multipart/form-data">
    <label>Image originale :</label>
    <input type="file" name="image" accept="image/*" required>

    <label>Lieu (ligne 1) :</label>
    <input type="text" name="line1" placeholder="ex: Saint-Denis" required>

    <label>Île (ligne 2) :</label>
    <input type="text" name="line2" placeholder="ex: Île de la Réunion" required>

    <label>Date (ligne 3) :</label>
    <input type="text" name="line3" placeholder="ex: Mars 2025" required>

    <button type="submit">Generer</button>
  </form>
</body>
</html>
'''

# Prompt de style préconfiguré
BASE_PROMPT = (
    "A vintage-style travel poster illustration depicting a real scene from a photograph. "
    "Clean vector-style rendering, no texture or grain. Thin sharp lines and bold color blocks. "
    "Format: A3 with a 20mm white border."
)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template_string(HTML)

    file = request.files['image']
    l1 = request.form['line1'].upper()
    l2 = request.form['line2'].upper()
    l3 = request.form['line3']

    img = Image.open(file.stream).convert('RGBA')
    mask = Image.new('RGBA', img.size, (255,255,255,255))

    buf_img = io.BytesIO()
    buf_mask = io.BytesIO()
    img.save(buf_img, format='PNG')
    mask.save(buf_mask, format='PNG')
    buf_img.seek(0)
    buf_mask.seek(0)

    prompt = (
        f"{BASE_PROMPT}\n"
        f"Ensure the composition matches the photo exactly. "
        f"Add text at bottom center in bold style: 1. {l1}. 2. {l2}. 3. {l3}."
    )

    resp = openai.Image.create_edit(
        image=buf_img,
        mask=buf_mask,
        prompt=prompt,
        n=1,
        size="1024x1024"
    )
    url = resp['data'][0]['url']
    data = urlopen(url).read()

    return send_file(io.BytesIO(data), mimetype='image/png', as_attachment=True, download_name='poster.png')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
