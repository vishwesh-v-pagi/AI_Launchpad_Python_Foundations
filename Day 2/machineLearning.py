
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

# STEP 1: Training examples
messages = [
    "Win a free prize now!",
    "Your OTP is 4821. Do not share.",
    "Claim 5000 cashback, click here",
    "Class starts at 10 am tomorrow",
    "You are selected! Free gift!!"
]

# STEP 2: Correct labels
labels = [
    "spam",
    "not spam",
    "spam",
    "not spam",
    "spam"
]

# STEP 3: Convert text into numerical features
vectorizer = CountVectorizer()
X = vectorizer.fit_transform(messages)

# STEP 4: Create the machine learning model
model = MultinomialNB()

# STEP 5: Train the model
model.fit(X, labels)

# STEP 6: Test with new messages
new_messages = [
    "Free recharge! Click now!",
    "Your train ticket is confirmed"
]

# STEP 7: Convert new messages into numerical features
new_X = vectorizer.transform(new_messages)

# STEP 8: Predict the results
predictions = model.predict(new_X)

# STEP 9: Display predictions
for message, prediction in zip(new_messages, predictions):
    print(f"Message: {message}")
    print(f"Prediction: {prediction}")
    print("-" * 40)





    from sklearn.metrics import accuracy_score

# Predict labels for training data
y_pred = model.predict(X)

# Calculate accuracy
accuracy = accuracy_score(labels, y_pred)

# Display accuracy
print(f"Model Accuracy: {accuracy * 100:.2f}%")


