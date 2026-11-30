"""
gui_demo.py -- Giao dien demo kiem dinh Friedman & Chi-square (Tkinter + matplotlib).

Moi tab la mot use case (Friedman, Chi-square goodness-of-fit, Chi-square independence);
moi use case co 3 bai toan mau lay tu problems.py. Sua du lieu truc tiep tren bang roi bam
"Chay kiem dinh" de xem cac buoc tinh trung gian va bieu do mo hinh thong ke.
Moi phep tinh goi nonparam_scratch.py; matplotlib chi dung de ve.

    python gui_demo.py
    python gui_demo.py --screenshot DIR    # tu chay cac tab va chup man hinh (de kiem tra giao dien)
"""
import math
import os
import sys
import textwrap
import tkinter as tk
from tkinter import messagebox, ttk

import matplotlib
matplotlib.use("TkAgg")
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure

import nonparam_scratch as ns
from problems import by_kind, to_number

# ---------------------------------------------------------------- mau & chu
BLUE, ORANGE, NAVY, RED, GREEN = "#2F6DB0", "#D9661A", "#003366", "#CE1628", "#2E8B57"
INK, MUTED, GRID = "#231F20", "#5F6368", "#D5DCE6"
BG, CARD, HEAD, FOOT = "#EEF1F6", "#FFFFFF", "#E6EDF7", "#F3F6FA"
TIE = "#FCE0C8"                                   # o co gia tri trung
UP, UP2, DOWN, DOWN2 = "#F9D3D7", "#F2A7AF", "#D6E4F5", "#A9C4E6"   # O lon / nho hon E
DIV = LinearSegmentedColormap.from_list("hust_div", [BLUE, "#F4F4F4", RED])

UI = "Segoe UI"
F_BASE = (UI, 13)
F_SMALL = (UI, 12)
F_BOLD = (UI + " Semibold", 13)
F_TITLE = (UI + " Semibold", 15)
F_VERDICT = (UI + " Semibold", 15)
F_HEAD = (UI + " Semibold", 17)

matplotlib.rcParams.update({
    "font.family": [UI, "DejaVu Sans"], "font.size": 12, "axes.titlesize": 13.5,
    "axes.titleweight": "semibold", "axes.titlecolor": INK, "axes.labelcolor": INK,
    "axes.edgecolor": "#9AA3AE", "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": INK, "ytick.color": MUTED, "xtick.labelsize": 12, "ytick.labelsize": 11.5,
    "grid.color": GRID, "figure.facecolor": CARD, "legend.frameon": False, "legend.fontsize": 11.5,
})
ALPHAS = ["0.10", "0.05", "0.01"]


def g(x):
    """So gon: 2.5, 16, 0.125."""
    return "%g" % round(x, 4)


def f3(x):
    return "%.3f" % x


def fmt_p(p):
    return "%.4f" % p if p >= 0.0001 else "%.1e" % p


def parse_value(s, where):
    try:
        return to_number(s)
    except (ValueError, ZeroDivisionError):
        raise ValueError("Ô %s: không đọc được số '%s'." % (where, s))


def parse_count(s, where):
    v = parse_value(s, where)
    if v < 0 or v != int(v):
        raise ValueError("Ô %s: số đếm phải là số nguyên không âm (đang là '%s')." % (where, s))
    return int(v)


def chi2_pdf(x, df):
    k = df / 2.0
    return np.exp((k - 1) * np.log(x) - x / 2 - k * math.log(2) - math.lgamma(k))


def wrap(s, n=12):
    return textwrap.fill(str(s), n)


def autowrap(label, pad=4):
    """Nhan tu xuong dong theo be rong o chua no (width=1: nhan khong tu day rong cot)."""
    label.configure(width=1)
    label.bind("<Configure>", lambda e: label.configure(wraplength=max(120, e.width - pad)))
    return label


# ---------------------------------------------------------------- thanh phan giao dien
class Scrollable(tk.Frame):
    """Khung cuon: noi dung lon hon cua so thi cuon doc / ngang de xem het."""

    def __init__(self, master):
        super().__init__(master, bg=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, yscrollincrement=24, xscrollincrement=24)
        ys = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        xs = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        ys.grid(row=0, column=1, sticky="ns")
        xs.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.body = tk.Frame(self.canvas, bg=BG, padx=14, pady=12)
        self._win = self.canvas.create_window(0, 0, window=self.body, anchor="nw")
        self.body.bind("<Configure>", self._fit)
        self.canvas.bind("<Configure>", self._fit)

    def _fit(self, _=None):
        w = max(self.canvas.winfo_width(), self.body.winfo_reqwidth())
        h = max(self.canvas.winfo_height(), self.body.winfo_reqheight())
        self.canvas.itemconfigure(self._win, width=w, height=h)
        self.canvas.configure(scrollregion=(0, 0, w, h))


def card(parent, title):
    f = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=GRID)
    tk.Label(f, text=title, font=F_TITLE, fg=NAVY, bg=CARD, anchor="w").pack(fill="x", padx=14, pady=(10, 4))
    return f


