"""Mo hinh tai chinh de xuat v2.2 (leader). Don vi VND. Chay: python -I v22.py"""
R = 0.12
DF = [1/(1+R)**t for t in range(4)]
RAMP = (0, .20, .50, .80)           # Phu luc B: nam 1/2/3
HOURS_SAVED = 6*52*0.5              # 156 gio/cua hang/nam (6 gio/tuan, giam 50%)
FTE_H = 1760

SCEN = {
    # CASA: ty le chuyen dong tien ve VPBank x so du tang them (rong) x spread
    # ACQ : ty le dung VietQR dong/TK ao x GMV ngoai san/thang x 12 x bien rong
    "Thap":   dict(cc=.20, ca=15e6, sp=.030, ac=.10, gmv=20e6, mg=.0008, var=350e3, capex0=3.0e9, capex1=1.0e9, f0=1.0e9, f1=180e3, rec=.0005),
    "Co so":  dict(cc=.50, ca=35e6, sp=.035, ac=.20, gmv=30e6, mg=.0010, var=300e3, capex0=2.5e9, capex1=0.8e9, f0=0.8e9, f1=150e3, rec=.001),
    "Cao":    dict(cc=.65, ca=50e6, sp=.035, ac=.30, gmv=40e6, mg=.0012, var=250e3, capex0=2.0e9, capex1=0.6e9, f0=0.7e9, f1=120e3, rec=.002),
}
REV_MONTH = 150e6   # doanh thu thang cua hang (BRD: 150-300 trieu) - dung cho tien thu hoi
# Phi theo luong dung (gop y mentor 17/12): mien phi den 300 don doi soat/thang; vuot muc tinh PR dong/don
# Phi co dieu kien: mien cho cua hang da chuyen dong tien ve VPBank (cc); q = ty le vuot han muc; bo = don tinh phi/thang
FEE = {"Thap": dict(q=.6, bo=100), "Co so": dict(q=.8, bo=200), "Cao": dict(q=.9, bo=400)}
FEE_ADOPT = 0.9   # phi lam giam 10% so cua hang hoat dong
PR = 200
for _k in SCEN: SCEN[_k].update(FEE[_k])
FEE_ON = [False]

def fee_ps(p):
    return (1-p["cc"])*p["q"]*p["bo"]*PR*12 if FEE_ON[0] else 0.0

def ben_ps(p):
    return p["cc"]*p["ca"]*p["sp"] + p["ac"]*p["gmv"]*12*p["mg"] + fee_ps(p)

def run(N, p, extra=0.0, stop_after_y1=False):
    b_ps = ben_ps(p) + extra
    shops = [N*r*(FEE_ADOPT if FEE_ON[0] else 1) for r in RAMP]
    rows = []
    for t in range(4):
        n = shops[t] if not (stop_after_y1 and t >= 2) else 0
        capex = p["capex0"] if t == 0 else (p["capex1"] if (t == 1 and not stop_after_y1) else 0)
        fixed = 0 if (t == 0 or n == 0) else p["f0"] + p["f1"]*n
        ben = n*b_ps
        cost = capex + fixed + n*p["var"]
        rows.append((n, ben, capex, fixed, n*p["var"], ben-cost))
    cf = [r[5] for r in rows]
    npv = sum(c*d for c, d in zip(cf, DF))
    B = sum(r[1] for r in rows); C = sum(r[2]+r[3]+r[4] for r in rows)
    sy = sum(r[0] for r in rows)
    return dict(rows=rows, npv=npv, B=B, C=C, roi=(B-C)/C, b_ps=b_ps, cm=b_ps-p["var"], sy=sy,
                fte=sy*HOURS_SAVED/FTE_H, rec=sy*REV_MONTH*12*p["rec"])

def breakeven_N(p, lo=500, hi=200000):
    if run(hi, p)["npv"] < 0: return None
    for _ in range(60):
        m = (lo+hi)/2
        if run(m, p)["npv"] < 0: lo = m
        else: hi = m
    return hi

