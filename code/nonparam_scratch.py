"""
nonparam_scratch.py -- Friedman test & Chi-square tests, viet TU DAU (from scratch).

Quy dinh de bai: KHONG dung ham kiem dinh co san (scipy.stats.friedmanchisquare,
chi2_contingency, chisquare, ...). Module nay chi import thu vien chuan:
`math`, `random`, `itertools`. Ngay ca ham phan phoi chi2 / F / chuan cung tu cai dat
(ham gamma / beta khong day du, dung chuoi + phan so lien tuc).

Noi dung
    1. Ham dac biet va phan phoi : chi2_sf, f_sf, norm_sf, chi2_isf
    2. Xep hang                   : midranks
    3. Friedman                   : friedman_core (loi), friedman_test, friedman_posthoc
    4. Chi-square                 : chi2_gof_core, chi2_independence_core (loi),
                                    chi2_gof, chi2_contingency, chi2_independence_permutation

Cac doan nam giua "# >>> slide:<ten>" va "# <<< slide" la phan LOI cua tung kiem dinh;
slides/make_figures.py trich NGUYEN VAN cac doan nay vao slide (slides/snippets/*.py).
"""
import functools
import itertools
import math
import random

EPS = 1e-14
TINY = 1e-300


# ======================================================================
# 1. HAM DAC BIET & PHAN PHOI
# ======================================================================
def _gamma_p_series(a, x):
    """P(a, x) bang chuoi, dung khi x < a + 1."""
    term = total = 1.0 / a
    ap = a
    for _ in range(10000):
        ap += 1.0
        term *= x / ap
        total += term
        if abs(term) < abs(total) * EPS:
            break
    return total * math.exp(-x + a * math.log(x) - math.lgamma(a))


