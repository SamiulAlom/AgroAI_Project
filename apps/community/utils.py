import os
import re
import numpy as np
import sys
import tensorflow as tf
from django.conf import settings
from transformers import AutoTokenizer, TFAutoModelForSequenceClassification

# উইন্ডোজ সিএমডিতে বাংলা ফন্ট ফিক্স
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError: pass

# অপ্রয়োজনীয় এরর লগ বন্ধ করা
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

tokenizer = None
model = None

def get_bert_model():
    global tokenizer, model
    if model is None:
        try:
            # কোল্যাব স্টাইলে পাথ সেট করা
            model_path = os.path.join(settings.BASE_DIR, 'robust_bangla_bert_model')
            model_path = os.path.abspath(model_path).replace('\\', '/')

            print(f"\n--- 🚀 Loading BERT Model via TensorFlow Engine ---")
            
            # টোকেনাইজার এবং মডেল লোড (সরাসরি .h5 থেকে)
            tokenizer = AutoTokenizer.from_pretrained(model_path)
            model = TFAutoModelForSequenceClassification.from_pretrained(model_path)
            
            print("--- ✨ SUCCESS: MODEL LOADED (MATCHING COLAB) ---\n")
        except Exception as e:
            print(f"❌ Critical Load Error: {e}")
            return None, None
    return tokenizer, model

def analyze_bengali_text(text):
    if not text or not text.strip(): return False, 0.0
    if re.search(r'[a-zA-Z]', text): return False, 0.0

    tkn, mdl = get_bert_model()
    if tkn is None or mdl is None: return False, 0.0

    # টোকেনাইজেশন
    inputs = tkn(text, padding=True, truncation=True, max_length=128, return_tensors="tf")
    
    # প্রেডিকশন (কোল্যাব লজিক)
    outputs = mdl(inputs)
    probs = tf.nn.softmax(outputs.logits, axis=-1).numpy()[0]
    
    label_id = np.argmax(probs)
    confidence = float(probs[label_id])
    
    # কোল্যাব স্টাইল ডিবাগ আউটপুট
    label_text = "HATE (1)" if label_id == 1 else "NORMAL (0)"
    color = "🔴" if label_id == 1 else "🟢"
    
    print(f"{text[:40]:<40} | {color} {label_text:<10} | {confidence*100:.2f}%")
    
    return (label_id == 1), confidence