def breakeven_benefit(N, p):
    # loi ich/shop/nam can co de NPV = 0 (giu chi phi)
    shops = [N*r*(FEE_ADOPT if FEE_ON[0] else 1) for r in RAMP]
    pv_sy = sum(s*d for s, d in zip(shops, DF))
    return ben_ps(p) - run(N, p)["npv"]/pv_sy

def forward_gate(N, p):
    # Tai cuoi nam 1 (t=1): pilot da chi (sunk). Bien dong gop toi thieu de NPV tuong lai (Y2-Y3 + capex1) >= 0
    n2, n3 = N*RAMP[2], N*RAMP[3]
    rhs = p["capex1"] + (p["f0"]+p["f1"]*n2)/1.12 + (p["f0"]+p["f1"]*n3)/1.12**2
    cm_min = rhs/(n2/1.12 + n3/1.12**2)
    return cm_min, cm_min + p["var"]

def fmt(x): return f"{x/1e9:+.2f}"

if __name__ == "__main__":
    for fee in (False, True):
        FEE_ON[0] = fee
        print(f"\n######## {'GIA THUYET PHI CO DIEU KIEN (mien khi chuyen dong tien ve VPBank; -10% cua hang)' if fee else 'DONG CHINH: KHONG THU PHI'} ########")
        for N in (10000, 2500):
            print(f"\n== Tep muc tieu N = {N:,} (Phu luc B 20/50/80) ==")
            for k, p in SCEN.items():
                r = run(N, p)
                cf = " ".join(fmt(x[5]) for x in r["rows"])
                print(f"{k:<6} loi ich/shop={r['b_ps']:>9,.0f} (phi {fee_ps(p):>7,.0f}) CM={r['cm']:>9,.0f} | B={r['B']/1e9:5.2f} C={r['C']/1e9:5.2f} "
                      f"ROI={r['roi']:+7.1%} NPV={fmt(r['npv'])} | CF[{cf}] | FTE={r['fte']:.0f} thu_hoi={r['rec']/1e9:.1f} ty")
            p = SCEN["Co so"]
            cm_min, b_min = forward_gate(N, p)
            print(f"  Hoa von ca du an: loi ich/shop >= {breakeven_benefit(N, p):,.0f}")
            print(f"  Cong cuoi nam 1 (nhin ve truoc, thi diem da chi): loi ich tang them/shop >= {b_min:,.0f} (CM >= {cm_min:,.0f})")
            print(f"  Dung o cong: Thap {fmt(run(N, SCEN['Thap'], stop_after_y1=True)['npv'])}; Co so {fmt(run(N, p, stop_after_y1=True)['npv'])}")
        print("  Tep hoa von:", {k: (f"{breakeven_N(p):,.0f}" if breakeven_N(p) else "khong") for k, p in SCEN.items()})
    FEE_ON[0] = False
    p = SCEN["Co so"]
    print("\n== Do nhay Co so, N=10.000, khong phi ==")
    for lbl, q in [("Spread 2,5%", dict(sp=.025)), ("Ty le chuyen CASA 40%", dict(cc=.40)), ("So du tang them 25 trieu", dict(ca=25e6)),
                   ("CapEx thi diem 3,2 ty", dict(capex0=3.2e9)), ("Bien phi 200k", dict(var=200e3))]:
        print(f"  {lbl:<28} NPV={fmt(run(10000, dict(p, **q))['npv'])}")
    print("\n== Vi sao 7 ty (ty dong) ==")
    print("  Phuong an nhung (chon): thi diem 2,5 + mo rong 0,8 = 3,3")
    lo = 27*115e6 + 1.0e9 + 0.4e9 + 0.4e9 + 0.15e9; hi = 27*170e6 + 1.5e9 + 0.6e9 + 0.8e9 + 0.3e9
    print(f"  Phuong an doc lap, thue ngoai (loai): {lo/1e9:.1f} - {hi/1e9:.1f} (27 MM x 115-170 trieu + ha tang/bao mat rieng + kiem thu, phap ly + ket noi + trien khai)")