def _gamma_q_cfrac(a, x):
    """Q(a, x) = 1 - P(a, x) bang phan so lien tuc (Lentz), dung khi x >= a + 1."""
    b = x + 1.0 - a
    c = 1.0 / TINY
    d = 1.0 / b
    h = d
    for i in range(1, 10000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        d = TINY if abs(d) < TINY else d
        c = b + an / c
        c = TINY if abs(c) < TINY else c
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def gamma_q(a, x):
    """Ham gamma khong day du chinh quy hoa Q(a, x) = 1 - P(a, x)."""
    if x <= 0:
        return 1.0
    if x < a + 1.0:                       # x nho: tinh P(a, x) bang chuoi
        return 1.0 - _gamma_p_series(a, x)
    return _gamma_q_cfrac(a, x)           # x lon: phan so lien tuc (Lentz)


# >>> slide:pvalue
def chi2_sf(x, df):
    """p-value = P(chi2_df > x) = Q(df/2, x/2)."""
    # Q(a, x): hàm gamma không đầy đủ, tự cài đặt ở trên
    return gamma_q(df / 2.0, x / 2.0)
# <<< slide


def _beta_cfrac(a, b, x):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    d = TINY if abs(d) < TINY else d
    d = 1.0 / d
    h = d
    for m in range(1, 10000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = TINY if abs(d) < TINY else d
        c = 1.0 + aa / c
        c = TINY if abs(c) < TINY else c
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = TINY if abs(d) < TINY else d
        c = 1.0 + aa / c
        c = TINY if abs(c) < TINY else c
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def beta_inc(a, b, x):
    """Ham beta bat day du chinh quy I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    ln_front = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                + a * math.log(x) + b * math.log(1.0 - x))
    front = math.exp(ln_front)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _beta_cfrac(a, b, x) / a
    return 1.0 - front * _beta_cfrac(b, a, 1.0 - x) / b


def f_sf(x, d1, d2):
    """P(F_{d1,d2} > x)."""
    if x <= 0:
        return 1.0
    return beta_inc(d2 / 2.0, d1 / 2.0, d2 / (d2 + d1 * x))


def norm_sf(z):
    """P(Z > z), Z ~ N(0,1)."""
    return 0.5 * math.erfc(z / math.sqrt(2.0))


@functools.lru_cache(maxsize=None)
def chi2_isf(p, df):
    """Gia tri toi han: x sao cho P(chi2_df > x) = p (chia doi)."""
    lo, hi = 0.0, 1.0
    while chi2_sf(hi, df) > p:
        hi *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if chi2_sf(mid, df) > p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ======================================================================
# 2-3. XEP HANG (midranks) & KIEM DINH FRIEDMAN
# ======================================================================
# >>> slide:rank
def midranks(values):
    """Hạng tăng dần; giá trị trùng -> hạng TB."""
    s = sorted(values)
    ranks = []
    for v in values:
        t = s.count(v)            # số giá trị bằng v
        first = s.index(v) + 1    # hạng nhỏ nhất của v
        ranks.append(first + (t - 1) / 2)
    # phát hiện giá trị trùng: nhóm có t > 1
    ties = [s.count(v) for v in set(values)
            if s.count(v) > 1]
    return ranks, ties
# <<< slide


# >>> slide:friedman
def friedman_core(data):     # n hàng (khối) x k cột
    n, k = len(data), len(data[0])
    ranks, tie_sum = [], 0
    for row in data:         # B2: xếp hạng trong hàng
        r, ties = midranks(row)
        ranks.append(r)
        # cộng dồn (t^3 - t) của mọi nhóm trùng
        tie_sum += sum(t**3 - t for t in ties)
    R = [sum(r[j] for r in ranks)
         for j in range(k)]  # B3: tổng hạng cột
    Q = (12 / (n * k * (k + 1)) * sum(x*x for x in R)
         - 3 * n * (k + 1))  # B4: thống kê Q
    # B5: hiệu chỉnh khi có giá trị trùng
    C = 1 - tie_sum / (n * k * (k * k - 1))
    Q_adj = Q / C if C > 0 else 0.0
    df = k - 1               # B6: p-value từ chi2(k-1)
    p = chi2_sf(Q_adj, df)
    return {"ranks": ranks, "R": R, "Q": Q, "C": C,
            "Q_adj": Q_adj, "df": df, "p": p}
# <<< slide


def friedman_test(data, permutations=20000, exact_limit=400000, seed=0):
    """Kiem dinh Friedman day du: phan loi (friedman_core) + cac dai luong bo sung.

    data: n hang (khoi) x k cot (dieu kien). Moi o la mot quan sat.
    Tra ve dict gom: Q (chua hieu chinh ties), C, Q_adj, df, p_chi2,
    F_ID (Iman-Davenport), p_F, W (Kendall), p_perm (chinh xac hoac Monte Carlo)...
    """
    n, k = len(data), len(data[0])
    if k < 2 or any(len(r) != k for r in data):
        raise ValueError("Can bang n x k voi k >= 2 (khoi day du)")

    core = friedman_core(data)
    rank_rows, col = core["ranks"], core["R"]
    Q, C, Q_adj, df, p_chi2 = core["Q"], core["C"], core["Q_adj"], core["df"], core["p"]

    # Dang cua Conover: T1 = (k-1) * sum (Rj - n(k+1)/2)^2 / (A1 - C1)  (== Q_adj)
    A1 = sum(v * v for r in rank_rows for v in r)
    C1 = n * k * (k + 1) ** 2 / 4.0
    T1 = (k - 1) * sum((c - n * (k + 1) / 2.0) ** 2 for c in col) / (A1 - C1) if A1 > C1 else 0.0

    # Iman-Davenport: F = (n-1) Q / (n(k-1) - Q) ~ F(k-1, (k-1)(n-1))
    denom = n * (k - 1) - Q_adj
    F_ID = (n - 1) * Q_adj / denom if denom > 0 else float("inf")
    p_F = f_sf(F_ID, df, (k - 1) * (n - 1)) if denom > 0 else 0.0

    # Kendall's W
    W = Q_adj / (n * (k - 1))

    # p-value hoan vi: xao tron hang trong tung hang (dung phan phoi dieu kien)
    p_perm, perm_mode = _friedman_perm_p(rank_rows, n, k, Q, permutations, exact_limit, seed)

    return {
        "n": n, "k": k, "rank_rows": rank_rows, "R": col,
        "mean_ranks": [c / n for c in col],
        "Q": Q, "C": C, "Q_adj": Q_adj, "T1_conover": T1,
        "df": df, "p_chi2": p_chi2, "crit_05": chi2_isf(0.05, df),
        "F_ID": F_ID, "df_F": (df, (k - 1) * (n - 1)), "p_F": p_F,
        "W": W, "p_perm": p_perm, "perm_mode": perm_mode,
    }


def _friedman_perm_p(rank_rows, n, k, Q_obs, B, exact_limit, seed):
    tol = 1e-9
    base = [sorted(r) for r in rank_rows]            # chi hoan vi cac hang (giu nguyen ties)
    total = math.factorial(k) ** n
    if total <= exact_limit:                         # liet ke toan bo (k!)^n khong gian
        perms_per_row = [sorted(set(itertools.permutations(b))) for b in base]
        cnt = tot = 0
        # moi hoan vi duy nhat co trong so = so cach sinh ra no (de dung khi co ties)
        weights = []
        for b, ps in zip(base, perms_per_row):
            w = math.factorial(k) // len(ps)
            weights.append(w)
        for combo in itertools.product(*perms_per_row):
            col = [sum(r[j] for r in combo) for j in range(k)]
            q = 12.0 / (n * k * (k + 1)) * sum(c * c for c in col) - 3.0 * n * (k + 1)
            w = 1
            for x in weights:
                w *= x
            tot += w
            if q >= Q_obs - tol:
                cnt += w
        return cnt / tot, "exact (%d hoan vi)" % total
    rng = random.Random(seed)
    cnt = 0
    for _ in range(B):
        rows = []
        for b in base:
            r = b[:]
            rng.shuffle(r)
            rows.append(r)
        col = [sum(r[j] for r in rows) for j in range(k)]
        q = 12.0 / (n * k * (k + 1)) * sum(c * c for c in col) - 3.0 * n * (k + 1)
        if q >= Q_obs - tol:
            cnt += 1
    return (cnt + 1) / (B + 1), "Monte Carlo (B=%d)" % B


# Bang q_alpha (alpha = 0.05) cho Nemenyi, k = 2..10 (Demsar 2006, Table 5a)
Q_NEMENYI_05 = {2: 1.960, 3: 2.343, 4: 2.569, 5: 2.728, 6: 2.850,
                7: 2.949, 8: 3.031, 9: 3.102, 10: 3.164}


def friedman_posthoc(result, alpha=0.05):
    """Hau kiem sau khi bac bo H0: z-test tung cap + Bonferroni / Holm, va CD cua Nemenyi."""
    n, k, rbar = result["n"], result["k"], result["mean_ranks"]
    se = math.sqrt(k * (k + 1) / (6.0 * n))
    pairs = []
    for i, j in itertools.combinations(range(k), 2):
        z = (rbar[i] - rbar[j]) / se
        p = 2.0 * norm_sf(abs(z))
        pairs.append({"i": i, "j": j, "diff": rbar[i] - rbar[j], "z": z, "p": p})
    m = len(pairs)
    for q in pairs:                                   # Bonferroni
        q["p_bonf"] = min(1.0, q["p"] * m)
    order = sorted(range(m), key=lambda t: pairs[t]["p"])   # Holm (bac thang)
    running = 0.0
    for rank, t in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pairs[t]["p"]))
        pairs[t]["p_holm"] = running
    cd = Q_NEMENYI_05[k] * se if k in Q_NEMENYI_05 else float("nan")
    return {"pairs": pairs, "CD_nemenyi": cd, "se": se}


# ======================================================================
# 4. KIEM DINH CHI-SQUARE
# ======================================================================
# >>> slide:gof
def chi2_gof_core(observed, probs, n_est=0):
    """Goodness-of-fit: O có khớp tỷ lệ H0?"""
    N = sum(observed)
    E = [N * p for p in probs]     # B3: E = N x p0
    E_min = min(E)                 # B4: cần E >= 5
    contrib = [(o - e) ** 2 / e
               for o, e in zip(observed, E)]
    chi2 = sum(contrib)            # B5: tổng (O-E)^2/E
    df = len(observed) - 1 - n_est
    p = chi2_sf(chi2, df)          # B6: p-value
    return {"E": E, "E_min": E_min, "chi2": chi2,
            "contrib": contrib, "df": df, "p": p}
# <<< slide


def chi2_gof(observed, probs=None, n_est_params=0, mc_samples=0, seed=0):
    """Goodness-of-fit Pearson: phan loi (chi2_gof_core) + dieu kien, co hieu ung, Monte Carlo.
    probs = ty le ly thuyet H0 (mac dinh: deu); df = m - 1 - r, r = so tham so uoc luong."""
    m, N = len(observed), float(sum(observed))
    probs = probs or [1.0 / m] * m
    if abs(sum(probs) - 1.0) > 1e-9:
        raise ValueError("Tong ty le ly thuyet phai bang 1")
    core = chi2_gof_core(observed, probs, n_est_params)
    expected, contrib, stat, df = core["E"], core["contrib"], core["chi2"], core["df"]
    out = {
        "N": N, "m": m, "expected": expected, "contrib": contrib, "chi2": stat,
        "df": df, "p": core["p"], "crit_05": chi2_isf(0.05, df),
        "cohen_w": math.sqrt(stat / N),
        "min_expected": min(expected),
        "frac_E_lt_5": sum(e < 5 for e in expected) / m,
        "std_resid": [(o - e) / math.sqrt(e) for o, e in zip(observed, expected)],
    }
    out["conditions_ok"] = out["min_expected"] >= 1 and out["frac_E_lt_5"] <= 0.2
    if mc_samples:                                    # p-value Monte Carlo (mau nho)
        rng, cnt = random.Random(seed), 0
        cum = list(itertools.accumulate(probs))
        for _ in range(mc_samples):
            sim = [0] * m
            for _ in range(int(N)):
                sim[min(_bisect(cum, rng.random()), m - 1)] += 1
            s = sum((o - e) ** 2 / e for o, e in zip(sim, expected))
            cnt += s >= stat - 1e-9
        out["p_mc"] = (cnt + 1) / (mc_samples + 1)
    return out


def _bisect(cum, u):
    lo, hi = 0, len(cum)
    while lo < hi:
        mid = (lo + hi) // 2
        if cum[mid] <= u:
            lo = mid + 1
        else:
            hi = mid
    return lo


# >>> slide:indep
def chi2_independence_core(table):
    """Independence: bảng chéo r x c các số đếm."""
    r, c = len(table), len(table[0])
    row = [sum(t) for t in table]      # tổng hàng
    col = [sum(t[j] for t in table)
           for j in range(c)]          # tổng cột
    N = sum(row)
    E = [[row[i] * col[j] / N for j in range(c)]
         for i in range(r)]            # B3: E_ij
    E_min = min(min(e) for e in E)     # B4: cần E >= 5
    # B5: chi2 = tổng (O - E)^2 / E trên mọi ô
    chi2 = sum((table[i][j] - E[i][j]) ** 2 / E[i][j]
               for i in range(r) for j in range(c))
    df = (r - 1) * (c - 1)
    p = chi2_sf(chi2, df)              # B6: p-value
    return {"E": E, "E_min": E_min, "chi2": chi2,
            "df": df, "p": p}
# <<< slide


def chi2_contingency(table, yates=False):
    """Chi-square cho bang r x c (doc lap HOAC dong nhat -- cung cong thuc, khac cach lay mau).
    Phan loi: chi2_independence_core; o day them phan du, Cramer's V, Yates, dieu kien."""
    r, c = len(table), len(table[0])
    core = chi2_independence_core(table)
    E, stat, df = core["E"], core["chi2"], core["df"]
    R = [sum(row) for row in table]
    C = [sum(table[i][j] for i in range(r)) for j in range(c)]
    N = float(sum(R))
    use_yates = yates and r == 2 and c == 2
    if use_yates:                                     # hieu chinh lien tuc Yates (chi bang 2x2)
        stat = sum(max(abs(table[i][j] - E[i][j]) - 0.5, 0.0) ** 2 / E[i][j]
                   for i in range(r) for j in range(c))
    pearson = [[(table[i][j] - E[i][j]) / math.sqrt(E[i][j]) for j in range(c)] for i in range(r)]
    adjusted = [[(table[i][j] - E[i][j]) /
                 math.sqrt(E[i][j] * (1 - R[i] / N) * (1 - C[j] / N)) for j in range(c)]
                for i in range(r)]
    flat = [e for row in E for e in row]
    q = min(r, c) - 1
    return {
        "N": N, "r": r, "c": c, "row_sums": R, "col_sums": C, "expected": E,
        "chi2": stat, "df": df, "p": chi2_sf(stat, df) if use_yates else core["p"],
        "crit_05": chi2_isf(0.05, df), "pearson_resid": pearson, "adj_resid": adjusted,
        "phi_or_w": math.sqrt(stat / N),
        "cramers_v": math.sqrt(stat / (N * q)) if q > 0 else float("nan"),
        "min_expected": min(flat), "frac_E_lt_5": sum(e < 5 for e in flat) / len(flat),
        "conditions_ok": min(flat) >= 1 and sum(e < 5 for e in flat) / len(flat) <= 0.2,
        "yates": use_yates,
    }


def chi2_independence_permutation(table, B=10000, seed=0):
    """p-value hoan vi cho bang r x c (khi E nho): xao tron nhan cot, giu nguyen tong dong & cot."""
    r, c = len(table), len(table[0])
    rows = [i for i in range(r) for j in range(c) for _ in range(table[i][j])]
    cols = [j for i in range(r) for j in range(c) for _ in range(table[i][j])]
    obs = chi2_contingency(table)["chi2"]
    rng, cnt = random.Random(seed), 0
    for _ in range(B):
        rng.shuffle(cols)
        t = [[0] * c for _ in range(r)]
        for a, b in zip(rows, cols):
            t[a][b] += 1
        # tinh nhanh thong ke, tong dong/cot co dinh
        R = [sum(x) for x in t]
        C = [sum(t[i][j] for i in range(r)) for j in range(c)]
        N = len(rows)
        s = sum((t[i][j] - R[i] * C[j] / N) ** 2 / (R[i] * C[j] / N)
                for i in range(r) for j in range(c) if R[i] * C[j] > 0)
        cnt += s >= obs - 1e-9
    return (cnt + 1) / (B + 1)


def poisson_probs(lam, upto):
    """P(X=0..upto-1) va P(X>=upto) cua Poisson(lam) -> dung cho vi du GOF co uoc luong tham so."""
    p = [math.exp(-lam + x * math.log(lam) - math.lgamma(x + 1)) for x in range(upto)]
    p.append(1.0 - sum(p))
    return p
