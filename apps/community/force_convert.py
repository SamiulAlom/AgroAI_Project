# force_convert.py
import torch
from transformers import BertForSequenceClassification
import os

# আপনার সঠিক পাথ
model_path = r'C:\Users\Istiak\Desktop\AgroAI_Project\robust_bangla_bert_model'

print("🔄 Starting Force Conversion... Please wait.")
try:
    # এটি আপনার .h5 ফাইল থেকে ওয়েট নিবে (কোনো ডিস্ট্রিবিউশন মডিউল ছাড়াই)
    model = BertForSequenceClassification.from_pretrained(model_path, from_tf=True)
    
    # এটি আপনার ফোল্ডারে pytorch_model.bin তৈরি করবে
    model.save_pretrained(model_path)
    
    print("-" * 50)
    print("✅ SUCCESS! 'pytorch_model.bin' has been created.")
    print("🚀 Now your Django project will run without ANY help from TensorFlow.")
    print("-" * 50)
except Exception as e:
    print(f"❌ Conversion failed: {e}")