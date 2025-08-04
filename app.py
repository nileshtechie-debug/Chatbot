import flask
from flask import Flask, render_template, request, jsonify
import nltk
from nltk.stem import WordNetLemmatizer
import pickle
import numpy as np
from keras.models import load_model
import json
import random
import pandas as pd
import json
import random
import pandas as pd

app = Flask(__name__)

# Initialize NLTK
lemmatizer = WordNetLemmatizer()

# Load trained model and data
try:
    model = load_model('models/trained_model.h5')
    intents = json.loads(open('data/intents.json').read())
    words = pickle.load(open('models/words.pkl', 'rb'))
    classes = pickle.load(open('models/classes.pkl', 'rb'))
except:
    print("Model files not found. Please train the model first!")

class HealthBot:
    def __init__(self):
        self.user_data = {}
    
    def calculate_bmi(self, weight, height):
        """BMI calculate karta hai"""
        height_in_meters = height / 100
        bmi = weight / (height_in_meters ** 2)
        return round(bmi, 2)
    
    def get_bmi_category(self, bmi):
        """BMI category batata hai"""
        if bmi < 18.5:
            return "Underweight - Weight gain karna padega"
        elif 18.5 <= bmi < 25:
            return "Normal - Perfect weight hai!"
        elif 25 <= bmi < 30:
            return "Overweight - Thoda weight loss karo"
        else:
            return "Obese - Urgent weight loss required"
    
    def calculate_calories(self, weight, height, age, gender, activity_level, goal):
        """Daily calorie requirement calculate karta hai"""
        # BMR calculation using Mifflin-St Jeor Equation
        if gender.lower() == 'male':
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161
        
        # Activity multiplier
        activity_multipliers = {
            'sedentary': 1.2,
            'light': 1.375,
            'moderate': 1.55,
            'active': 1.725,
            'very_active': 1.9
        }
        
        maintenance_calories = bmr * activity_multipliers.get(activity_level, 1.375)
        
        # Goal adjustment
        if goal == 'weight_loss':
            return int(maintenance_calories - 500)  # 500 calorie deficit
        elif goal == 'weight_gain':
            return int(maintenance_calories + 500)  # 500 calorie surplus
        else:
            return int(maintenance_calories)
    
    def get_meal_plan(self, calories, diet_type='vegetarian'):
        """Meal plan suggest karta hai"""
        if diet_type == 'vegetarian':
            if calories < 1500:
                return {
                    'breakfast': 'Oats with fruits aur milk (300 cal)',
                    'lunch': 'Dal, roti, sabzi, salad (400 cal)',
                    'snack': 'Green tea aur 10 almonds (150 cal)',
                    'dinner': 'Vegetable soup aur 2 roti (350 cal)'
                }
            else:
                return {
                    'breakfast': 'Paratha with curd aur fruits (450 cal)',
                    'lunch': 'Rice, dal, sabzi, paneer curry (600 cal)',
                    'snack': 'Fruits aur nuts (200 cal)',
                    'dinner': 'Khichdi with vegetables (400 cal)'
                }
        else:  # non-vegetarian
            if calories < 1500:
                return {
                    'breakfast': 'Boiled eggs with toast (350 cal)',
                    'lunch': 'Chicken curry with rice (450 cal)',
                    'snack': 'Protein shake (150 cal)',
                    'dinner': 'Fish curry with roti (400 cal)'
                }
            else:
                return {
                    'breakfast': 'Eggs, toast, milk (400 cal)',
                    'lunch': 'Chicken biryani (700 cal)',
                    'snack': 'Fruit juice aur boiled egg (250 cal)',
                    'dinner': 'Mutton curry with roti (500 cal)'
                }

# Initialize bot
health_bot = HealthBot()

def clean_up_sentence(sentence):
    """Input text ko clean karta hai"""
    sentence_words = nltk.word_tokenize(sentence)
    sentence_words = [lemmatizer.lemmatize(word.lower()) for word in sentence_words]
    return sentence_words

def bow(sentence, words, show_details=True):
    """Bag of words create karta hai"""
    sentence_words = clean_up_sentence(sentence)
    bag = [0] * len(words)
    for s in sentence_words:
        for i, w in enumerate(words):
            if w == s:
                bag[i] = 1
    return np.array(bag)

def predict_class(sentence, model):
    """Intent predict karta hai"""
    p = bow(sentence, words, show_details=False)
    res = model.predict(np.array([p]))[0]
    ERROR_THRESHOLD = 0.25
    results = [[i, r] for i, r in enumerate(res) if r > ERROR_THRESHOLD]
    results.sort(key=lambda x: x[1], reverse=True)
    return_list = []
    for r in results:
        return_list.append({"intent": classes[r[0]], "probability": str(r[1])})
    return return_list

def get_response(ints, intents_json):
    """Response generate karta hai"""
    if len(ints) == 0:
        return "Sorry, samjh nahi aaya. Kya help chahiye?"
    
    tag = ints[0]['intent']
    list_of_intents = intents_json['intents']
    for i in list_of_intents:
        if i['tag'] == tag:
            result = random.choice(i['responses'])
            break
    return result

def chatbot_response(msg):
    """Main chatbot response function"""
    try:
        ints = predict_class(msg, model)
        res = get_response(ints, intents)
        return res
    except:
        return "Sorry, kuch technical problem hai. Please try again!"

@app.route("/")
def home():
    """Main page"""
    return render_template("index.html")

@app.route("/get")
def get_bot_response():
    """AJAX request handle karta hai"""
    userText = request.args.get('msg')
    return chatbot_response(userText)

@app.route("/calculate_diet", methods=['POST'])
def calculate_diet():
    """Diet calculation aur meal plan"""
    try:
        data = request.json
        
        # User data extract karo
        weight = float(data['weight'])
        height = float(data['height'])
        age = int(data['age'])
        gender = data['gender']
        activity = data['activity_level']
        goal = data['goal']
        diet_type = data.get('diet_type', 'vegetarian')
        
        # Calculations
        bmi = health_bot.calculate_bmi(weight, height)
        bmi_category = health_bot.get_bmi_category(bmi)
        calories = health_bot.calculate_calories(weight, height, age, gender, activity, goal)
        meal_plan = health_bot.get_meal_plan(calories, diet_type)
        
        result = {
            'bmi': bmi,
            'bmi_category': bmi_category,
            'daily_calories': calories,
            'meal_plan': meal_plan,
            'message': f'Aapka BMI {bmi} hai aur daily {calories} calories chahiye!'
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': 'Data process nahi ho saka. Please check inputs!'})

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)
