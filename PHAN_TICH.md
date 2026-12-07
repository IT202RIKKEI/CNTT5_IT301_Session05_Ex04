# Phân tích lỗi: lịch trực tài xế

## 1. Sơ đồ tham chiếu của make_board(3) (mã hiện tại)

Trong mã hiện tại `return [[]] * days`, biểu thức `[[]] * 3` tạo **1 list ngoài** có **3 ô** (`board[0]`, `board[1]`, `board[2]`), nhưng cả 3 ô đều lưu **cùng một tham chiếu** trỏ tới **1 list con rỗng duy nhất** trong bộ nhớ:

```text
board (list ngoài, 3 ô)
 ├── [0] ──┐
 ├── [1] ──┼──> [ ... ] (1 list con dùng chung)
 └── [2] ──┘
```

* **Kiểm chứng:** `board[0] is board[1]` trả về `True` (và `board[1] is board[2]` cũng `True`). Vì vậy khi gọi `assign(board, 0, "An")` rồi `assign(board, 1, "Bình")`, cả hai thao tác đều ghi vào cùng một list con, dẫn tới cả 3 ngày đều có `['An', 'Bình']` và `count_shifts(board, "An")` đếm ra `3`.

## 2. make_board sau khi sửa; kiểm chứng bằng is

Sửa `make_board(days)` bằng list comprehension để mỗi ngày tạo một list con độc lập:

```python
def make_board(days):
    # Mỗi ngày là một list độc lập, không chia sẻ chung tham chiếu.
    return [[] for _ in range(days)]
```

* **Kiểm chứng:** Sau khi gọi `board = make_board(3)`, `board[0] is board[1]` trả về `False` (và `board[0] is board[2]`, `board[1] is board[2]` đều `False`). Khi xếp `"An"` vào ngày `0` và `"Bình"` vào ngày `1`, kết quả lịch là `[['An'], ['Bình'], []]` và `count_shifts(board, "An")` trả về `1`.

## 3. Chạy tay remove_absent

Chạy tay mã cũ `remove_absent(["An", "Bình", "Chi", "Dũng", "Em"], ["Bình", "Chi"])` với vòng lặp `for name in drivers:`:

| Lượt | Chỉ số đang xét | Tên đang xét | List sau lượt |
|---|---|---|---|
| 1 | `0` | `"An"` | `["An", "Bình", "Chi", "Dũng", "Em"]` |
| 2 | `1` | `"Bình"` | `["An", "Chi", "Dũng", "Em"]` *(xóa `"Bình"`, các phần tử sau dồn trái 1 ô)* |
| 3 | `2` | `"Dũng"` | `["An", "Chi", "Dũng", "Em"]` *(bộ đếm vòng lặp tiến sang chỉ số `2`, bỏ qua `"Chi"`)* |
| 4 | `3` | `"Em"` | `["An", "Chi", "Dũng", "Em"]` |

**Vì sao Chi bị bỏ qua:** Ở lượt thứ 2 (`idx = 1`), `"Bình"` bị `drivers.remove("Bình")` xóa khỏi list, làm `"Chi"` từ chỉ số `2` dồn sang trái chiếm chỗ chỉ số `1`. Sang lượt kế tiếp, vòng `for` tự động tăng chỉ số lên `2` (đang là `"Dũng"`), nên ô chỉ số `1` chứa `"Chi"` không bao giờ được kiểm tra.

## 4. Danh sách có tên trùng

Với `drivers = ["An", "An", "Bình", "An"]` và `absent = ["An"]`:

* **Mã hiện tại:** Ở lượt `0` gặp `"An"` đầu tiên, `drivers.remove("An")` xóa phần tử ở chỉ số `0`; `"An"` thứ hai dồn về chỉ số `0`, `"Bình"` dồn về chỉ số `1`, `"An"` thứ ba dồn về chỉ số `2`. Ở lượt tiếp theo (`idx = 1`), vòng lặp xét `"Bình"` (không xóa), rồi tới `idx = 2` xét `"An"` thứ ba và xóa đi, nhưng `"An"` thứ hai (đang ở chỉ số `0`) đã bị nhảy qua. Kết quả sai là `["An", "Bình"]` thay vì `[]`.
* **Sau khi sửa:** Mọi tên `"An"` đều bị loại bỏ, kết quả đúng là `[]`.

## 5. remove_absent sau khi sửa; kiểm chứng sửa tại chỗ; Big-O

```python
def remove_absent(drivers, absent):
    # Lọc các tài xế không vắng rồi ghi đè tại chỗ qua slice drivers[:] = ...
    absent_set = set(absent)
    kept = [name for name in drivers if name not in absent_set]
    drivers[:] = kept
```

* **Kiểm chứng sửa tại chỗ:** Trước khi gọi lưu `before_id = id(drivers)` (hoặc tham chiếu `alias = drivers`); sau khi gọi `remove_absent(drivers, ...)`, kiểm tra `id(drivers) == before_id` hoặc `alias is drivers` đều trả về `True` — mọi nơi đang giữ biến `drivers` đều thấy danh sách đã được cập nhật.
* **Big-O:** Gọi `n = len(drivers)` và `m = len(absent)`. Tạo `absent_set` tốn $O(m)$, duyệt `drivers` để tạo `kept` và gán `drivers[:] = kept` tốn $O(n)$. Tổng thời gian là **$O(n + m)$** (tuyến tính, tránh được chi phí $O(n^2)$ do xóa và dồn phần tử nhiều lần), bộ nhớ phụ là $O(n + m)$.

## 6. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Vắng hai người liền nhau: `drivers = ["An", "Bình", "Chi", "Dũng", "Em"]`, `absent = ["Bình", "Chi"]` | `["An", "Dũng", "Em"]`, giữ nguyên list gốc | Đạt: `["An", "Dũng", "Em"]`, giữ nguyên list gốc |
| Tên trùng nhiều lần: `drivers = ["An", "An", "Bình", "An"]`, `absent = ["An"]` | `[]`, giữ nguyên list gốc | Đạt: `[]`, giữ nguyên list gốc |
| Không ai vắng: `drivers = ["An", "Bình", "Chi"]`, `absent = []` | `["An", "Bình", "Chi"]`, giữ nguyên list gốc | Đạt: `["An", "Bình", "Chi"]`, giữ nguyên list gốc |
| Cả danh sách vắng: `drivers = ["An", "Bình"]`, `absent = ["An", "Bình", "Chi"]` | `[]`, giữ nguyên list gốc | Đạt: `[]`, giữ nguyên list gốc |