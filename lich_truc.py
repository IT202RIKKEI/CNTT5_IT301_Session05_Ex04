"""Lịch trực và danh sách tài xế GrabBike của một điểm đón."""


def make_board(days):
    # Lịch trực: mỗi ngày một list tài xế riêng.
    return [[] for _ in range(days)]


print(make_board(5))


def assign(board, day, driver):
    board[day].append(driver)


def count_shifts(board, driver):
    total = 0
    for day in board:
        total += day.count(driver)
    return total


def remove_absent(drivers, absent):
    # Xóa tại chỗ khỏi drivers mọi tài xế có tên trong absent, giữ thứ tự những người còn lại.
    absent_set = set(absent)
    kept = [name for name in drivers if name not in absent_set]
    drivers[:] = kept


if __name__ == "__main__":
    board = make_board(3)
    assign(board, 0, "An")
    assign(board, 1, "Bình")
    print("Lịch 3 ngày:", board)
    print("Số ca của An:", count_shifts(board, "An"))
    drivers = ["An", "Bình", "Chi", "Dũng", "Em"]
    remove_absent(drivers, ["Bình", "Chi"])
    print("Tài xế còn trực:", drivers)
