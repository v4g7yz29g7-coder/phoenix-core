from flask import Flask, request, jsonify
from flask_cors import CORS
from textblob import TextBlob

app = Flask(__name__)
CORS(app)

@app.route('/analyze', methods=['POST'])
def analyze_sentiment():
    data = request.json
    text = data.get('text', '')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    blob = TextBlob(text)
    sentiment_score = blob.sentiment.polarity
    
    if sentiment_score > 0.1:
        category = 'POSITIVE'
    elif sentiment_score < -0.1:
        category = 'NEGATIVE'
    else:
        category = 'NEUTRAL'
    
    return jsonify({
        'text': text,
        'sentiment_score': sentiment_score,
        'sentiment_category': category,
        'confidence': abs(sentiment_score)
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
