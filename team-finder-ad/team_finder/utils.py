from django.core.paginator import Paginator

DEFAULT_PER_PAGE = 12


def get_page_object(queryset, request, per_page=DEFAULT_PER_PAGE):
    """Возвращает страницу пагинатора по номеру из GET-параметра page."""
    paginator = Paginator(queryset, per_page)
    return paginator.get_page(request.GET.get("page"))