class GridEditor(tk.Frame):
    """Bang nhap lieu: o goc, tieu de cot, nhan hang, cac o du lieu; them / bot hang, cot."""

    def __init__(self, master, fixed_cols=None, cell_width=8, label_width=14, new_row="Hàng", new_col="Cột"):
        super().__init__(master, bg=CARD)
        self.fixed_cols, self.cell_width, self.label_width = fixed_cols, cell_width, label_width
        self.new_row, self.new_col = new_row, new_col
        self.corner = tk.StringVar()
        self.rows, self.cols, self.cells = [], [], []
        self.grid_frame = tk.Frame(self, bg=GRID, padx=1, pady=1)
        self.grid_frame.pack(anchor="w")

    def load(self, corner, rows, cols, values):
        self.corner.set(corner)
        self.rows = [tk.StringVar(value=r) for r in rows]
        self.cols = [tk.StringVar(value=c) for c in cols]
        self.cells = [[tk.StringVar(value=g(v) if isinstance(v, (int, float)) else str(v)) for v in row]
                      for row in values]
        self._build()

    def _entry(self, var, head=False, width=None, left=False):
        return tk.Entry(self.grid_frame, textvariable=var, font=F_BOLD if head else F_BASE,
                        width=width or self.cell_width, justify="left" if left else "center", relief="flat",
                        bg=HEAD if head else "white", fg=NAVY if head and not left else INK,
                        highlightthickness=1, highlightbackground=HEAD if head else "white",
                        highlightcolor=BLUE, insertbackground=INK)

    def _build(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        opts = dict(sticky="nsew", padx=(0, 1), pady=(0, 1))
        # be rong moi cot vua voi chu dai nhat trong cot (khong bi cat tieu de)
        lw = max([self.label_width, len(self.corner.get()) + 2] + [len(v.get()) + 2 for v in self.rows])
        cw = [max([self.cell_width, len(v.get()) + 2] + [len(row[j].get()) + 2 for row in self.cells])
              for j, v in enumerate(self.cols)]
        tk.Label(self.grid_frame, textvariable=self.corner, font=F_BOLD, bg=HEAD, fg=MUTED, anchor="w",
                 padx=6).grid(row=0, column=0, **opts)
        for j, var in enumerate(self.cols):
            if self.fixed_cols:
                w = tk.Label(self.grid_frame, textvariable=var, font=F_BOLD, bg=HEAD, fg=NAVY, padx=8)
            else:
                w = self._entry(var, head=True, width=cw[j])
            w.grid(row=0, column=j + 1, ipady=4, **opts)
        for i, var in enumerate(self.rows):
            self._entry(var, head=True, width=lw, left=True).grid(row=i + 1, column=0, ipady=4, **opts)
            for j, cv in enumerate(self.cells[i]):
                self._entry(cv, width=cw[j]).grid(row=i + 1, column=j + 1, ipady=4, **opts)

    def add_row(self):
        self.rows.append(tk.StringVar(value="%s %d" % (self.new_row, len(self.rows) + 1)))
        self.cells.append([tk.StringVar(value="") for _ in self.cols])
        self._build()

    def del_row(self):
        if len(self.rows) > 2:
            self.rows.pop()
            self.cells.pop()
            self._build()

    def add_col(self):
        if self.fixed_cols:
            return
        self.cols.append(tk.StringVar(value="%s %d" % (self.new_col, len(self.cols) + 1)))
        for row in self.cells:
            row.append(tk.StringVar(value=""))
        self._build()

    def del_col(self):
        if not self.fixed_cols and len(self.cols) > 2:
            self.cols.pop()
            for row in self.cells:
                row.pop()
            self._build()

    def get(self):
        return ([v.get().strip() for v in self.rows], [v.get().strip() for v in self.cols],
                [[c.get() for c in row] for row in self.cells])


def draw_model(ax, stat, df, p, alpha, name):
    """Mo hinh thong ke: phan phoi chi2(df) khi H0 dung, vung bac bo, vi tri thong ke va p-value."""
    crit = ns.chi2_isf(alpha, df)
    xmax = max(crit * 1.8, stat * 1.25, df + 4 * math.sqrt(2 * df))
    xs = np.linspace(0.02 if df > 1 else 0.05, xmax, 700)
    ys = chi2_pdf(xs, df)
    top = float(ys[xs >= min(0.4, 0.03 * xmax)].max()) * 1.38
    ax.plot(xs, ys, color=NAVY, lw=2.2)
    ax.fill_between(xs[xs >= crit], ys[xs >= crit], color=RED, alpha=0.16, lw=0)
    ax.fill_between(xs[xs >= stat], ys[xs >= stat], color=ORANGE, alpha=0.55, lw=0)
    ax.plot([crit, crit], [0, top * 0.86], color=RED, ls="--", lw=1.3)
    right = stat < crit                               # nhan dat phia khong co thong ke
    ax.text(crit + (0.012 if right else -0.012) * xmax, top * 0.42, "giá trị tới hạn = %s" % f3(crit), rotation=90,
            ha="left" if right else "right", va="center", color=RED, fontsize=11)
    ax.text(xmax, top * 0.99, "vùng bác bỏ (α = %g)" % alpha, ha="right", va="top", color=RED, fontsize=11,
            bbox=dict(fc=RED, ec="none", alpha=0.10, pad=2))
    ax.plot([stat, stat], [0, top * 0.6], color=ORANGE, lw=2.8)
    ha = "right" if stat > 0.82 * xmax else ("left" if stat < 0.12 * xmax else "center")
    ax.text(stat, top * 0.62, "%s = %s\np = %s" % (name, f3(stat), fmt_p(p)), ha=ha, va="bottom", color=ORANGE,
            fontsize=12.5, fontweight="bold", bbox=dict(fc="white", ec="none", alpha=0.9, pad=1))
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, top)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel(name)
    ax.set_title("Phân phối χ² (df = %d) khi H₀ đúng" % df, loc="left")


