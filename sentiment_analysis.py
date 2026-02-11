from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential

# 🔹 Replace with your actual key and endpoint
key = "your key"
endpoint = "your endpoint"

# Create client
credential = AzureKeyCredential(key)
client = TextAnalyticsClient(endpoint=endpoint, credential=credential)

# Sample reviews
reviews = [
    "The product quality is amazing!",
    "I am very disappointed with the service.",
    "It was okay, nothing special.",
    "Absolutely fantastic experience!",
    "Worst purchase ever."
]

# Analyze sentiment
response = client.analyze_sentiment(documents=reviews)

# Print results
for idx, doc in enumerate(response):
    print("Review:", reviews[idx])
    print("Sentiment:", doc.sentiment)
    print("Confidence Scores:", doc.confidence_scores)
    print("-" * 50)