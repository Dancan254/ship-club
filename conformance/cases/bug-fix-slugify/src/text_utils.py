import re


def slugify(value):
    return re.sub(r"[^a-zA-Z0-9]+", "-", value).lower()
