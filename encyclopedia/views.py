import random

import markdown2
from django.shortcuts import redirect, render

from . import util


def available_entries():
    """Return entry names backed by real Markdown files in ``entries/``."""
    # util.list_entries filters the storage directory to filenames ending in .md.
    return util.list_entries()


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": available_entries()
    })


def entry(request, title):
    """Display an entry after converting its Markdown source to HTML."""
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": f'The entry "{title}" does not exist.'
        }, status=404)

    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": markdown2.markdown(content)
    })


def search(request):
    query = request.GET.get("q", "").strip()
    entries = available_entries()
    exact_match = next((item for item in entries if item.casefold() == query.casefold()), None)
    if exact_match:
        return redirect("entry", title=exact_match)

    results = [item for item in entries if query.casefold() in item.casefold()] if query else []
    return render(request, "encyclopedia/search.html", {
        "query": query,
        "results": results
    })


def new_page(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        content = request.POST.get("content", "")

        if not title:
            return render(request, "encyclopedia/new.html", {
                "error": "A title is required.", "content": content
            })
        if "/" in title or "\\" in title:
            return render(request, "encyclopedia/new.html", {
                "error": "A title cannot contain a slash.",
                "title": title,
                "content": content
            })
        if any(item.casefold() == title.casefold() for item in available_entries()):
            return render(request, "encyclopedia/new.html", {
                "error": "An entry with this title already exists.",
                "title": title,
                "content": content
            })

        util.save_entry(title, content)
        return redirect("entry", title=title)

    return render(request, "encyclopedia/new.html")

def edit(request, title):
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": f'The entry "{title}" does not exist.'
        }, status=404)

    if request.method == "POST":
        util.save_entry(title, request.POST.get("content", ""))
        return redirect("entry", title=title)

    return render(request, "encyclopedia/edit.html", {
        "title": title,
        "content": content
    })


def random_page(request):
    entries = available_entries()
    if not entries:
        return render(request, "encyclopedia/error.html", {
            "message": "There are no entries to display."
        })
    return redirect("entry", title=random.choice(entries))
