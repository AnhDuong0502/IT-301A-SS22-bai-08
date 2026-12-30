import random
import timeit


def make_ships():
    return [("GMD01", 340), ("GMD02", 125), ("GMD03", 610), ("GMD04", 90), ("GMD05", 455)]


def hours_needed(ships, speed):
    return sum((count + speed - 1) // speed for _, count in ships)


def check_hours(text):
    t = text.strip()
    if not t.isdigit() or not 1 <= int(t) <= 10000:
        raise ValueError("Số giờ phải là số nguyên từ 1 đến 10000")
    return int(t)


def check_feasible(ships, hours):
    if not ships:
        raise ValueError("Chưa có tàu nào")
    if hours < len(ships):
        raise ValueError(f"Không thể xong {len(ships)} tàu trong {hours} giờ")


def min_speed_v1(ships, hours):
    check_feasible(ships, hours)
    speed = 1
    checks = 0
    while True:
        checks += 1
        if hours_needed(ships, speed) <= hours:
            return (speed, checks)
        speed += 1


def min_speed_v2(ships, hours):
    check_feasible(ships, hours)
    lo = 1
    hi = max(count for _, count in ships)
    best = hi
    checks = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        checks += 1
        if hours_needed(ships, mid) <= hours:
            best = mid
            hi = mid - 1
        else:
            lo = mid + 1
    return (best, checks)


def choose(which):
    choice = str(which).strip()
    if choice == "1":
        return min_speed_v1
    if choice == "2":
        return min_speed_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def add_ship(ships, code, count_text):
    ship_code = code.strip().upper()
    if len(ship_code) != 5 or not ship_code.startswith("GMD") or not ship_code[3:].isascii() or not ship_code[3:].isdigit():
        raise ValueError("Mã tàu phải có dạng GMD và 2 chữ số")
    if any(existing_code == ship_code for existing_code, _ in ships):
        raise ValueError(f"Mã tàu đã có: {ship_code}")
    t = str(count_text).strip()
    if not t.isascii() or not t.isdigit() or not 1 <= int(t) <= 5000:
        raise ValueError("Số container phải là số nguyên từ 1 đến 5000")
    ships.append((ship_code, int(t)))
    return ship_code


def fake_ships(rng, count):
    return [("T%05d" % k, rng.randint(1, 5000)) for k in range(count)]


def benchmark(sizes=(100, 200, 400)):
    rng = random.Random(20)
    rows = []
    for n in sizes:
        ships = fake_ships(rng, n)
        hours = 3 * n
        box1 = []
        box2 = []
        ms_v1 = timeit.timeit(lambda: box1.append(min_speed_v1(ships, hours)), number=1) * 1000
        ms_v2 = timeit.timeit(lambda: box2.append(min_speed_v2(ships, hours)), number=1) * 1000
        rows.append((n, ms_v1, ms_v2, box1[0][1], box2[0][1]))
    return rows
