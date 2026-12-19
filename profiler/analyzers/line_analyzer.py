
def calculate_hash():
    total = 0

    for i in range(500_000):
        total += i * i

    return total

def process_users():
    users = []

    for i in range(1000):
        users.append({
            "id": i,
            "score": calculate_hash()
        })

    return users

if __name__ == "__main__":
    process_users()