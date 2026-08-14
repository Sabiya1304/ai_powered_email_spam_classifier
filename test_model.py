import pickle

# Load the trained model
try:
    pipe = pickle.load(open("Naive_model.pkl", "rb"))
    print("Model loaded successfully!")

    # Test with a sample email text
    sample_email = "Congratulations! You won a free iPhone. Click the link to claim."
    prediction = pipe.predict([sample_email])[0]

    print("Prediction:", "Spam" if prediction == 1 else "Not Spam")

except Exception as e:
    print("Error loading or using the model:", e)
