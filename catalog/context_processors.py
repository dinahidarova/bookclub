from catalog.models import BookRequest


def incoming_requests_count(request):
    if request.user.is_authenticated:
        count = BookRequest.objects.filter(
            book__owner=request.user, status='pending'
        ).count()
        return {'incoming_requests_count': count}
    return {'incoming_requests_count': 0}