# Phân tích và thiết kế: tốc độ bốc dỡ Gemadept

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `1` — Xem hàng chờ | Không nhập | Các dòng `<mã> \| <số_container> container` | Không có tàu: `Chưa có tàu nào.` |
| `2` — Thêm tàu | `code: str` (`GMD` + 2 chữ số), `count_text: str` (nguyên `1..5000`) | `Đã thêm <mã>` (thêm vào cuối `ships`) | Sai mã: `Lỗi: Mã tàu phải có dạng GMD và 2 chữ số`<br>Trùng mã: `Lỗi: Mã tàu đã có: <mã>`<br>Sai container: `Lỗi: Số container phải là số nguyên từ 1 đến 5000` |
| `3` — Chọn giải pháp | `which: str` (`"1"` hoặc `"2"`) | `Đang dùng giải pháp <which>` | Khác `"1"`/`"2"`: `Lỗi: Giải pháp phải là 1 hoặc 2` |
| `4` — Tìm tốc độ nhỏ nhất | `hours_text: str` (nguyên `1..10000`) | Số giờ từng tàu, `Tốc độ nhỏ nhất: <s> container/giờ, tổng <h>/<T> giờ`, `Giải pháp <g>: <k> lần kiểm tra` (Bẫy 1, 2, 4, 5) | Sai số giờ: `Lỗi: Số giờ phải là số nguyên từ 1 đến 10000`<br>Chưa có tàu (Bẫy 3): `Lỗi: Chưa có tàu nào`<br>`hours < len(ships)` (Bẫy 3): `Lỗi: Không thể xong <n> tàu trong <T> giờ` |
| `5` — Đo so sánh | Không nhập | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms) \| kiểm tra 1 \| kiểm tra 2` (`n = 100, 200, 400`, `hours = 3n`) | Không có ngoại lệ nghiệp vụ |
| `6` — Thoát | Không nhập | `Tạm biệt!` và kết thúc vòng lặp | Menu khác `1..6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo `ships = make_ships()`, mặc định `algo = "2"`, `solver = choose("2")` (`min_speed_v2`).
2. Vòng lặp `while True`: in menu bằng `show_menu()`, đọc `choice`.
3. Điều phối qua các nhánh `"1"`..`"6"`; mọi kiểm tra dữ liệu và hàm nghiệp vụ nằm trong `try ... except ValueError as err:` để in `Lỗi: {err}` mà không dừng chương trình.
4. Chức năng `3` chỉ cập nhật `algo` và `solver` sau khi `choose(picked)` thành công (nếu nhập sai vẫn giữ giải pháp cũ).
5. Chức năng `4` kiểm tra `check_hours`, gọi `solver(ships, hours)` (bên trong gọi `check_feasible`), in chi tiết số giờ từng tàu và số lần kiểm tra.
6. Chọn `"6"` thì in `Tạm biệt!` rồi `break`.

```mermaid
flowchart TD
    A["Khởi tạo ships, algo='2', solver=min_speed_v2"] --> B["In menu & đọc choice"]
    B --> C{"choice?"}
    C -- "1" --> D["In danh sách ships"]
    C -- "2" --> E["add_ship(ships, code, count)"]
    C -- "3" --> F["choose(picked) -> cập nhật solver"]
    C -- "4" --> G["check_hours -> solver(ships, hours) -> in kết quả"]
    C -- "5" --> H["benchmark() & in bảng"]
    C -- "6" --> I["In 'Tạm biệt!' & thoát"]
    C -- "khác" --> J["Báo lựa chọn không hợp lệ"]
    D & E & F & G & H & J --> K{"Có ValueError?"}
    K -- "Có" --> L["In 'Lỗi: ...'"]
    K -- "Không" --> B
    L --> B
```

## 3. Hai giải pháp: ý tưởng, tính đơn điệu, mã giả

