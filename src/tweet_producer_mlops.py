import json
import time
import random
from google.cloud import pubsub_v1, firestore
from textblob import TextBlob

# === Configuración GCP ===
project_id = "sistemas-intensivos"   # sin espacios
topic_id = "tweets-stream"
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(project_id, topic_id)
db = firestore.Client()

# === Cargar dataset de tweets ===
with open("src/tweets.json", "r", encoding="utf-8") as f:
    tweets_data = json.load(f)

def classify_sentiment(text):
    """Clasifica el sentimiento del texto usando TextBlob"""
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0:
        return "positive"
    elif polarity < 0:
        return "negative"
    else:
        return "neutral"

def publish_and_store(tweet):
    sentiment = classify_sentiment(tweet)
    
    # Estructura del mensaje JSON
    message_json = json.dumps({
        "message": tweet,
        "sentiment": sentiment
    })

    # Publicar en Pub/Sub
    publisher.publish(topic_path, message_json.encode("utf-8"))
    print(f"Publicado: {tweet} → {sentiment}")

    # Guardar en Firestore
    db.collection("tweets_mlops").add({
        "message": tweet,
        "sentiment": sentiment,
        "published_at": firestore.SERVER_TIMESTAMP
    })

def main():
    while True:
        tweet = random.choice(tweets_data)["tweet"]
        publish_and_store(tweet)
        time.sleep(3)

if __name__ == "__main__":
    main()
