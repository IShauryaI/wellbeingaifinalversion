from rest_framework.views import exception_handler


def first_message(detail) -> str:
    while isinstance(detail, (list, dict)) and detail:
        detail = next(iter(detail.values())) if isinstance(detail, dict) else detail[0]
    return str(detail)


def handle(error, context):
    """Add one plain "error" message that the website can show."""
    response = exception_handler(error, context)
    if response is not None and isinstance(response.data, dict):
        response.data = {"error": first_message(response.data), "fields": response.data}
    return response
