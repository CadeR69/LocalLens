import re

def words(text):
    return set(re.findall(r"\w+", text.lower()))

def matches(item_name, title):
    item_words = words(item_name)
    if not item_words:
        return False
    
    shared = item_words & words(title)
    enough_words = len(shared) >= min(2, len(item_words))
    mostly_same = len(shared) / len(item_words) >= 0.6
    return enough_words and mostly_same