# ---------------------------------------------------------------- tab chung
class BaseTab(tk.Frame):
    kind = ""
    hint = ""

    def __init__(self, master):
        super().__init__(master, bg=BG)
        self.problems = by_kind(self.kind)
        self.wrap = 760
        self.scroll = Scrollable(self)
        self.scroll.pack(fill="both", expand=True)
        b = self.scroll.body
        b.columnconfigure(0, weight=1, uniform="col")
        b.columnconfigure(1, weight=1, uniform="col")

        bar = tk.Frame(b, bg=BG)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        tk.Label(bar, text="Bài toán", font=F_BOLD, bg=BG, fg=INK).pack(side="left")
        self.choice = ttk.Combobox(bar, state="readonly", width=54, font=F_BASE,
                                   values=["%s · %s" % (p["id"], p["title"]) for p in self.problems])
        self.choice.pack(side="left", padx=(8, 20))
        self.choice.bind("<<ComboboxSelected>>", lambda e: self.load(self.choice.current()))
        tk.Label(bar, text="Mức ý nghĩa α", font=F_BOLD, bg=BG, fg=INK).pack(side="left")
        self.alpha = ttk.Combobox(bar, state="readonly", width=5, font=F_BASE, values=ALPHAS)
        self.alpha.set("0.05")
        self.alpha.pack(side="left", padx=(8, 20))
        ttk.Button(bar, text="▶  Chạy kiểm định", style="Accent.TButton", command=self.run).pack(side="left")
        ttk.Button(bar, text="↺  Dữ liệu mẫu", command=lambda: self.load(self.choice.current())).pack(
            side="left", padx=8)

        left = tk.Frame(b, bg=BG)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        pc = card(left, "① Bài toán")
        pc.pack(fill="x")
        self.context = autowrap(tk.Label(pc, font=F_BASE, bg=CARD, fg=INK, justify="left", anchor="w"))
        self.context.pack(fill="x", padx=14)
        hf = tk.Frame(pc, bg=CARD)
        hf.pack(fill="x", padx=14, pady=(8, 12))
        self.hyp = []
        for i, name in enumerate(("H₀", "H₁")):
            tk.Label(hf, text=name, font=F_BOLD, bg=CARD, fg=NAVY).grid(row=i, column=0, sticky="nw", padx=(0, 10))
            lab = autowrap(tk.Label(hf, font=F_BASE, bg=CARD, fg=INK, justify="left", anchor="w"))
            lab.grid(row=i, column=1, sticky="ew")
            self.hyp.append(lab)
        hf.columnconfigure(1, weight=1)
        self.verdict = autowrap(tk.Label(left, font=F_VERDICT, justify="left", anchor="w", padx=16, pady=14), 36)
        self.verdict.pack(fill="x", pady=(10, 0))

        dc = card(b, "② Dữ liệu  (bấm vào ô để sửa; tên hàng / cột cũng sửa được)")
        dc.grid(row=1, column=1, sticky="nsew")
        self.editor = self.make_editor(dc)
        self.editor.pack(anchor="w", padx=14, pady=(2, 8))
        tools = tk.Frame(dc, bg=CARD)
        tools.pack(fill="x", padx=14, pady=(0, 12))
        self.make_tools(tools)
        autowrap(tk.Label(dc, text=self.hint, font=F_SMALL, fg=MUTED, bg=CARD, anchor="w", justify="left")).pack(
            fill="x", padx=14, pady=(0, 10))

        sc = card(b, "③ Các bước tính (kết quả trung gian)")
        sc.grid(row=2, column=0, sticky="nsew", padx=(0, 10), pady=(10, 0))
        self.steps = tk.Frame(sc, bg=CARD)
        self.steps.pack(fill="both", expand=True, pady=(0, 10))
        mc = card(b, "④ Mô hình thống kê")
        mc.grid(row=2, column=1, sticky="nsew", pady=(10, 0))
        # khung chua bieu do co chieu cao co dinh, be rong theo cot (bieu do khong tu day rong cua so)
        ratio = float(self.tk.call("tk", "scaling")) / (96 / 72)
        holder = tk.Frame(mc, bg=CARD, width=int(560 * ratio), height=int(470 * ratio))
        holder.pack_propagate(False)
        holder.pack(fill="x", padx=6, pady=(0, 8))
        self.fig = Figure(figsize=(7.8, 4.7), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=holder)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        # matplotlib cap nhat DPI khi hien widget lan dau -> dong bo lai kich thuoc hinh sau do
        self.canvas.get_tk_widget().bind("<Map>", lambda e: self.after(120, self.refresh_figure), add="+")
        self.choice.current(0)
        self.load(0)

    # ---- nap bai toan
    def load(self, idx):
        self.pb = self.problems[idx]
        self.context.configure(text=self.pb["context"])
        self.hyp[0].configure(text=self.pb["h0"])
        self.hyp[1].configure(text=self.pb["h1"])
        self.load_editor(self.pb)
        self.verdict.configure(text="Sửa dữ liệu nếu muốn, rồi bấm  ▶ Chạy kiểm định", fg=MUTED, bg="#E2E7EE")
        self.clear_steps()
        self.caption("Các bước tính sẽ hiện ở đây sau khi chạy kiểm định.")
        self.fig.clear()
        self.fig.text(0.5, 0.5, "Biểu đồ hiện sau khi chạy kiểm định", ha="center", va="center", color=MUTED,
                      fontsize=14)
        self.refresh_figure()

    def run(self):
        try:
            parsed = self.read_data()
        except ValueError as e:
            messagebox.showerror("Dữ liệu chưa hợp lệ", str(e))
            return
        self.show(parsed, float(self.alpha.get()))

    # ---- hien thi cac buoc
    def clear_steps(self):
        for w in self.steps.winfo_children():
            w.destroy()

    def caption(self, text):
        autowrap(tk.Label(self.steps, text=text, font=F_SMALL, fg=MUTED, bg=CARD, anchor="w", justify="left",
                          wraplength=self.wrap)).pack(fill="x", padx=14, pady=(2, 6))

    def table(self, header, rows, style=None):
        f = tk.Frame(self.steps, bg=GRID, padx=1, pady=1)
        f.pack(anchor="w", padx=14, pady=(0, 10))
        for j, h in enumerate(header):
            tk.Label(f, text=h, font=F_BOLD, bg=HEAD, fg=NAVY if j else MUTED, padx=10, pady=4,
                     anchor="w" if j == 0 else "center").grid(row=0, column=j, sticky="nsew", padx=(0, 1), pady=(0, 1))
        for i, row in enumerate(rows):
            for j, txt in enumerate(row):
                st = {"bg": HEAD if j == 0 else CARD, "fg": INK, "font": F_BOLD if j == 0 else F_BASE}
                st.update((style and style(i, j)) or {})
                tk.Label(f, text=txt, padx=10, pady=3, anchor="w" if j == 0 else "center", **st).grid(
                    row=i + 1, column=j, sticky="nsew", padx=(0, 1), pady=(0, 1))

    def step(self, no, text, strong=False):
        row = tk.Frame(self.steps, bg=CARD)
        row.pack(fill="x", padx=14, pady=3)
        tk.Label(row, text=str(no), font=(UI + " Semibold", 11), bg=NAVY, fg="white", width=2).pack(
            side="left", anchor="n", pady=3)
        autowrap(tk.Label(row, text=text, font=F_BOLD if strong else F_BASE, bg=CARD, fg=INK, justify="left",
                          anchor="w", wraplength=self.wrap - 50)).pack(side="left", fill="x", expand=True, padx=(8, 0))

    def conclude(self, no, name, stat, crit, p, alpha, msg):
        reject = p < alpha
        self.step(no, "Kết luận: %s = %s %s %s  (p %s α = %g)  ⇒  %s" % (
            name, f3(stat), ">" if stat > crit else "≤", f3(crit), "<" if reject else "≥", alpha,
            "bác bỏ H₀" if reject else "chưa đủ bằng chứng bác bỏ H₀"), strong=True)
        self.verdict.configure(
            text="%s\n%s = %s %s giá trị tới hạn %s   ·   p = %s %s α = %g\n%s" % (
                "BÁC BỎ H₀" if reject else "CHƯA ĐỦ BẰNG CHỨNG BÁC BỎ H₀", name, f3(stat),
                ">" if stat > crit else "≤", f3(crit), fmt_p(p), "<" if reject else "≥", alpha, msg),
            fg="white", bg=RED if reject else GREEN)

    def new_figure(self):
        self.fig.clear()
        return self.fig.subplots(1, 2, gridspec_kw={"width_ratios": [1, 1.15]})

    def finish_figure(self):
        self.refresh_figure()

    def refresh_figure(self):
        """Dat kich thuoc hinh dung bang khung chua (tranh hinh bi cat khi man hinh co DPI cao)."""
        w = self.canvas.get_tk_widget()
        W, H = w.winfo_width(), w.winfo_height()
        if W > 20 and H > 20:
            self.fig.set_size_inches(W / self.fig.dpi, H / self.fig.dpi, forward=False)
        if self.fig.axes:
            self.fig.tight_layout(w_pad=2.5)
        self.canvas.draw_idle()

    def buttons(self, frame, items):
        for txt, cmd in items:
            ttk.Button(frame, text=txt, command=cmd).pack(side="left", padx=(0, 6))


