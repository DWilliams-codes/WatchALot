from django.http import JsonResponse

def error(code, message, status=400):
    return JsonResponse({"error": {"code": code, "message": message}}, status=status)

def data(value, status=200):
    return JsonResponse(value, status=status, safe=not isinstance(value, list))
