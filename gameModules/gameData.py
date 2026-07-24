total_score = 0

def add_score(points):
    global total_score
    total_score += points
    print(f"add_score({points}): total_score = {total_score}")  # отладка
    return total_score

def get_score():
    print(f"get_score(): {total_score}")  # отладка
    return total_score

def get_total_score():
    return get_score()