from flask import Flask, render_template, request
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
import pandas as pd
from collections import Counter
import os

app = Flask(__name__)

# 🔐 Secure way (for deployment)
key = os.environ.get("KEY")
endpoint = os.environ.get("ENDPOINT")

# If running locally, you can temporarily replace with:
# key = "YOUR_AZURE_KEY"
# endpoint = "YOUR_AZURE_ENDPOINT"

credential = AzureKeyCredential(key)
client = TextAnalyticsClient(endpoint=endpoint, credential=credential)


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        # -------------------------------
        # 1️⃣ SINGLE REVIEW ANALYSIS
        # -------------------------------
        if "text" in request.form and request.form["text"] != "":
            text = request.form["text"]

            sentiment = client.analyze_sentiment([text])[0]
            key_phrases = client.extract_key_phrases([text])[0]

            result = {
                "sentiment": sentiment.sentiment,
                "positive": round(sentiment.confidence_scores.positive, 2),
                "neutral": round(sentiment.confidence_scores.neutral, 2),
                "negative": round(sentiment.confidence_scores.negative, 2),
                "key_phrases": key_phrases.key_phrases
            }

            return render_template("index.html", result=result)

        # -------------------------------
        # 2️⃣ BULK CSV ANALYSIS (Batch Safe)
        # -------------------------------
        if "file" in request.files:
            file = request.files["file"]
            df = pd.read_csv(file)

            reviews = df["review"].dropna().tolist()

            sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
            all_phrases = []

            # 🔁 Process in batches of 10
            batch_size = 10

            for i in range(0, len(reviews), batch_size):
                batch = reviews[i:i + batch_size]

                sentiments = client.analyze_sentiment(batch)

                for review, sentiment in zip(batch, sentiments):
                    sentiment_counts[sentiment.sentiment] += 1

                    phrases = client.extract_key_phrases([review])[0]
                    all_phrases.extend(phrases.key_phrases)

            top_phrases = Counter(all_phrases).most_common(5)

            total = sum(sentiment_counts.values())

            sentiment_percent = {
                key: round((value / total) * 100, 2)
                for key, value in sentiment_counts.items()
            }

            return render_template(
                "index.html",
                bulk_result=sentiment_counts,
                top_phrases=top_phrases,
                chart_data=list(sentiment_counts.values()),
                chart_labels=list(sentiment_counts.keys()),
                sentiment_percent=sentiment_percent
            )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