# ---------------------------------------------------------------- Friedman
class FriedmanTab(BaseTab):
    kind = "friedman"
    hint = "Hàng = khối (đối tượng được đo / chấm), cột = lựa chọn. Mỗi khối phải có đủ giá trị cho mọi lựa chọn."

    def make_editor(self, parent):
        return GridEditor(parent, cell_width=9, label_width=17, new_row="Khối", new_col="Lựa chọn")

    def make_tools(self, f):
        e = self.editor
        self.buttons(f, (("+ Hàng", e.add_row), ("− Hàng", e.del_row), ("+ Cột", e.add_col), ("− Cột", e.del_col)))

    def load_editor(self, pb):
        self.editor.load(pb["corner"], pb["rows"], pb["cols"], pb["data"])

    def read_data(self):
        rows, cols, cells = self.editor.get()
        if len(cols) < 3 or len(rows) < 2:
            raise ValueError("Friedman cần ít nhất 3 lựa chọn (cột) và 2 khối (hàng).")
        data = [[parse_value(c, "(%s, %s)" % (r, cols[j])) for j, c in enumerate(row)] for r, row in zip(rows, cells)]
        return rows, cols, data

    def show(self, parsed, alpha):
        rows, cols, data = parsed
        res = ns.friedman_core(data)
        n, k, df = len(data), len(cols), res["df"]
        crit = ns.chi2_isf(alpha, df)
        exp_R = n * (k + 1) / 2
        ties, tie_cells = [], set()                   # phat hien gia tri trung trong tung hang
        for i, row in enumerate(data):
            for v in sorted(set(row)):
                if row.count(v) > 1:
                    ties.append((rows[i], v, row.count(v)))
                    tie_cells |= {(i, j) for j, x in enumerate(row) if x == v}

        self.clear_steps()
        self.caption("Mỗi ô: giá trị gốc → hạng trong hàng (1 = nhỏ nhất).  Ô cam: giá trị trùng nhận hạng trung bình.")
        body = [[rows[i]] + ["%s → %s" % (g(v), g(r)) for v, r in zip(data[i], res["ranks"][i])] for i in range(n)]
        body.append(["Tổng hạng R"] + [g(x) for x in res["R"]])
        body.append(["Kỳ vọng n(k+1)/2"] + [g(exp_R)] * k)

        def style(i, j):
            if i >= n:
                return {"font": F_BOLD, "bg": HEAD if j == 0 else FOOT}
            if j and (i, j - 1) in tie_cells:
                return {"bg": TIE}
        self.table([self.editor.corner.get()] + cols, body, style)

        self.step(1, "Xếp hạng trong từng hàng: nhỏ nhất = 1, lớn nhất = k = %d; giá trị trùng nhận hạng trung bình." % k)
        if ties:
            self.step(2, "Phát hiện giá trị trùng (t = số giá trị bằng nhau): " +
                      ";  ".join("%s: %s × %d (t = %d)" % (r, g(v), t, t) for r, v, t in ties))
        else:
            self.step(2, "Phát hiện giá trị trùng: không có ⇒ không cần hiệu chỉnh.")
        self.step(3, "Tổng hạng theo cột: R = %s;  nếu H₀ đúng, mỗi cột ≈ n(k+1)/2 = %s" % (
            ", ".join(g(x) for x in res["R"]), g(exp_R)))
        self.step(4, "Q = 12/(n·k·(k+1)) · ΣR² − 3n(k+1) = 12/(%d·%d·%d) · (%s) − 3·%d·%d = %s" % (
            n, k, k + 1, " + ".join("%s²" % g(x) for x in res["R"]), n, k + 1, f3(res["Q"])))
        if ties:
            tsum = sum(t ** 3 - t for _, _, t in ties)
            self.step(5, "Hiệu chỉnh: C = 1 − Σ(t³ − t) / (n·k·(k² − 1)) = 1 − %s / (%d·%d·%d) = %.4f  ⇒  "
                         "Q hiệu chỉnh = Q / C = %s" % (g(tsum), n, k, k * k - 1, res["C"], f3(res["Q_adj"])))
        else:
            self.step(5, "Hiệu chỉnh: C = 1  ⇒  Q giữ nguyên = %s" % f3(res["Q_adj"]))
        self.step(6, "df = k − 1 = %d;  giá trị tới hạn χ²(df = %d, α = %g) = %s;  p = P(χ² > %s) = %s" % (
            df, df, alpha, f3(crit), f3(res["Q_adj"]), fmt_p(res["p"])))
        hi = max(range(k), key=lambda j: res["R"][j])
        lo = min(range(k), key=lambda j: res["R"][j])
        best = hi if self.pb.get("best") == "max" else lo
        if res["p"] < alpha:
            msg = "Các lựa chọn không như nhau: %s có tổng hạng cao nhất (%s), %s thấp nhất (%s); %s ⇒ %s tốt nhất." % (
                cols[hi], g(res["R"][hi]), cols[lo], g(res["R"][lo]), self.pb.get("hint", ""), cols[best])
        else:
            msg = "Chưa đủ bằng chứng để nói các lựa chọn khác nhau."
        self.conclude(7, "Q", res["Q_adj"], crit, res["p"], alpha, msg)

        ax1, ax2 = self.new_figure()
        x = np.arange(k)
        colors = [ORANGE if (j == best and res["p"] < alpha) else BLUE for j in range(k)]
        ax1.bar(x, res["R"], width=0.6, color=colors, edgecolor="white", lw=2)
        for xi, R in zip(x, res["R"]):
            ax1.text(xi, R + 0.012 * n * k, g(R), ha="center", va="bottom", fontsize=13, fontweight="bold", color=INK)
        ax1.axhline(exp_R, color=INK, ls="--", lw=1.3, label="kỳ vọng nếu H₀ đúng = %s" % g(exp_R))
        ax1.set_ylim(0, max(max(res["R"]), exp_R) * 1.3)
        ax1.set_xticks(x, [wrap(c, 11) for c in cols])
        ax1.legend(loc="upper left")
        ax1.grid(axis="y")
        ax1.set_axisbelow(True)
        ax1.set_title("Tổng hạng R theo lựa chọn", loc="left")
        draw_model(ax2, res["Q_adj"], df, res["p"], alpha, "Q")
        self.finish_figure()


