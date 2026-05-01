
from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
import io

app = Flask(__name__)
CORS(app)

@app.route('/predict', methods=['POST'])
def predict():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400

    file = request.files['image']
    img = Image.open(file.stream)

    # Placeholder logic
    return jsonify({
        'disease': 'Leaf Spot',
        'treatment': 'Remove infected leaves and use natural fungicide.'
    })

if __name__ == '__main__':
    app.run(debug=True)
