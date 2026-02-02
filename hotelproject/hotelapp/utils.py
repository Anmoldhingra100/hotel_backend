from rest_framework.response import Response

class StandardResponseMixin:
    def success_response(self, data=None, message=None, count=None, status_code=200):
        response = {"success": True, "data": data}
        if message:
            response["message"] = message
        if count is not None:
            response["count"] = count
        return Response(response, status=status_code)

    def error_response(self, message, data=None, status_code=400):
        response = {"success": False, "message": message}
        if data:
            response["data"] = data
        return Response(response, status=status_code)