# ---------------------------------------------------------------- Chi-square goodness-of-fit
class GofTab(BaseTab):
    kind = "gof"
    hint = "Mỗi hàng là một nhóm. O = số lần quan sát (số nguyên); p₀ = tỷ lệ theo H₀, nhập 0.2, 20% hoặc 1/6."

    def make_editor(self, parent):
        return GridEditor(parent, fixed_cols=["Quan sát O", "Tỷ lệ H₀ (p₀)"], cell_width=12, label_width=16,
                          new_row="Nhóm")

    def make_tools(self, f):
        self.buttons(f, (("+ Nhóm", self.editor.add_row), ("− Nhóm", self.editor.del_row),
                         ("Chia đều p₀", self.equal_p)))

    def equal_p(self):
        m = len(self.editor.cells)
        for row in self.editor.cells:
            row[1].set("1/%d" % m)

    def load_editor(self, pb):
        self.editor.load("Nhóm", pb["labels"], ["Quan sát O", "Tỷ lệ H₀ (p₀)"],
                         [[o, p] for o, p in zip(pb["observed"], pb["probs"])])

    def read_data(self):
        labels, _, cells = self.editor.get()
        O = [parse_count(row[0], "O của '%s'" % lab) for lab, row in zip(labels, cells)]
        p0 = [parse_value(row[1], "p₀ của '%s'" % lab) for lab, row in zip(labels, cells)]
        s = sum(p0)
        if abs(s - 1) > 0.005:
            raise ValueError("Tổng các tỷ lệ p₀ đang là %.4f, cần bằng 1." % s)
        if min(p0) <= 0 or sum(O) == 0:
            raise ValueError("Tỷ lệ p₀ phải dương và tổng số quan sát phải lớn hơn 0.")
        return labels, O, [p / s for p in p0]

    def show(self, parsed, alpha):
        labels, O, p0 = parsed
        res = ns.chi2_gof_core(O, p0)
        N, m, df, E = sum(O), len(O), res["df"], res["E"]
        crit = ns.chi2_isf(alpha, df)
        top = max(range(m), key=lambda i: res["contrib"][i])

        self.clear_steps()
        self.caption("E = N × p₀ là số lần kỳ vọng nếu H₀ đúng.  Ô cam: nhóm đóng góp nhiều nhất vào χ².")
        body = [[labels[i], str(O[i]), "%.4g" % p0[i], "%.2f" % E[i], "%+.2f" % (O[i] - E[i]),
                 "%.3f" % res["contrib"][i]] for i in range(m)]
        body.append(["Tổng", str(N), "1", "%.2f" % N, "0", f3(res["chi2"])])

        def style(i, j):
            if i == m:
                return {"font": F_BOLD, "bg": HEAD if j == 0 else FOOT}
            if j == 5 and i == top:
                return {"bg": TIE, "font": F_BOLD}
            if j == 3 and E[i] < 5:
                return {"fg": RED, "font": F_BOLD}
        self.table(["Nhóm", "O", "p₀", "E = N·p₀", "O − E", "(O − E)²/E"], body, style)

        self.step(1, "N = ΣO = %d" % N)
        self.step(2, "E = N × p₀ cho từng nhóm, ví dụ E(%s) = %d × %.4g = %.2f" % (labels[0], N, p0[0], E[0]))
        ok = res["E_min"] >= 5
        self.step(3, "Kiểm tra điều kiện: E nhỏ nhất = %.2f %s 5  %s" % (
            res["E_min"], "≥" if ok else "<", "✓" if ok else "⚠ nên gộp nhóm hoặc tăng cỡ mẫu"))
        self.step(4, "χ² = Σ(O − E)²/E = %s = %s" % (" + ".join("%.3f" % c for c in res["contrib"]), f3(res["chi2"])))
        self.step(5, "df = m − 1 = %d;  giá trị tới hạn χ²(df = %d, α = %g) = %s;  p = P(χ² > %s) = %s" % (
            df, df, alpha, f3(crit), f3(res["chi2"]), fmt_p(res["p"])))
        if res["p"] < alpha:
            msg = "Tần số lệch khỏi tỷ lệ H₀; lệch nhiều nhất ở nhóm '%s' (O = %d so với E = %.1f)." % (
                labels[top], O[top], E[top])
        else:
            msg = "Tần số quan sát phù hợp với tỷ lệ H₀ (chưa đủ bằng chứng bác bỏ)."
        self.conclude(6, "χ²", res["chi2"], crit, res["p"], alpha, msg)

        ax1, ax2 = self.new_figure()
        x = np.arange(m)
        ax1.bar(x, O, width=0.6, color=BLUE, edgecolor="white", lw=2, label="quan sát O")
        ax1.hlines(E, x - 0.42, x + 0.42, color=INK, lw=2.2, label="kỳ vọng E")
        for xi, o, e in zip(x, O, E):
            ax1.text(xi, max(o, e) * 1.03, "%d / %s" % (o, g(round(e, 1))), ha="center", va="bottom", fontsize=11.5)
        ax1.set_ylim(0, max(max(O), max(E)) * 1.35)
        ax1.set_xticks(x, [wrap(s, 6 if m >= 4 else 10) for s in labels])
        ax1.legend(loc="upper left", ncol=2)
        ax1.grid(axis="y")
        ax1.set_axisbelow(True)
        ax1.set_title("Quan sát O so với kỳ vọng E", loc="left")
        draw_model(ax2, res["chi2"], df, res["p"], alpha, "χ²")
        self.finish_figure()


