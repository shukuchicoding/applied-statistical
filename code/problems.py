"""
problems.py -- Cac bai toan mau cho demo: 3 bai cho moi use case.

Muon sua / them bai toan: sua truc tiep danh sach PROBLEMS ben duoi
(gui_demo.py va demo.py deu doc tu day).

    kind = "friedman" : rows = khoi (doi tuong), cols = lua chon, data = bang n x k
    kind = "gof"      : labels = nhom, observed = so dem O, probs = ty le theo H0 ("1/6", "20%", "0.2")
    kind = "indep"    : rows, cols = nhan cua 2 bien, table = bang cheo so dem r x c
"""
from fractions import Fraction


def to_number(s):
    """Doc so tu chuoi: '2,1' -> 2.1 ; '1/6' -> 0.1667 ; '20%' -> 0.2."""
    s = str(s).strip().replace(" ", "")
    pct = s.endswith("%")
    if pct:
        s = s[:-1]
    v = float(Fraction(s.replace(",", ".")))
    return v / 100 if pct else v


PROBLEMS = [
    # ------------------------------------------------------------------ Friedman
    dict(
        id="F1", kind="friedman",
        title="Cà phê: 6 khách chấm điểm 4 loại cà phê",
        context="Một quán cà phê mời 6 khách quen nếm thử 4 loại cà phê và chấm điểm từ 1 đến 10. "
                "Mỗi khách chấm đủ cả 4 loại, nên mỗi khách là một khối.",
        h0="Khách thích 4 loại cà phê như nhau",
        h1="Có ít nhất một loại được đánh giá khác",
        corner="Khách", best="max", hint="điểm cao = thích hơn",
        cols=["Arabica", "Robusta", "Culi", "Moka"],
        rows=["Khách 1", "Khách 2", "Khách 3", "Khách 4", "Khách 5", "Khách 6"],
        data=[[8, 6, 5, 7], [9, 7, 6, 8], [7, 5, 6, 8], [8, 4, 5, 6], [9, 6, 7, 8], [6, 5, 4, 7]],
    ),
    dict(
        id="F2", kind="friedman",
        title="Web: thời gian tải 8 trang web trên 3 trình duyệt",
        context="Đo thời gian tải (giây) của cùng 8 trang web trên 3 trình duyệt. Trang nặng thì chậm ở mọi "
                "trình duyệt, nên so sánh trong từng trang (trang web = khối). Có giá trị bằng nhau và một lần "
                "tải bất thường (7,9 s).",
        h0="3 trình duyệt tải trang nhanh như nhau",
        h1="Có ít nhất một trình duyệt nhanh / chậm hơn",
        corner="Trang web", best="min", hint="thời gian nhỏ = nhanh hơn",
        cols=["Trình duyệt A", "Trình duyệt B", "Trình duyệt C"],
        rows=["Tin tức", "Mua sắm", "Video", "Ngân hàng", "Mạng xã hội", "Wiki", "Bản đồ", "Email"],
        data=[[2.1, 2.4, 2.3], [3.4, 3.9, 3.6], [4.2, 4.1, 4.6], [1.8, 2.2, 2.0],
              [2.9, 3.3, 3.3], [1.2, 1.5, 1.4], [3.8, 7.9, 4.0], [1.6, 1.9, 1.9]],
    ),
    dict(
        id="F3", kind="friedman",
        title="Học máy: độ chính xác (%) của 3 mô hình trên 10 bộ dữ liệu",
        context="Huấn luyện 3 mô hình trên cùng 10 bộ dữ liệu và đo độ chính xác (%). Bộ dữ liệu khó thì mô hình "
                "nào cũng thấp, nên xếp hạng trong từng bộ dữ liệu (bộ dữ liệu = khối). Đây là cách so sánh "
                "nhiều mô hình được khuyến nghị trong học máy (Demšar, 2006).",
        h0="3 mô hình có độ chính xác như nhau",
        h1="Có ít nhất một mô hình khác",
        corner="Bộ dữ liệu", best="max", hint="độ chính xác cao = tốt hơn",
        cols=["Hồi quy logistic", "Random Forest", "Mạng nơ-ron"],
        rows=["Iris", "Titanic", "MNIST", "Thư rác", "Tín dụng", "Bệnh tim", "Ung thư vú",
              "Khách rời bỏ", "Cảm xúc bình luận", "Rượu vang"],
        data=[[95.3, 96.0, 96.7], [79.1, 82.4, 80.6], [92.5, 97.0, 98.4], [92.8, 95.1, 94.6],
              [74.5, 76.2, 75.0], [83.5, 82.8, 81.9], [95.6, 96.1, 97.2], [80.2, 86.3, 84.1],
              [85.4, 83.9, 88.7], [97.2, 98.3, 98.3]],
    ),
    # ------------------------------------------------------------------ Chi-square goodness-of-fit
    dict(
        id="G1", kind="gof",
        title="Xúc xắc: tung 120 lần, xúc xắc có cân đối không?",
        context="Tung một con xúc xắc 120 lần và đếm số lần ra mỗi mặt. Nếu xúc xắc cân đối, "
                "mỗi mặt có xác suất 1/6.",
        h0="Mỗi mặt có xác suất 1/6 (xúc xắc cân đối)",
        h1="Có mặt ra nhiều / ít hơn 1/6",
        labels=["Mặt 1", "Mặt 2", "Mặt 3", "Mặt 4", "Mặt 5", "Mặt 6"],
        observed=[25, 17, 15, 23, 24, 16],
        probs=["1/6"] * 6,
    ),
    dict(
        id="G2", kind="gof",
        title="Giao hàng: tỷ lệ thực tế có đúng như hãng cam kết?",
        context="Hãng giao hàng cam kết: 20% đơn giao sớm, 60% đúng hẹn, 15% trễ 1 ngày, 5% trễ từ 2 ngày. "
                "Kiểm tra ngẫu nhiên 200 đơn hàng.",
        h0="Tỷ lệ thực tế đúng như cam kết",
        h1="Có nhóm lệch khỏi cam kết",
        labels=["Giao sớm", "Đúng hẹn", "Trễ 1 ngày", "Trễ ≥ 2 ngày"],
        observed=[32, 112, 38, 18],
        probs=["20%", "60%", "15%", "5%"],
    ),
    dict(
        id="G3", kind="gof",
        title="Chatbot: có thiên vị vị trí đáp án trắc nghiệm?",
        context="Cho một chatbot AI làm 200 câu trắc nghiệm A/B/C/D; đáp án đúng được trộn đều (mỗi chữ 25%). "
                "Đếm số lần chatbot chọn mỗi chữ cái. Mô hình ngôn ngữ đôi khi ưa một vị trí nhất định.",
        h0="Chatbot chọn A, B, C, D với tỷ lệ như nhau (25%)",
        h1="Chatbot ưa / tránh một số vị trí",
        labels=["A", "B", "C", "D"],
        observed=[62, 55, 46, 37],
        probs=["25%"] * 4,
    ),
    # ------------------------------------------------------------------ Chi-square independence
    dict(
        id="I1", kind="indep",
        title="Đi học: giới tính × phương tiện đi học (200 sinh viên)",
        context="Hỏi 100 sinh viên nam và 100 sinh viên nữ về phương tiện đi học chính.",
        h0="Phương tiện đi học không phụ thuộc giới tính",
        h1="Phương tiện đi học có liên quan tới giới tính",
        corner="Giới tính",
        rows=["Nam", "Nữ"],
        cols=["Xe máy", "Xe buýt", "Xe đạp", "Đi bộ"],
        table=[[50, 15, 20, 15], [30, 35, 15, 20]],
    ),
    dict(
        id="I2", kind="indep",
        title="Dùng AI: ngành học × mức độ dùng AI khi học (300 sinh viên)",
        context="Khảo sát ngẫu nhiên 300 sinh viên: ngành học và mức độ dùng công cụ AI (ChatGPT, Copilot, ...) "
                "khi học.",
        h0="Mức độ dùng AI độc lập với ngành học",
        h1="Mức độ dùng AI có liên quan tới ngành học",
        corner="Ngành",
        rows=["CNTT", "Kinh tế", "Cơ khí"],
        cols=["Thường xuyên", "Thỉnh thoảng", "Hiếm khi"],
        table=[[70, 38, 12], [44, 38, 18], [26, 30, 24]],
    ),
    dict(
        id="I3", kind="indep",
        title="A/B/C testing: giao diện trang bán hàng (1 200 khách)",
        context="Website chia ngẫu nhiên khách vào 3 phiên bản giao diện (mỗi bản 400 khách) và ghi lại "
                "khách có mua hàng hay không.",
        h0="Tỷ lệ mua hàng không phụ thuộc phiên bản giao diện",
        h1="Phiên bản giao diện có ảnh hưởng tới việc mua hàng",
        corner="Phiên bản",
        rows=["Giao diện A", "Giao diện B", "Giao diện C"],
        cols=["Mua", "Không mua"],
        table=[[48, 352], [78, 322], [52, 348]],
    ),
]


def by_kind(kind):
    return [p for p in PROBLEMS if p["kind"] == kind]
