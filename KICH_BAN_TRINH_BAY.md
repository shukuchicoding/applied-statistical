# Kịch bản trình bày 15 phút: Friedman Test & Chi-Square Test

Nhóm 4: Lê Minh Việt Anh · Trần Văn Hậu · Bùi Việt Hoàng

Slide: `slides/main.pdf` (15 trang) · Demo: `code/gui_demo.py` (Python 3.8+, cần `tkinter`, `matplotlib`, `numpy`).

## Chuẩn bị trước giờ trình bày

```bash
cd code
python gui_demo.py        # mở sẵn giao diện, để cạnh file PDF
python demo.py all        # dự phòng: chạy 9 bài toán trên terminal (không cần giao diện)
```

* Giao diện có 3 tab, mỗi tab một use case, mỗi tab 3 bài toán. Dữ liệu sửa trực tiếp trong bảng; nút "↺ Dữ liệu mẫu" để quay lại dữ liệu gốc.
* Bài toán nằm trong `code/problems.py`; sửa hoặc thêm bài toán ở đó (giao diện và `demo.py` cùng đọc file này).
* Code trên slide được trích nguyên văn từ `code/nonparam_scratch.py`. Sửa code thì chạy `cd slides && python make_figures.py`, rồi `lualatex main` **3 lần** (lần 1-2 thanh tiêu đề có thể chưa hiện).

## Dòng thời gian

| Phút | Slide | Nói gì |
|---|---|---|
| 0:00 | Tiêu đề, nội dung | Giới thiệu nhóm. Hai kiểm định phi tham số, có code tự viết và demo. |
| 0:30 | Kiểm định phi tham số là gì? | Không giả định dạng phân phối; dùng thứ hạng / số đếm. Giá trị 100 chỉ còn là hạng 5. Cách làm chung: dữ liệu gốc → hạng / số đếm → thống kê → phân phối đã biết khi H₀ đúng. |
| 1:30 | Các phương pháp kiểm định phi tham số | Đọc theo cột: use case, dữ liệu đầu vào, thiết kế mẫu, tương ứng có tham số. Hai hàng tô màu là phần trình bày: Friedman (khối đầy đủ, đo lặp lại) và Chi-square (số đếm). |
| 3:00 | Friedman: ý tưởng | Người dễ tính / khó tính chấm khác thang; xếp hạng trong từng khối thì công bằng. |
| 3:45 | Các bước Friedman | Nhấn bước 2 (phát hiện giá trị trùng, ghi cỡ t) và bước 5 (C = 1 − Σ(t³ − t)/(n·k·(k² − 1)), Q chia cho C). |
| 5:00 | Cài đặt Friedman | `midranks`: hạng trung bình và danh sách nhóm trùng; `friedman_core`: nhãn B2–B6 khớp các bước; `chi2_sf`: p-value tự tính bằng hàm gamma bất toàn. |
| 6:00 | Chi-square: ý tưởng | So O với E; hai dạng goodness-of-fit (1 biến) và independence (2 biến). |
| 6:45 | Các bước Chi-square | Hai cách tính E; kiểm tra E ≥ 5; bậc tự do. |
| 7:30 | Cài đặt Chi-square | `chi2_gof_core` và `chi2_independence_core`, nhãn B3–B6. |
| 8:15 | Demo (3 slide) | Giới thiệu nhanh 9 bài toán, rồi chuyển sang giao diện. |
| 9:00 | **Demo giao diện** | Khoảng 4,5 phút, xem mục dưới. |
| 13:30 | Tổng kết | Dùng kiểm định nào, khi nào; một ưu, một nhược mỗi loại. Cảm ơn, hỏi đáp. |

## Demo giao diện (khoảng 4,5 phút)

Mỗi tab: ① Bài toán (bối cảnh, H₀, H₁) → ② Dữ liệu (bảng sửa được) → **▶ Chạy kiểm định** → khung kết luận, ③ Các bước tính, ④ Mô hình thống kê.

1. **Tab ① Friedman**
   * **F2 Web**: bảng hạng có ô cam (giá trị trùng); bước 2 liệt kê nhóm trùng; bước 5 C = 0,9375, Q = 9,750 → 10,400; p = 0,0055 → bác bỏ; trình duyệt A nhanh nhất. Giá trị 7,9 s bất thường vẫn chỉ là hạng 3.
   * **F3 Học máy**: p = 0,0231 → bác bỏ ở α = 0,05; đổi **mức ý nghĩa α = 0,01** rồi chạy lại → chưa đủ bằng chứng.
2. **Tab ② Chi-square goodness-of-fit**
   * **G2 Giao hàng**: E = N × p₀ = 40, 120, 30, 10; nhóm "Trễ ≥ 2 ngày" đóng góp 6,40; p = 0,014 → bác bỏ.
   * **G3 Chatbot**: p = 0,069 → chưa đủ bằng chứng ở α = 0,05; đổi α = 0,10 → bác bỏ.
3. **Tab ③ Chi-square independence**
   * **I2 Dùng AI**: E = tổng hàng × tổng cột ÷ N; ô đỏ CNTT–Thường xuyên, Cơ khí–Hiếm khi; p < 0,001.
   * **I3 A/B/C testing**: giao diện B có tỷ lệ mua cao hơn kỳ vọng; p = 0,005.
4. (Tuỳ chọn) Sửa một ô trong bảng, hoặc **+ Hàng / + Cột**, rồi chạy lại để thấy kết quả đổi theo.

Các bài còn lại (F1 Cà phê, G1 Xúc xắc, I1 Đi học) để dùng khi có câu hỏi hoặc còn thời gian.

## Phương án dự phòng

| Sự cố | Cách xử lý |
|---|---|
| Giao diện không mở được | `python demo.py F2 G2 I2` in đủ các bước trên terminal. |
| Màn hình máy chiếu nhỏ | Giao diện tự hiện thanh cuộn; lăn chuột để xem phần dưới, Shift + lăn chuột để cuộn ngang. |
| Thiếu thời gian | Mỗi tab chỉ chạy một bài (F2, G2, I2). |

## Câu hỏi có thể gặp

1. *Bác bỏ H₀ rồi, làm sao biết lựa chọn nào khác lựa chọn nào?* Cần kiểm định hậu kiểm so sánh từng cặp (Nemenyi, Holm); `friedman_posthoc` trong thư viện có sẵn.
2. *Vì sao phải hiệu chỉnh khi có giá trị trùng?* Hạng trung bình làm phương sai của hạng nhỏ đi, nên Q tính theo công thức gốc bị đánh giá thấp; chia cho C ≤ 1 bù lại phần đó.
3. *Vì sao Friedman cần mỗi khối đủ k giá trị?* Mỗi hàng xếp hạng riêng từ đủ k giá trị; thiếu dữ liệu thì dùng phương pháp khác (Durbin).
4. *Vì sao bậc tự do là k − 1 và (r − 1)(c − 1)?* Tổng hạng (hoặc tổng hàng, tổng cột) đã cố định, nên biết các giá trị còn lại thì suy ra được giá trị cuối.
5. *p > α có nghĩa H₀ đúng?* Không, chỉ là chưa đủ bằng chứng để bác bỏ.
6. *Nếu có ô E < 5 thì sao?* Gộp các nhóm nhỏ lại, hoặc dùng kiểm định chính xác (Fisher / p hoán vị); giao diện tự cảnh báo ở bước kiểm tra điều kiện.