# ---------------------------------------------------------------- Chi-square independence
class IndepTab(BaseTab):
    kind = "indep"
    hint = "Bảng chéo: hàng = các mức của biến 1, cột = các mức của biến 2; mỗi ô là số đếm (số nguyên)."

    def make_editor(self, parent):
        return GridEditor(parent, cell_width=10, label_width=14, new_row="Hàng", new_col="Cột")

    def make_tools(self, f):
        e = self.editor
        self.buttons(f, (("+ Hàng", e.add_row), ("− Hàng", e.del_row), ("+ Cột", e.add_col), ("− Cột", e.del_col)))

    def load_editor(self, pb):
        self.editor.load(pb["corner"], pb["rows"], pb["cols"], pb["table"])

    def read_data(self):
        rows, cols, cells = self.editor.get()
        t = [[parse_count(c, "(%s, %s)" % (r, cols[j])) for j, c in enumerate(row)] for r, row in zip(rows, cells)]
        if any(sum(row) == 0 for row in t) or any(sum(col) == 0 for col in zip(*t)):
            raise ValueError("Có hàng hoặc cột tổng bằng 0.")
        return rows, cols, t

    def show(self, parsed, alpha):
        rows, cols, t = parsed
        res = ns.chi2_independence_core(t)
        r, c, df, E = len(t), len(t[0]), res["df"], res["E"]
        Rs, Cs = [sum(row) for row in t], [sum(col) for col in zip(*t)]
        N = sum(Rs)
        crit = ns.chi2_isf(alpha, df)
        resid = [[(t[i][j] - E[i][j]) / math.sqrt(E[i][j]) for j in range(c)] for i in range(r)]

        self.clear_steps()
        self.caption("Mỗi ô: O (E), với E = tổng hàng × tổng cột ÷ N.  Nền đỏ: O lớn hơn E; nền xanh: O nhỏ hơn E "
                     "(đậm khi |O − E|/√E > 2).")
        body = [[rows[i]] + ["%d  (%.1f)" % (t[i][j], E[i][j]) for j in range(c)] + [str(Rs[i])] for i in range(r)]
        body.append(["Tổng"] + [str(x) for x in Cs] + [str(N)])

        def style(i, j):
            if i == r or j == c + 1:
                return {"font": F_BOLD, "bg": HEAD if j == 0 else FOOT}
            if j:
                z = resid[i][j - 1]
                if abs(z) > 2:
                    return {"bg": UP2 if z > 0 else DOWN2, "font": F_BOLD}
                if abs(z) > 1:
                    return {"bg": UP if z > 0 else DOWN}
        self.table([self.editor.corner.get()] + cols + ["Tổng"], body, style)

        self.step(1, "Tổng hàng: %s;  tổng cột: %s;  N = %d" % (", ".join(map(str, Rs)), ", ".join(map(str, Cs)), N))
        self.step(2, "E = tổng hàng × tổng cột ÷ N, ví dụ E(%s, %s) = %d × %d ÷ %d = %.2f" % (
            rows[0], cols[0], Rs[0], Cs[0], N, E[0][0]))
        ok = res["E_min"] >= 5
        self.step(3, "Kiểm tra điều kiện: E nhỏ nhất = %.2f %s 5  %s" % (
            res["E_min"], "≥" if ok else "<", "✓" if ok else "⚠ nên gộp hàng / cột hoặc dùng kiểm định chính xác"))
        contrib = [(t[i][j] - E[i][j]) ** 2 / E[i][j] for i in range(r) for j in range(c)]
        terms = " + ".join("%.3f" % v for v in contrib) if len(contrib) <= 9 else \
            " + ".join("%.3f" % v for v in contrib[:6]) + " + … (%d ô)" % len(contrib)
        self.step(4, "χ² = Σ(O − E)²/E trên %d ô = %s = %s" % (r * c, terms, f3(res["chi2"])))
        self.step(5, "df = (r − 1)(c − 1) = (%d − 1)(%d − 1) = %d;  giá trị tới hạn χ²(df = %d, α = %g) = %s;  "
                     "p = P(χ² > %s) = %s" % (r, c, df, df, alpha, f3(crit), f3(res["chi2"]), fmt_p(res["p"])))
        V = math.sqrt(res["chi2"] / (N * (min(r, c) - 1)))
        i0, j0 = max(((i, j) for i in range(r) for j in range(c)), key=lambda ij: abs(resid[ij[0]][ij[1]]))
        if res["p"] < alpha:
            msg = "Hai biến có liên quan; ô lệch nhiều nhất: (%s, %s) với O = %d so với E = %.1f.  Cramér's V = %.3f" % (
                rows[i0], cols[j0], t[i0][j0], E[i0][j0], V)
        else:
            msg = "Chưa đủ bằng chứng hai biến có liên quan.  Cramér's V = %.3f" % V
        self.conclude(6, "χ²", res["chi2"], crit, res["p"], alpha, msg)

        ax1, ax2 = self.new_figure()
        R = np.array(resid)
        lim = max(3.0, float(np.abs(R).max()))
        ax1.imshow(R, cmap=DIV, vmin=-lim, vmax=lim, aspect="auto")
        for i in range(r):
            for j in range(c):
                strong = abs(R[i, j]) > 0.55 * lim
                ax1.text(j, i - 0.12, "%d" % t[i][j], ha="center", va="center", fontsize=14, fontweight="bold",
                         color="white" if strong else INK)
                ax1.text(j, i + 0.24, "E = %.1f" % E[i][j], ha="center", va="center", fontsize=10.5,
                         color="white" if strong else MUTED)
        ax1.set_xticks(range(c), [wrap(x, 10) for x in cols])
        ax1.set_yticks(range(r), [wrap(x, 12) for x in rows])
        ax1.tick_params(length=0)
        for sp in ax1.spines.values():
            sp.set_visible(False)
        ax1.set_title("O và E: đỏ = nhiều hơn kỳ vọng", loc="left")
        draw_model(ax2, res["chi2"], df, res["p"], alpha, "χ²")
        self.finish_figure()


