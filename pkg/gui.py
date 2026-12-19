"""Tkinter GUI for the blood bank planner. Uses dp_core.solve()."""
from dp_core import solve, INF


# --------------------------------------------------------------------------
# GUI
# --------------------------------------------------------------------------
def run_gui():
    import tkinter as tk
    from tkinter import ttk, messagebox

    root = tk.Tk()
    root.title("Blood Bank Inventory Planner (Dynamic Programming)")
    root.geometry("1050x720")

    form = ttk.Frame(root, padding=8)
    form.pack(fill="x")
    fields = {}
    spec = [("Daily demand (comma separated)", "demand", "2,2,3,8,9,2", 34),
            ("Order cost/unit", "order", "5", 6),
            ("Fixed order cost", "fixed", "2", 6),
            ("Waste cost/unit", "waste", "8", 6),
            ("Shortage cost/unit", "shortage", "20", 6),
            ("Holding cost/unit", "hold", "1", 6),
            ("Max stock", "max_stock", "10", 6),
            ("Max order", "max_order", "10", 6),
            ("Initial stock", "s0", "0", 6)]
    for i, (label, key, default, w) in enumerate(spec):
        r, c = divmod(i, 5) if i else (0, 0)
        if i == 0:
            ttk.Label(form, text=label).grid(row=0, column=0, sticky="w")
            e = ttk.Entry(form, width=w)
            e.grid(row=0, column=1, columnspan=4, sticky="we", padx=4)
        else:
            j = i - 1
            r, c = 1 + j // 4, (j % 4) * 2
            ttk.Label(form, text=label).grid(row=r, column=c, sticky="w")
            e = ttk.Entry(form, width=w)
            e.grid(row=r, column=c + 1, padx=4, pady=2)
        e.insert(0, default)
        fields[key] = e

    presets = {"Steady": "3,3,3,3,3", "Weekend spike": "2,2,3,8,9,2",
               "Random-like": "4,1,6,2,5,0,3", "Zero demand": "0,0,0,0"}

    def load_preset(ev=None):
        fields["demand"].delete(0, "end")
        fields["demand"].insert(0, presets[preset.get()])

    preset = ttk.Combobox(form, values=list(presets), state="readonly", width=16)
    preset.set("Weekend spike")
    preset.grid(row=0, column=5, padx=4)
    preset.bind("<<ComboboxSelected>>", load_preset)

    out = ttk.Frame(root, padding=8)
    out.pack(fill="both", expand=True)
    total_var = tk.StringVar()
    ttk.Label(out, textvariable=total_var,
              font=("Arial", 12, "bold")).pack(anchor="w")

    ttk.Label(out, text="Optimal plan (backtracking result)").pack(anchor="w")
    cols = ("day", "demand", "carry_in", "order", "waste",
            "shortage", "carry_out", "day_cost")
    plan_tv = ttk.Treeview(out, columns=cols, show="headings", height=7)
    for c in cols:
        plan_tv.heading(c, text=c)
        plan_tv.column(c, width=90, anchor="center")
    plan_tv.pack(fill="x")

    ttk.Label(out, text="DP table cost[day][stock]   ( [x] = cell on the "
                        "optimal path )").pack(anchor="w", pady=(8, 0))
    dp_frame = ttk.Frame(out)
    dp_frame.pack(fill="both", expand=True)
    state = {"dp": None}

    canvas = tk.Canvas(out, height=170, bg="white")
    canvas.pack(fill="x", pady=6)

    def draw_chart(plan):
        canvas.delete("all")
        w = canvas.winfo_width() or 900
        n = len(plan)
        mx = max([r["demand"] for r in plan] + [r["order"] for r in plan] + [1])
        bw = max(8, (w - 60) // (n * 3))
        for i, r in enumerate(plan):
            x = 40 + i * bw * 3
            for k, (val, col) in enumerate(((r["demand"], "#d9534f"),
                                            (r["order"], "#337ab7"))):
                h = val / mx * 120
                canvas.create_rectangle(x + k * bw, 150 - h,
                                        x + (k + 1) * bw, 150, fill=col)
                canvas.create_text(x + k * bw + bw / 2, 143 - h, text=str(val),
                                   font=("Arial", 8))
            canvas.create_text(x + bw, 160, text=f"D{r['day']}")
        canvas.create_rectangle(w - 150, 8, w - 138, 20, fill="#d9534f")
        canvas.create_text(w - 90, 14, text="Demand")
        canvas.create_rectangle(w - 150, 26, w - 138, 38, fill="#337ab7")
        canvas.create_text(w - 98, 32, text="Order")

    def run():
        try:
            demand = [int(x) for x in fields["demand"].get().split(",")
                      if x.strip() != ""]
            p = {k: float(fields[k].get())
                 for k in ("order", "fixed", "waste", "shortage", "hold")}
            ms, mo, s0 = (int(fields[k].get())
                          for k in ("max_stock", "max_order", "s0"))
            table, policy, plan, total = solve(demand, p, ms, mo, s0)
        except ValueError as e:
            messagebox.showerror("Input error", str(e))
            return
        total_var.set(f"Minimum total cost = {total:.2f}")
        plan_tv.delete(*plan_tv.get_children())
        for r in plan:
            plan_tv.insert("", "end", values=[
                r[c] if c != "day_cost" else f"{r[c]:.1f}" for c in cols])
        path = {(r["day"] - 1, r["carry_in"]) for r in plan}
        path.add((len(plan), plan[-1]["carry_out"]))
        for w_ in dp_frame.winfo_children():
            w_.destroy()
        dcols = ["day"] + [f"s={s}" for s in range(ms + 1)]
        tv = ttk.Treeview(dp_frame, columns=dcols, show="headings", height=8)
        for c in dcols:
            tv.heading(c, text=c)
            tv.column(c, width=70, anchor="center")
        for t, row in enumerate(table):
            cells = [f"{v:.0f}" if v < INF else "inf" for v in row]
            cells = [f"[{x}]" if (t, s) in path else x
                     for s, x in enumerate(cells)]
            tv.insert("", "end", values=[f"day {t + 1}"] + cells)
        tv.pack(fill="both", expand=True)
        draw_chart(plan)

    ttk.Button(form, text="Solve", command=run).grid(row=0, column=6, padx=4)
    run()
    root.mainloop()


if __name__ == "__main__":
    run_gui()