**Vì sao đoạn tìm là `[1, max_container]`?**
- Cận dưới là `1` (tốc độ dương nhỏ nhất, đơn vị nguyên container/giờ).
- Cận trên là `M = max(count for _, count in ships)` (`610` trên dữ liệu mẫu): với tốc độ `M`, **mỗi tàu** chỉ cần `ceil(count / M) = 1` giờ, nên tổng số giờ đúng bằng `len(ships)`. Vì `check_feasible` đã bảo đảm `hours >= len(ships)`, tốc độ `M` **luôn kịp**; tăng tốc độ lớn hơn `M` không thể giảm số giờ của bất kỳ tàu nào xuống dưới 1 giờ.

**Bảng `hours_needed` trên dữ liệu mẫu** `[340, 125, 610, 90, 455]` (thấy rõ tính **đơn điệu không tăng** khi tốc độ tăng):

| Tốc độ `s` (cont/giờ) | `1` | `10` | `30` | `50` | `89` | `90` | `120` | `305` | `610` |
|---|---|---|---|---|---|---|---|---|---|
| `hours_needed(ships, s)` | `1620` | `163` | `57` | `35` | `21` | `20` | `16` | `8` | `5` |
| Kịp `20` giờ? | Không | Không | Không | Không | Không | **Có** | Có | Có | Có |

*(Chuỗi `False, False, ..., False, True, True, ..., True` thỏa điều kiện áp dụng tìm kiếm nhị phân trên đáp án.)*

**Giải pháp 1 (`min_speed_v1`) — Thử lần lượt:**
- Ý tưởng: thử tăng dần `speed = 1, 2, 3, ...`, tốc độ đầu tiên cho `hours_needed <= hours` chắc chắn là nhỏ nhất.
- Mã giả:
```text
check_feasible(ships, hours)
speed = 1; checks = 0
lặp mãi:
    checks += 1
    nếu hours_needed(ships, speed) <= hours:
        trả (speed, checks)
    speed += 1
```

**Giải pháp 2 (`min_speed_v2`) — Tìm kiếm nhị phân trên tốc độ:**
- Ý tưởng: tìm giá trị nhỏ nhất `mid` trong `[1, M]` sao cho `hours_needed(ships, mid) <= hours`.
- Mã giả:
```text
check_feasible(ships, hours)
lo = 1; hi = max(count của ships); best = hi; checks = 0
trong khi lo <= hi:
    mid = (lo + hi) // 2
    checks += 1
    nếu hours_needed(ships, mid) <= hours:
        best = mid
        hi = mid - 1
    ngược lại:
        lo = mid + 1
trả (best, checks)
```

## 4. Giải pháp 2: bất biến, chạy tay 20 giờ

**Câu bất biến vòng lặp cho `best`:**
- Trước và sau mỗi vòng lặp, `best` luôn là **một tốc độ khả thi đã biết** (`hours_needed(ships, best) <= hours`), và mọi tốc độ nhỏ hơn `best` nếu chưa được kiểm tra đều nằm trong đoạn `[lo, hi]` (mọi tốc độ `> hi` đều đã được kiểm tra là **không** cần thiết vì `>= best`, còn mọi tốc độ `< lo` đều đã được chứng minh là **không kịp**). Khi `lo > hi`, không còn ứng viên nào nhỏ hơn `best` có thể kịp nên `best` chắc chắn là tốc độ nhỏ nhất.

**Chạy tay với `hours = 20`** trên dữ liệu mẫu `[340, 125, 610, 90, 455]` (`lo = 1`, `hi = 610`, `best = 610`):

