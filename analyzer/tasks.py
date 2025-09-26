from celery import shared_task
from textblob import TextBlob
from transformers import pipeline
from .models import SentimentRecord, UploadedFile

hf_sentiment_pipeline = pipeline("sentiment-analysis")

@shared_task
def process_file(file_id, method="textblob"):
    import csv
    file_obj = UploadedFile.objects.get(id=file_id)
    file_path = file_obj.file.path

    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row: continue
            text = row[0]

            if method=="huggingface":
                result = hf_sentiment_pipeline(text[:512])[0]
                sentiment = result['label']
                score = round(result['score']*100,2)
                pos_pct = score if sentiment=="POSITIVE" else 0
                neg_pct = score if sentiment=="NEGATIVE" else 0
                neu_pct = 100 - pos_pct - neg_pct
            else:
                blob = TextBlob(text)
                polarity = blob.sentiment.polarity
                if polarity>0: sentiment="Positive"
                elif polarity<0: sentiment="Negative"
                else: sentiment="Neutral"
                score = round(abs(polarity)*100,2)
                pos_pct = score if polarity>0 else 0
                neg_pct = score if polarity<0 else 0
                neu_pct = 100 - pos_pct - neg_pct

            SentimentRecord.objects.create(
                uploaded_file=file_obj,
                text=text,
                method=method,
                overall_sentiment=sentiment,
                overall_score=score,
                pos_pct=pos_pct,
                neg_pct=neg_pct,
                neu_pct=neu_pct
            )

    file_obj.processed = True
    file_obj.save()

