from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from django.http import JsonResponse
from .models import UploadedFile, SentimentRecord
from analyzer.tasks import process_file
from textblob import TextBlob
from transformers import pipeline

hf_pipeline = pipeline("sentiment-analysis")

def home(request):
    if request.method == "POST":
        method = request.POST.get("method","textblob")
        text = request.POST.get("text")
        file = request.FILES.get("file")

        if file:
            fs = FileSystemStorage()
            filename = fs.save(file.name,file)
            uploaded_file = UploadedFile.objects.create(file=filename)
            process_file.delay(uploaded_file.id, method)
            return JsonResponse({"processing": True, "file_name": uploaded_file.file.name})

        elif text and text.strip():
            text_data = text.strip()
            if method=="textblob":
                blob = TextBlob(text_data)
                polarity = blob.sentiment.polarity
                if polarity>0: sentiment="Positive"
                elif polarity<0: sentiment="Negative"
                else: sentiment="Neutral"
                score = round(abs(polarity)*100,2)
                pos_pct = score if polarity>0 else 0
                neg_pct = score if polarity<0 else 0
                neu_pct = 100 - pos_pct - neg_pct
            else:
                result = hf_pipeline(text_data[:512])[0]
                sentiment = result['label']
                score = round(result['score']*100,2)
                pos_pct = score if sentiment=="POSITIVE" else 0
                neg_pct = score if sentiment=="NEGATIVE" else 0
                neu_pct = 100 - pos_pct - neg_pct

            SentimentRecord.objects.create(
                text=text_data,
                method=method,
                overall_sentiment=sentiment,
                overall_score=score,
                pos_pct=pos_pct,
                neg_pct=neg_pct,
                neu_pct=neu_pct
            )

            return JsonResponse({
                "processing": False,
                "overall": sentiment,
                "overall_score": score,
                "pos_pct": pos_pct,
                "neg_pct": neg_pct,
                "neu_pct": neu_pct
            })

    file_name = request.GET.get("file")
    if file_name:
        try:
            uploaded_file = UploadedFile.objects.get(file=file_name)
            if uploaded_file.processed:
                records = uploaded_file.records.all()
                overall_score = sum(r.overall_score for r in records)/len(records)
                pos_pct = sum(r.pos_pct for r in records)/len(records)
                neg_pct = sum(r.neg_pct for r in records)/len(records)
                neu_pct = sum(r.neu_pct for r in records)/len(records)
                overall = "Positive" if overall_score>50 else "Negative" if overall_score<50 else "Neutral"
                return JsonResponse({
                    "processing": False,
                    "overall": overall,
                    "overall_score": overall_score,
                    "pos_pct": pos_pct,
                    "neg_pct": neg_pct,
                    "neu_pct": neu_pct,
                    "method": records.first().method
                })
            else:
                return JsonResponse({"processing": True})
        except UploadedFile.DoesNotExist:
            return JsonResponse({"processing": False})

    return render(request,"home.html")


def history(request):
    files = UploadedFile.objects.all().order_by("-created_at")

    text_records = SentimentRecord.objects.order_by("-created_at")

    return render(request, "history.html", {
        "files": files,
        "text_records": text_records
    })




































