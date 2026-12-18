"""
AI Assistant Chatbot for Anemia Prediction System
"""
ANEMIA_KB = {
    'what is anemia': 'Anemia is a condition where you have fewer red blood cells or less hemoglobin than normal. This reduces oxygen in your blood.',
    'symptoms': 'Common symptoms: fatigue, weakness, shortness of breath, dizziness, pale skin, cold hands, headaches.',
    'causes': 'Iron deficiency, vitamin B12 deficiency, blood loss, chronic diseases, genetic disorders.',
    'treatment': 'Iron supplements, vitamin B12 injections, dietary changes, treating underlying conditions.',
    'hemoglobin': 'Normal HB: 12-16 g/dL for women, 13.5-17.5 g/dL for men.',
    'rbc': 'Normal RBC: 4.0-6.5 million cells/μL for men, 4.0-5.5 million cells/μL for women.',
    'iron foods': 'Red meat, spinach, lentils, beans, fortified cereals, dark leafy greens.',
    'doctor': 'See a doctor if you have persistent fatigue, shortness of breath, frequent infections.',
    'prevention': 'Eat iron-rich foods, maintain balanced diet, avoid blood loss, regular checkups.',
}

def get_chatbot_response(user_message):
    """Generate chatbot response"""
    message = user_message.lower().strip()
    
    # Greetings
    if any(word in message for word in ['hi', 'hello', 'hey']):
        return "Hello! 👋 I'm your AI Health Assistant. Ask me about anemia, symptoms, treatment, hemoglobin levels. What can I help with?"
    
    # Help
    if any(word in message for word in ['help', 'options']):
        return "I can answer questions about: anemia, symptoms, causes, treatment, hemoglobin, RBC, iron foods, when to see doctor, prevention. What's your question?"
    
    # Goodbye
    if any(word in message for word in ['bye', 'goodbye', 'exit']):
        return "Goodbye! 👋 Take care of your health!"
    
    # Search knowledge base
    for key, response in ANEMIA_KB.items():
        if key in message:
            return response
        
        
    # Default response
    return "I'm sorry, I don't have information on that. Please ask about anemia, symptoms, causes, treatment, hemoglobin, RBC, iron foods, when to see doctor, or prevention."
