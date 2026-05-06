import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
from pathlib import Path

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

_model = None
_device = None
_class_names = None
_transform = None

def load_model():
    global _model, _device, _class_names, _transform

    _device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    model_path = Path('ai_analysis/resnet50_full_finetune.pt')
    checkpoint = torch.load(model_path, map_location=_device, weights_only=False)

    # استخراج المعلومات من الـ checkpoint
    num_classes   = checkpoint['num_classes']        # 2
    _class_names  = checkpoint['class_names']        # ['Normal', 'Pneumonia'] مثلاً
    imagenet_mean = checkpoint['imagenet_mean']
    imagenet_std  = checkpoint['imagenet_std']
    input_size    = checkpoint['input_size']         # 224

    # بناء النموذج
    _model = models.resnet50(weights=None)
    _model.fc = torch.nn.Linear(_model.fc.in_features, num_classes)
    _model.load_state_dict(checkpoint['model_state_dict'])
    _model.to(_device)
    _model.eval()

    # نفس المعالجة المستخدمة في التدريب
    _transform = transforms.Compose([
        transforms.Resize((input_size, input_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
    ])

    print(f" النموذج محمّل | Classes: {_class_names}")

# تحميل النموذج عند بدء السيرفر
try:
    load_model()
except Exception as e:
    print(f"[AI] Erreur chargement modèle: {e}")


# ── Views ──

def analyse_ia(request):
    return render(request, 'ai_analysis/analyse_ia.html')


@csrf_exempt
def analyse_image(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    if _model is None:
        return JsonResponse({'error': 'Modèle IA non disponible'}, status=500)

    image_file = request.FILES.get('image')
    if not image_file:
        return JsonResponse({'error': 'Aucune image fournie'}, status=400)

    try:
        # قراءة الصورة
        image = Image.open(image_file).convert('RGB')

        # معالجة الصورة
        tensor = _transform(image).unsqueeze(0).to(_device)

        # تشغيل النموذج
        with torch.no_grad():
            outputs       = _model(tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)[0]
            confidence, predicted_idx = torch.max(probabilities, dim=0)

        predicted_class = _class_names[predicted_idx.item()]
        confidence_pct  = round(confidence.item() * 100, 2)

        # تحديد الحالة حسب النتيجة
        # !! غيري 'NORMAL' حسب ما هو مكتوب في class_names عندك بالضبط
        if predicted_class.upper() == 'NORMAL':
            status       = 'normal'
            status_label = 'Poumons normaux'
            status_msg   = 'Aucune anomalie détectée. Les poumons semblent normaux.'
        else:
            status       = 'anomalie'
            status_label = 'Anomalie détectée'
            status_msg   = 'Une anomalie pulmonaire a été détectée. Consultation recommandée.'

        # كل التصنيفات مع نسبها
        all_probs = [
            {'class': _class_names[i], 'confidence': round(probabilities[i].item() * 100, 2)}
            for i in range(len(_class_names))
        ]

        return JsonResponse({
            'success'         : True,
            'predicted_class' : predicted_class,
            'confidence'      : confidence_pct,
            'status'          : status,
            'status_label'    : status_label,
            'status_msg'      : status_msg,
            'all_probs'       : all_probs,
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)