# ---------------------------------------------------------------- cua so chinh
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Kiểm định phi tham số · Friedman & Chi-square")
        self.configure(bg=BG)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry("%dx%d+10+10" % (min(1820, sw - 40), min(1020, sh - 80)))
        self.minsize(900, 600)
        self._style()
        head = tk.Frame(self, bg=NAVY)
        head.pack(fill="x")
        tk.Label(head, text="KIỂM ĐỊNH PHI THAM SỐ  ·  Friedman & Chi-square", font=F_HEAD, fg="white",
                 bg=NAVY).pack(side="left", padx=18, pady=10)
        tk.Frame(self, bg=RED, height=3).pack(fill="x")
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=8, pady=8)
        self.tabs = [FriedmanTab(self.nb), GofTab(self.nb), IndepTab(self.nb)]
        for tab, txt in zip(self.tabs, ("①  Friedman", "②  Chi-square goodness-of-fit", "③  Chi-square independence")):
            self.nb.add(tab, text="  %s  " % txt)
        self.nb.bind("<<NotebookTabChanged>>", lambda e: self.after(60, self.current().refresh_figure))
        self.bind("<Configure>", lambda e: self.after_idle(self.current().refresh_figure) if e.widget is self else None)
        self.unbind_class("TCombobox", "<MouseWheel>")       # cuon chuot khong doi bai toan ngoai y muon
        self.bind_all("<MouseWheel>", self._wheel)
        self.bind_all("<Shift-MouseWheel>", lambda e: self._wheel(e, horizontal=True))

    def current(self):
        return self.tabs[self.nb.index(self.nb.select())]

    def _wheel(self, e, horizontal=False):
        try:
            w = self.winfo_containing(e.x_root, e.y_root)
            if w is not None and w.winfo_class() == "Listbox":
                return
        except (KeyError, tk.TclError):
            return
        canvas = self.tabs[self.nb.index(self.nb.select())].scroll.canvas
        n = -2 if e.delta > 0 else 2
        (canvas.xview_scroll if horizontal else canvas.yview_scroll)(n, "units")

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", font=F_BASE, background=BG)
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", font=(UI + " Semibold", 14), padding=(18, 8), background="#DCE3EE", foreground=INK)
        s.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", NAVY)])
        s.configure("TButton", font=F_BASE, padding=(12, 6))
        s.configure("Accent.TButton", font=F_BOLD, background=NAVY, foreground="white", padding=(16, 6))
        s.map("Accent.TButton", background=[("active", BLUE)])
        self.option_add("*TCombobox*Listbox.font", F_BASE)


