from django import template


register = template.Library()


@register.simple_tag
def get_transcribe_count(user):
    if not user.is_subscribed and user.transcribe_count <= 3:
        return 3 - user.transcribe_count
    return "null"