| Bước | `lo` | `hi` | `mid` | `hours_needed(mid)` | `<= 20?` | `best` mới | `lo` mới | `hi` mới |
|---|---|---|---|---|---|---|---|---|
| 1 | `1` | `610` | `305` | `8` | `True` | `305` | `1` | `304` |
| 2 | `1` | `304` | `152` | `13` | `True` | `152` | `1` | `151` |
| 3 | `1` | `151` | `76` | `24` | `False` | `152` | `77` | `151` |
| 4 | `77` | `151` | `114` | `16` | `True` | `114` | `77` | `113` |
| 5 | `77` | `113` | `95` | `19` | `True` | `95` | `77` | `94` |
| 6 | `77` | `94` | `85` | `22` | `False` | `95` | `86` | `94` |
| 7 | `86` | `94` | `90` | `20` | `True` | `90` | `86` | `89` |
| 8 | `86` | `89` | `87` | `22` | `False` | `90` | `88` | `89` |
| 9 | `88` | `89` | `88` | `21` | `False` | `90` | `89` | `89` |
| 10 | `89` | `89` | `89` | `21` | `False` | `90` | `90` | `89` |

Dừng vì `lo = 90 > hi = 89`. Trả về `(90, 10)` (tổng `20/20` giờ, `89` mất `21 > 20` giờ → đúng nhỏ nhất).

## 5. So sánh 5 tiêu chí và số đo

Phiên bản Python, máy đo: **Python 3.14.7**, Windows 11, Intel Core i5-12450H.  
Kết quả `py kiem_tra.py`: **`5/5 mục đạt`**.

**Bảng số đo chức năng 5** (`hours = 3n`, hạt giống `20`):

| `n` | Giải pháp 1 (ms) | Giải pháp 2 (ms) | Kiểm tra 1 | Kiểm tra 2 |
|---|---|---|---|---|
| `100` | `44.9` | `0.5` | `894` | `13` |
| `200` | `75.1` | `0.9` | `934` | `12` |
| `400` | `154.6` | `2.0` | `962` | `12` |

Bài test lớn (`100.000` tàu, `hours = 250.000`, `Random(8)`): Giải pháp 2 tìm ra **`speed = 1250`** trong **`13` lần kiểm tra**, mất **`0.5548 s`** (đạt yêu cầu `< 3 s`, `<= 13` lần kiểm tra).

**So sánh 5 tiêu chí** (với `n` tàu, `M = max(count)`):

| Tiêu chí | Giải pháp 1 (Thử lần lượt) | Giải pháp 2 (Tìm nhị phân) |
|---|---|---|
| Tốc độ / Big-O | $O(n \cdot s) \le O(n \cdot M)$ — chậm rõ rệt khi `s` lớn (`154.6 ms` ở `n = 400`) | $O(n \log M)$ — rất nhanh (`2.0 ms` ở `n = 400`, nhanh hơn ~**77×**) |
| Bộ nhớ | $O(1)$ | $O(1)$ |
| Độ dễ đọc | Rất trực quan, ai đọc cũng hiểu ngay | Ngắn gọn, cần hiểu tính đơn điệu và bất biến `lo/hi/best` |
| Dễ bảo trì | Dễ sửa điều kiện, không sợ sai biên `lo/hi` | Cũng dễ bảo trì nhưng phải cẩn thận khi đổi cận trên/dưới |
| Phù hợp bối cảnh | Chỉ hợp kiểm chứng dữ liệu nhỏ | Phù hợp điều độ cảng lớn và thời gian thực (tối đa `13` bước với `M ≤ 5000`) |

## 6. Lựa chọn

Chọn **Giải pháp 2 (`min_speed_v2`)** làm giải pháp mặc định cho cảng Gemadept vì:
- Cho **cùng kết quả chính xác** như Giải pháp 1 (đã kiểm chứng trên 300 bộ ngẫu nhiên).
- Giảm số lần gọi `hours_needed` từ gần `1.000` lần xuống còn `12–13` lần (gần như không phụ thuộc quy mô tốc độ nhờ $\log_2 5000 \approx 12.3$), nên chạy nhanh hơn ~**77–90 lần** trên bảng đo và xử lý mượt `100.000` tàu trong **`0.5548 s`**.
- Giải pháp 1 vẫn giữ lại ở menu chọn để phục vụ đối chiếu và kiểm thử đúng/sai.