def grab_window(app, path):
    """Chup NOI DUNG cua so bang PrintWindow (Windows): khong dinh cua so khac dang che len."""
    import ctypes
    from ctypes import wintypes
    from PIL import Image
    user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
    H = ctypes.c_void_p
    user32.GetWindowDC.restype = gdi32.CreateCompatibleDC.restype = H
    gdi32.CreateCompatibleBitmap.restype = gdi32.SelectObject.restype = H
    user32.GetWindowDC.argtypes = [H]
    user32.GetWindowRect.argtypes = [H, ctypes.POINTER(wintypes.RECT)]
    user32.PrintWindow.argtypes = [H, H, wintypes.UINT]
    user32.ReleaseDC.argtypes = [H, H]
    gdi32.CreateCompatibleDC.argtypes = [H]
    gdi32.CreateCompatibleBitmap.argtypes = [H, ctypes.c_int, ctypes.c_int]
    gdi32.SelectObject.argtypes = [H, H]
    gdi32.GetDIBits.argtypes = [H, H, wintypes.UINT, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
    gdi32.DeleteObject.argtypes = gdi32.DeleteDC.argtypes = [H]
    hwnd = int(app.wm_frame(), 16)
    rc = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rc))
    w, h = rc.right - rc.left, rc.bottom - rc.top
    wdc = user32.GetWindowDC(hwnd)
    mdc = gdi32.CreateCompatibleDC(wdc)
    bmp = gdi32.CreateCompatibleBitmap(wdc, w, h)
    gdi32.SelectObject(mdc, bmp)
    user32.PrintWindow(hwnd, mdc, 2)                 # 2 = PW_RENDERFULLCONTENT
    hdr = (ctypes.c_uint32 * 10)(40, w, (-h) & 0xFFFFFFFF, 1 | (32 << 16), 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mdc, bmp, 0, h, buf, hdr, 0)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mdc)
    user32.ReleaseDC(hwnd, wdc)
    img = Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1)
    x0, y0 = app.winfo_rootx() - rc.left, app.winfo_rooty() - rc.top
    img.crop((x0, y0, x0 + app.winfo_width(), y0 + app.winfo_height())).save(path)


def take_screenshots(app, out_dir, plan=((0, 1), (0, 2), (1, 1), (1, 2), (2, 1), (2, 2))):
    """Chay lan luot (tab, bai toan) va chup cua so."""
    os.makedirs(out_dir, exist_ok=True)

    def step(i=0):
        if i == len(plan):
            app.destroy()
            return
        ti, pi = plan[i]
        tab = app.tabs[ti]
        app.nb.select(ti)
        tab.choice.current(pi)
        tab.load(pi)
        tab.run()
        app.update()

        def grab():
            app.update()
            name = "gui_%d_%s" % (ti + 1, tab.problems[pi]["id"])
            tab.scroll.canvas.yview_moveto(0)
            app.update()
            grab_window(app, os.path.join(out_dir, name + "_top.png"))
            tab.scroll.canvas.yview_moveto(1)
            app.update()
            grab_window(app, os.path.join(out_dir, name + "_bottom.png"))
            tab.scroll.canvas.yview_moveto(0)
            print("saved", name)
            step(i + 1)
        app.after(1500, grab)
    app.after(800, step)


if __name__ == "__main__":
    try:                                              # anh net tren man hinh DPI cao (Windows)
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    app = App()
    if len(sys.argv) > 2 and sys.argv[1] == "--screenshot":
        if len(sys.argv) > 3:
            app.geometry(sys.argv[3])
        take_screenshots(app, sys.argv[2])
    app.mainloop()
