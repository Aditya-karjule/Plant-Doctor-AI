import json
import os
import google.generativeai as genai
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

genai.configure(api_key=os.getenv('GCP_API_KEY'))
# model = genai.GenerativeModel('gemini-1.5-flash')
model = genai.GenerativeModel("gemini-2.5-flash")

def index(request):
    return render(request, 'core/index.html')

@csrf_exempt
def diagnose(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    try:
        body = json.loads(request.body)
        problem = body.get('problem', '').strip()

        if not problem:
            return JsonResponse({'error': 'Problem description required'}, status=400)

        prompt = f"""
You are an expert plant doctor. A user says: "{problem}"

Respond ONLY with a valid JSON object, no extra text, no markdown:
{{
  "diagnosis": "One line diagnosis name",
  "cause": "Brief cause in 1-2 sentences",
  "severity": "Low or Medium or High",
  "steps": ["Step 1", "Step 2", "Step 3"],
  "prevention": "One prevention tip"
}}
"""

        response = model.generate_content(prompt)
        text = response.text.strip()

        # Clean if model adds markdown backticks
        if text.startswith('```'):
            text = text.split('```')[1]
            if text.startswith('json'):
                text = text[4:]

        result = json.loads(text)
        return JsonResponse({'success': True, 'data': result})

    except json.JSONDecodeError:
        return JsonResponse({'error': 'AI response parse failed, try again'}, status=500)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)