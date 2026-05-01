
from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
import numpy as np
from tensorflow.keras.models import load_model
import requests

app = Flask(__name__)
CORS(app)

# Load AI model
model = load_model("model/model.h5")
with open("model/labels.txt", "r") as f:
    class_names = f.read().splitlines()

# Image preprocessing
def preprocess_image(img):
    img = img.resize((224, 224))
    img = np.array(img) / 255.0
    return np.expand_dims(img, axis=0)

# Bing Web Treatment API
def get_treatment_info(disease_name):
    url = "https://bing-search-apis.p.rapidapi.com/api/rapid/web_search"
    headers = {
        "x-rapidapi-host": "bing-search-apis.p.rapidapi.com",
        "x-rapidapi-key": "df9814c6a7mshcf9a8e567ebe445p10a6acjsn49e2c2a32fe0"
    }
    params = {
        "keyword": f"{disease_name} treatment for plants",
        "page": "0",
        "size": "1"
    }

    try:
        res = requests.get(url, headers=headers, params=params)
        data = res.json().get("result", [])
        if data:
            top = data[0]
            return {
                "title": top.get("title", "No title"),
                "description": top.get("description", "No description")[:180] + "...",
                "url": top.get("url", "")
            }
        return {"error": "No results found"}
    except Exception:
        return {"error": "Could not fetch treatment info"}

# 🔍 Combined analysis route
@app.route("/analyze", methods=["POST"])
def analyze():
    # 📝 Check if symptom text was submitted
    symptom_text = request.form.get("symptomText")
    if symptom_text:
        text = symptom_text.lower()
        if "yellow" in text and "spot" in text:
            diagnosis = "🦠 Possible Leaf Spot disease"
        elif "curl" in text:
            diagnosis = "🌀 Possible Leaf Curl or nutrient deficiency"
        elif "brown" in text and "edge" in text:
            diagnosis = "🔥 Possible drought stress or leaf blight"
        else:
            diagnosis = "😕 Symptoms unclear — try uploading a leaf photo for better results."
        return jsonify({"result": diagnosis})

    # 📷 Handle image upload if no text input
    if "image" in request.files:
        file = request.files["image"]
        try:
            img = Image.open(file.stream).convert("RGB")
        except Exception:
            return jsonify({"error": "Invalid image format"}), 400

        processed = preprocess_image(img)
        prediction = model.predict(processed)
        predicted_class = class_names[np.argmax(prediction)]

        treatment_info = get_treatment_info(predicted_class)

        return jsonify({
            "result": f"🩺 Detected: {predicted_class}",
            "treatment": f"{predicted_class} was detected. Please review the recommended steps below.",
            "web_tip": treatment_info
        })

    return jsonify({"result": "No valid input received. Please upload a leaf image or describe symptoms."}), 400

# 🚀 Launch the app
if __name__ == "__main__":
    app.run(debug=True)
