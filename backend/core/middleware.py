from django.http import JsonResponse

class ApiJsonMiddleware:
    """Keep API failures JSON-only; browser routes are unaffected."""
    def __init__(self, get_response): self.get_response=get_response
    def __call__(self, request):
        response=self.get_response(request)
        if request.path.startswith("/api/") and response.status_code in {302,403,404,405}:
            code={302:"authentication_required",403:"csrf_failed",404:"not_found",405:"method_not_allowed"}[response.status_code]
            status=401 if response.status_code==302 else response.status_code
            return JsonResponse({"error":{"code":code,"message":"This local demo request is unavailable."}},status=status)
        return response
