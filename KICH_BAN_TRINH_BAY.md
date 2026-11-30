# Kịch bản trình bày 15 phút: Friedman Test & Chi-Square Test

Nhóm 4: Lê Minh Việt Anh · Trần Văn Hậu · Bùi Việt Hoàng

Slide: `main.pdf` (16 trang) · Demo: `code/gui_demo.py` (Python 3.8+, cần `tkinter`, `matplotlib`, `numpy`).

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
| 0:30 | Kiểm định phi tham số là gì? | Không giả định dạng phân phối. Ba biểu tượng bên trái: nên dùng khi dữ liệu thứ bậc / số đếm, mẫu nhỏ, có ngoại lai. Hình bên phải: giá trị 100 chỉ còn là hạng 5; hai số 5 chia đều hạng 2,5. Dải dưới: dữ liệu gốc → hạng / số đếm → thống kê Q, χ² → tra phân phối χ² ra p-value. |
| 1:30 | Phân biệt với các phương pháp khác | Mỗi cột một cặp: thẻ trên (tô màu) là phương pháp nhóm trình bày, thẻ dưới là phương pháp hay bị nhầm, dải giữa nói điểm khác nhau. Đọc H₀ của từng thẻ, rồi chỉ vào hình. **Friedman vs Kruskal–Wallis**: Friedman có H₀ "các điều kiện có hiệu ứng tương tự nhau"; Kruskal–Wallis có H₀ "quần thể gốc của k mẫu tương tự nhau, ít nhất về xu hướng trung tâm (trung vị)". Hình: cùng 6 khách nếm cả 4 loại cà phê (cùng nhóm) hay mỗi nhóm khách chỉ nếm một loại (nhóm khác nhau). **χ² goodness-of-fit vs Kolmogorov–Smirnov**: cùng H₀ "dữ liệu tuân theo một phân phối đã chỉ định", nhưng K–S dành cho phân phối liên tục F₀. Hình: số đếm theo loại (xúc xắc có cân đối không) hay số đo liên tục (chiều cao có phân phối chuẩn không; D là khoảng lệch lớn nhất giữa bậc thang dữ liệu và đường F₀). **χ² independence vs McNemar**: independence có H₀ "trong quần thể, hai biến định tính độc lập với nhau"; McNemar có H₀ "phân phối biên của hai lần đo bằng nhau" (p₁₂ = p₂₁: xác suất đổi từ có sang không bằng xác suất đổi từ không sang có). Hình: mỗi người hỏi một lần (giới tính × cách đi học: mỗi cột là tỷ lệ nam / nữ của một phương tiện) hay cùng người hỏi hai lần (muốn mua trước và sau quảng cáo; McNemar chỉ so số người đổi ý: có → không (5) với không → có (20)). |
| 3:00 | Friedman: ý tưởng | Người dễ tính / khó tính chấm khác thang; xếp hạng trong từng người thì ai cũng về thang 1..k. Bảng bên phải: mỗi hàng là một khối (người), mỗi cột là một lựa chọn; H₀: các lựa chọn như nhau; các khối phải độc lập. |
| 3:45 | Các bước Friedman (3 slide) | Mỗi slide: bước kiểm định bên trái, code tương ứng bên phải. 1/3: giả thuyết; xếp hạng trong từng hàng bằng `midranks` (5 5 3 8 → 2,5 2,5 1 4, ties = [2]: giá trị trùng nhận hạng trung bình). 2/3: tổng hạng R_j, thống kê Q, hiệu chỉnh C rồi lấy Q chia cho C; đó là các nhãn B3–B5 trong `friedman_core` (B2 gọi `midranks`, B6 gọi `chi2_sf`). 3/3: tra χ² với df = k − 1; `chi2_sf` tính p bằng hàm gamma không đầy đủ (Incomplete Gamma Function); ví dụ F2: Q = 9,75, C = 0,9375, Q_hc = 10,40, p ≈ 0,0055 → bác bỏ. |
| 6:00 | Chi-square: ý tưởng | So O với E: O − E lớn → χ² lớn → nghi ngờ H₀. Hai dạng: goodness-of-fit (1 biến, so với tỷ lệ cho trước) và independence (2 biến, bảng chéo). |
| 6:45 | Các bước Chi-square (2 slide) | Bước bên trái đi theo ví dụ, code bên phải. Goodness-of-fit với xúc xắc G1: E = 120 × 1/6 = 20, mọi E ≥ 5, χ² = 5,0, df = 5, p ≈ 0,416 → chưa bác bỏ (`chi2_gof_core`, nhãn B3–B6). Independence với I1: ô Nam–Xe máy E = 100 × 80 / 200 = 40, mọi E ≥ 17,5, χ² ≈ 14,43, df = 3, p ≈ 0,002 → bác bỏ (`chi2_independence_core`). |
| 8:15 | Demo (3 slide) | Mỗi slide 3 thẻ bài toán (hình, dữ liệu, H₀); mã F1–F3, G1–G3, I1–I3 trùng với giao diện. Giới thiệu nhanh rồi chuyển sang giao diện. |
| 9:00 | **Demo giao diện** | Khoảng 4,5 phút, xem mục dưới. |
| 13:30 | Tổng kết | Mỗi phương pháp 2 ưu điểm (✓) và 2 nhược điểm (✗). Friedman: không giả định chuẩn, ít nhạy với ngoại lai; nhưng mất độ lớn chênh lệch, muốn biết cặp nào khác thì phải hậu kiểm. χ² goodness-of-fit: đơn giản (so O với E), kiểm tra được mọi bộ tỷ lệ lý thuyết; nhưng biến liên tục thì dùng K–S, cần mẫu đủ lớn (mọi E ≥ 5). χ² independence: bảng r × c bất kỳ, có phần dư và Cramér's V; nhưng cần E ≥ 5 (bảng 2 × 2 mẫu nhỏ dùng Fisher), không chỉ ra nhân quả. Cảm ơn, hỏi đáp. |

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
7. *Hỏi cùng một nhóm người trước và sau (có / không), dùng χ² independence được không?* Không: hai lần trả lời của cùng một người không độc lập. Dùng McNemar, chỉ so số người đổi từ "có" sang "không" với số người đổi từ "không" sang "có".
