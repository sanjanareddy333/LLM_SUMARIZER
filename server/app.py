from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai

app = Flask(__name__)
CORS(app)  # Allow Vue frontend to call the API

@app.route("/api/chat", methods=["POST"])
def chat():
    """Main chat endpoint - returns AI response"""
    try:
        data = request.get_json()
        client = genai.Client()
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=data
        )
        return jsonify({"message": response.text})
    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({"message": "Sorry, I encountered an error."}), 500

@app.route("/api/extract-topic", methods=["POST"])
def extract_topic():
    """Extract topic from user question using Gemini"""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'topic': 'Discussion'})
        
        # Ask Gemini to identify the main topic
        prompt = f"""Analyze this question and identify the main topic in 1-3 words. 
Be general and categorical. Group related questions together. Examples:

Questions about states/cities in USA → "United States"
Questions about cities in India → "India"
Questions about ML/AI/neural networks → "Artificial Intelligence"
Questions about programming/algorithms → "Computer Science"
Questions about cooking/recipes → "Cooking"
Questions about sports/teams/players → "Sports"
Questions about movies/actors → "Movies"
Questions about history/events → "History"
Questions about science/physics/chemistry → "Science"

Question: {user_message}

Respond with ONLY the topic name (1-3 words maximum), nothing else:"""
        
        client = genai.Client()
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=prompt
        )
        
        # Clean up the topic
        topic = response.text.strip()
        topic = topic.replace('"', '').replace("'", '').replace('.', '').strip()
        
        # Capitalize properly
        topic = ' '.join(word.capitalize() for word in topic.split())
        
        # Limit to 3 words maximum
        words = topic.split()
        if len(words) > 3:
            topic = ' '.join(words[:3])
        
        return jsonify({'topic': topic})
    
    except Exception as e:
        print(f"Topic extraction error: {e}")
        return jsonify({'topic': 'Discussion'}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5001)