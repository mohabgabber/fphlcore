import nh3
from django import template
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe

register = template.Library()

# Preserve familiar formatting in archived content while excluding active HTML.
ALLOWED_TAGS = {"p", "br", "strong", "b", "em", "i", "ul", "ol", "li", "a", "h2", "h3", "blockquote"}


@register.filter
def article_html(value):
    return mark_safe(nh3.clean(
        value or "", tags=ALLOWED_TAGS,
        attributes={"a": {"href", "title"}}, url_schemes={"https", "http", "mailto"},
    ))


@register.filter
def excerpt(value):
    cleaned = nh3.clean(value or "", tags=set())
    return strip_tags(cleaned)


@register.filter
def external_url(value):
    return value if value and value.lower().startswith(("https://", "http://")) else ""
