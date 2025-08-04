import nltk
import os
from nltk.stem import WordNetLemmatizer
import json
import pickle
import numpy as np
from keras.models import Sequential
from keras.layers import Dense, Activation, Dropout
from keras.optimizers import SGD
import random

# Download required NLTK data
nltk.download('punkt')
nltk.download('wordnet')

lemmatizer = WordNetLemmatizer()

def train_chatbot_model():
    """Chatbot model ko train karta hai"""
    
    words = []
    classes = []
    documents = []
    ignore_words = ['?', '!', '.', ',']
    
    # Load intents file
    try:
        data_file = open('data/intents.json').read()
        intents = json.loads(data_file)
    except:
        print("intents.json file not found!")
        return
    
    # Process intents
    for intent in intents['intents']:
        for pattern in intent['patterns']:
            # Tokenize each word
            w = nltk.word_tokenize(pattern)
            words.extend(w)
            # Add documents
            documents.append((w, intent['tag']))
            # Add classes
            if intent['tag'] not in classes:
                classes.append(intent['tag'])
    
    # Lemmatize and remove duplicates
    words = [lemmatizer.lemmatize(w.lower()) for w in words if w not in ignore_words]
    words = sorted(list(set(words)))
    classes = sorted(list(set(classes)))
    
    print(f"{len(documents)} documents")
    print(f"{len(classes)} classes: {classes}")
    print(f"{len(words)} unique words: {words}")
    
    # Save words and classes
    pickle.dump(words, open('models/words.pkl', 'wb'))
    pickle.dump(classes, open('models/classes.pkl', 'wb'))
    
    # Create training data
    training = []
    output_empty = [0] * len(classes)
    
    for doc in documents:
        bag = []
        pattern_words = doc[0]
        pattern_words = [lemmatizer.lemmatize(word.lower()) for word in pattern_words]
        
        for w in words:
            bag.append(1) if w in pattern_words else bag.append(0)
        
        output_row = list(output_empty)
        output_row[classes.index(doc[1])] = 1
        
        training.append([bag, output_row])
    
    # Shuffle and convert to array
    random.shuffle(training)
    training = np.array(training)
    
    train_x = list(training[:, 0])
    train_y = list(training[:, 1])
    
    print("Training data created successfully!")
    
    # Create model
    model = Sequential()
    model.add(Dense(128, input_shape=(len(train_x[0]),), activation='relu'))
    model.add(Dropout(0.5))
    model.add(Dense(64, activation='relu'))
    model.add(Dropout(0.5))
    model.add(Dense(len(train_y[0]), activation='softmax'))
    
    # Compile model
    sgd = SGD(lr=0.01, decay=1e-6, momentum=0.9, nesterov=True)
    model.compile(loss='categorical_crossentropy', optimizer=sgd, metrics=['accuracy'])
    
    # Train model
    print("Model training start ho raha hai...")
    hist = model.fit(np.array(train_x), np.array(train_y), epochs=200, batch_size=5, verbose=1)
    
    # Save model
    model.save('models/trained_model.h5', hist)
    print("Model successfully trained aur save ho gaya!")

if __name__ == "__main__":
    import os
    
    # Create directories
    os.makedirs('models', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    train_chatbot_model()
