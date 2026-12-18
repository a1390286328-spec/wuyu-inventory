# -*- coding: utf-8 -*-
"""雾雨中古铺子 - 本地二手相机进销存。Python 标准库 Tkinter + SQLite。"""
import csv
import os
import shutil
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

APP_NAME = "雾雨中古铺子 · 本地进销存"
DB_NAME = "camera_inventory.db"

def app_dir():
    # EXE 模式下数据库放在 EXE 同目录；源码模式下放在脚本同目录
    return Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent

DB_PATH = app_dir() / DB_NAME

class StoreDB:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS items(
          id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE NOT NULL,
          brand TEXT, model TEXT NOT NULL, category TEXT, lens TEXT, condition TEXT,
          test_note TEXT, source TEXT, purchase_date TEXT, purchase_price REAL DEFAULT 0,
          repair_cost REAL DEFAULT 0, inbound_shipping REAL DEFAULT 0, other_cost REAL DEFAULT 0,
          funding TEXT, partner_ratio REAL DEFAULT 0, note TEXT, status TEXT DEFAULT '在库',
          sale_date TEXT, sale_price REAL DEFAULT 0, channel TEXT, platform_fee REAL DEFAULT 0,
          outbound_shipping REAL DEFAULT 0, aftersale_loss REAL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS expenses(
          id INTEGER PRIMARY KEY AUTOINCREMENT, expense_date TEXT, category TEXT,
          amount REAL, note TEXT
        );
        """)
        self.conn.commit()

    def close(self):
        self.conn.close()

    def all_items(self, keyword="", status="全部"):
        sql = "SELECT * FROM items WHERE 1=1"
        args = []
        if keyword:
            sql += " AND (code LIKE ? OR brand LIKE ? OR model LIKE ? OR lens LIKE ?)"
            args += [f"%{keyword}%"] * 4
        if status != "全部":
            sql += " AND status=?"; args.append(status)
        return self.conn.execute(sql + " ORDER BY id DESC", args).fetchall()

    @staticmethod
    def cost(x):
        return sum(float(x[k] or 0) for k in ("purchase_price","repair_cost","inbound_shipping","other_cost"))

    @staticmethod
    def profit(x):
        return float(x["sale_price"] or 0) - StoreDB.cost(x) - sum(float(x[k] or 0) for k in ("platform_fee","outbound_shipping","aftersale_loss"))

    def add_item(self, d):
        keys = list(d.keys())
        self.conn.execute(f"INSERT INTO items({','.join(keys)}) VALUES({','.join('?' for _ in keys)})", [d[k] for k in keys])
        self.conn.commit()

    def sell(self, item_id, d):
        self.conn.execute("""UPDATE items SET status='已售', sale_date=?, sale_price=?, channel=?,
          platform_fee=?, outbound_shipping=?, aftersale_loss=? WHERE id=? AND status='在库'""",
          (d["sale_date"],d["sale_price"],d["channel"],d["platform_fee"],d["outbound_shipping"],d["aftersale_loss"],item_id))
        self.conn.commit()

    def add_expense(self, d):
        self.conn.execute("INSERT INTO expenses(expense_date,category,amount,note) VALUES(?,?,?,?)",
          (d["expense_date"],d["category"],d["amount"],d["note"]))
        self.conn.commit()

    def stats(self):
        rows = self.conn.execute("SELECT * FROM items").fetchall()
        stock = [r for r in rows if r["status"] == "在库"]
        sold = [r for r in rows if r["status"] == "已售"]
        month = date.today().strftime("%Y-%m")
        month_sold = [r for r in sold if (r["sale_date"] or "").startswith(month)]
        expenses = self.conn.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
        return {
          "总商品":len(rows), "在库数量":len(stock), "已售数量":len(sold),
          "库存成本":sum(self.cost(r) for r in stock),
          "累计销售额":sum(float(r["sale_price"] or 0) for r in sold),
          "已售商品毛利":sum(self.profit(r) for r in sold),
          "本月销售额":sum(float(r["sale_price"] or 0) for r in month_sold),
          "本月已售":len(month_sold), "累计费用":expenses
        }

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME); self.geometry("1180x760"); self.minsize(980,620)
        self.db = StoreDB()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.style = ttk.Style(self)
        try: self.style.theme_use("vista")
        except tk.TclError: pass
        self.build()
        self.refresh_all()

    def build(self):
        head = ttk.Frame(self, padding=(14,10)); head.pack(fill="x")
        ttk.Label(head,text="雾雨中古铺子",font=("Microsoft YaHei UI",18,"bold")).pack(side="left")
        ttk.Label(head,text="  二手胶片相机 · 本地进销存",foreground="#666").pack(side="left",pady=(7,0))
        ttk.Label(head,text=f"数据库：{DB_PATH.name}",foreground="#777").pack(side="right",pady=(7,0))
        self.tabs = ttk.Notebook(self); self.tabs.pack(fill="both",expand=True,padx=12,pady=(0,12))
        self.home = ttk.Frame(self.tabs,padding=12); self.tabs.add(self.home,text="经营看板")
        self.stock = ttk.Frame(self.tabs,padding=12); self.tabs.add(self.stock,text="库存管理")
        self.buy = ttk.Frame(self.tabs,padding=12); self.tabs.add(self.buy,text="采购入库")
        self.exp = ttk.Frame(self.tabs,padding=12); self.tabs.add(self.exp,text="费用记录")
        self.build_home(); self.build_stock(); self.build_buy(); self.build_exp()

    def build_home(self):
        self.cards = ttk.Frame(self.home); self.cards.pack(fill="x")
        self.stat_labels={}
        for i, name in enumerate(["总商品","在库数量","已售数量","库存成本","累计销售额","已售商品毛利","本月销售额","本月已售","累计费用"]):
            f=ttk.LabelFrame(self.cards,text=name,padding=12); f.grid(row=i//3,column=i%3,sticky="nsew",padx=5,pady=5)
            v=ttk.Label(f,text="—",font=("Microsoft YaHei UI",16,"bold")); v.pack()
            self.stat_labels[name]=v
        for c in range(3): self.cards.columnconfigure(c,weight=1)
        bar=ttk.Frame(self.home); bar.pack(fill="x",pady=12)
        ttk.Button(bar,text="刷新数据",command=self.refresh_all).pack(side="left",padx=4)
        ttk.Button(bar,text="备份数据库",command=self.backup).pack(side="left",padx=4)
        ttk.Button(bar,text="导出全部商品 CSV",command=self.export_csv).pack(side="left",padx=4)
        ttk.Label(self.home,text="利润口径：售价 − 采购价 − 整理维修 − 入库运费 − 其他成本 − 平台费 − 出库运费 − 售后损失。未扣除房租、人工、税费等固定经营费用。",
          wraplength=1000,foreground="#666").pack(anchor="w",pady=8)
        ttk.Label(self.home,text="提示：请定期备份 camera_inventory.db；数据库默认保存在软件 EXE 同一文件夹。",foreground="#8a5a00").pack(anchor="w")

    def build_stock(self):
        top=ttk.Frame(self.stock); top.pack(fill="x",pady=(0,8))
        ttk.Label(top,text="搜索").pack(side="left")
        self.search_var=tk.StringVar(); e=ttk.Entry(top,textvariable=self.search_var,width=26); e.pack(side="left",padx=5)
        e.bind("<Return>",lambda _ : self.refresh_stock())
        ttk.Label(top,text="状态").pack(side="left",padx=(10,2))
        self.status_var=tk.StringVar(value="全部")
        cb=ttk.Combobox(top,textvariable=self.status_var,values=["全部","在库","已售"],state="readonly",width=10); cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>",lambda _ : self.refresh_stock())
        ttk.Button(top,text="查询",command=self.refresh_stock).pack(side="left",padx=5)
        ttk.Button(top,text="登记销售",command=self.sell_selected).pack(side="right",padx=4)
        cols=("code","brand","model","category","lens","condition","purchase_date","cost","status","age","sale_price","profit")
        self.tree=ttk.Treeview(self.stock,columns=cols,show="headings",height=22)
        names=["商品编号","品牌","机型","类型","镜头","成色","采购日期","总成本","状态","库龄","售价","利润"]
        widths=[120,80,130,85,120,70,95,90,65,65,85,90]
        for c,n,w in zip(cols,names,widths):
            self.tree.heading(c,text=n); self.tree.column(c,width=w,anchor="center")
        ys=ttk.Scrollbar(self.stock,orient="vertical",command=self.tree.yview); self.tree.configure(yscrollcommand=ys.set)
        self.tree.pack(side="left",fill="both",expand=True); ys.pack(side="right",fill="y")
        self.tree.bind("<Double-1>",lambda _ : self.sell_selected())

    def build_buy(self):
        self.buy_vars={}
        fields=[
          ("商品编号","code",""),("品牌","brand",""),("机型（必填）","model",""),("类型","category","35mm单反"),
          ("镜头","lens",""),("成色","condition",""),("检测情况","test_note",""),("货源","source",""),
          ("采购日期","purchase_date",date.today().isoformat()),("采购价","purchase_price","0"),
          ("维修整理费","repair_cost","0"),("入库运费","inbound_shipping","0"),("其他成本","other_cost","0"),
          ("资金来源","funding","自有资金"),("合伙人分成比例（%）","partner_ratio","0"),("备注","note","")]
        form=ttk.Frame(self.buy); form.pack(fill="x",anchor="n")
        for i,(label,key,default) in enumerate(fields):
            r=i//2; c=(i%2)*2
            ttk.Label(form,text=label).grid(row=r,column=c,sticky="e",padx=8,pady=7)
            v=tk.StringVar(value=default); self.buy_vars[key]=v
            ttk.Entry(form,textvariable=v,width=38).grid(row=r,column=c+1,sticky="w",padx=5,pady=7)
        ttk.Button(form,text="确认采购入库",command=self.add_purchase).grid(row=8,column=1,sticky="w",padx=5,pady=16)
        ttk.Label(form,text="商品编号建议：WU-2027-001。每台商品使用唯一编号，销售时系统自动关联采购成本。",foreground="#666").grid(row=9,column=0,columnspan=4,sticky="w",padx=8)

    def build_exp(self):
        f=ttk.Frame(self.exp); f.pack(anchor="nw")
        self.exp_vars={}
        for i,(label,key,val) in enumerate([("日期","expense_date",date.today().isoformat()),("费用类别","category","维修/平台/推广/办公"),("金额","amount","0"),("备注","note","")]):
            ttk.Label(f,text=label).grid(row=i,column=0,sticky="e",padx=8,pady=8)
            v=tk.StringVar(value=val); self.exp_vars[key]=v
            ttk.Entry(f,textvariable=v,width=42).grid(row=i,column=1,sticky="w",padx=5,pady=8)
        ttk.Button(f,text="保存费用",command=self.add_expense).grid(row=4,column=1,sticky="w",pady=12)
        self.exp_tree=ttk.Treeview(self.exp,columns=("date","category","amount","note"),show="headings",height=14)
        for c,n,w in [("date","日期",120),("category","类别",180),("amount","金额",120),("note","备注",420)]:
            self.exp_tree.heading(c,text=n); self.exp_tree.column(c,width=w)
        self.exp_tree.pack(fill="both",expand=True,pady=12)

    def num(self,key,vars_):
        try: return float(vars_[key].get().strip() or 0)
        except ValueError: raise ValueError(f"{key} 必须填写数字")

    def add_purchase(self):
        try:
            v=self.buy_vars
            code=v["code"].get().strip() or f"WU-{datetime.now():%Y%m%d-%H%M%S}"
            model=v["model"].get().strip()
            if not model: raise ValueError("请填写机型")
            d={k:v[k].get().strip() for k in ("brand","model","category","lens","condition","test_note","source","purchase_date","funding","note")}
            d.update(code=code,purchase_price=self.num("purchase_price",v),repair_cost=self.num("repair_cost",v),
              inbound_shipping=self.num("inbound_shipping",v),other_cost=self.num("other_cost",v),partner_ratio=self.num("partner_ratio",v))
            if min(d["purchase_price"],d["repair_cost"],d["inbound_shipping"],d["other_cost"])<0: raise ValueError("成本不能为负数")
            if not 0<=d["partner_ratio"]<=100: raise ValueError("分成比例应为 0–100")
            self.db.add_item(d)
            messagebox.showinfo("成功",f"商品 {code} 已入库")
            self.refresh_all()
        except sqlite3.IntegrityError: messagebox.showerror("编号重复","商品编号已存在，请更换编号。")
        except Exception as e: messagebox.showerror("无法入库",str(e))

    def selected_item(self):
        sel=self.tree.selection()
        if not sel: messagebox.showwarning("提示","请先在库存列表中选择一台相机"); return None
        return int(sel[0])

    def sell_selected(self):
        iid=self.selected_item()
        if iid is None: return
        row=self.db.conn.execute("SELECT * FROM items WHERE id=?",(iid,)).fetchone()
        if row["status"]!="在库": messagebox.showwarning("提示","该商品已经登记销售"); return
        win=tk.Toplevel(self); win.title("登记销售"); win.resizable(False,False); win.transient(self); win.grab_set()
        ttk.Label(win,text=f"{row['code']}  ·  {row['brand'] or ''} {row['model']}",font=("Microsoft YaHei UI",11,"bold")).grid(row=0,column=0,columnspan=2,padx=14,pady=12)
        vs={}
        fields=[("销售日期","sale_date",date.today().isoformat()),("实际售价","sale_price","0"),("销售渠道","channel","闲鱼"),("平台费用","platform_fee","0"),("出库运费","outbound_shipping","0"),("售后损失","aftersale_loss","0")]
        for i,(lab,key,val) in enumerate(fields,1):
            ttk.Label(win,text=lab).grid(row=i,column=0,sticky="e",padx=8,pady=6)
            vs[key]=tk.StringVar(value=val); ttk.Entry(win,textvariable=vs[key],width=28).grid(row=i,column=1,padx=8,pady=6)
        def save():
            try:
                d={"sale_date":vs["sale_date"].get().strip(),"channel":vs["channel"].get().strip()}
                for k in ("sale_price","platform_fee","outbound_shipping","aftersale_loss"):
                    d[k]=float(vs[k].get().strip() or 0)
                if d["sale_price"]<=0: raise ValueError("实际售价必须大于 0")
                if min(d["platform_fee"],d["outbound_shipping"],d["aftersale_loss"])<0: raise ValueError("费用不能为负数")
                self.db.sell(iid,d); win.destroy(); self.refresh_all()
                messagebox.showinfo("销售已登记",f"本台商品实际利润：¥{self.db.profit(self.db.conn.execute('SELECT * FROM items WHERE id=?',(iid,)).fetchone()):,.2f}")
            except Exception as e: messagebox.showerror("保存失败",str(e))
        ttk.Button(win,text="确认销售",command=save).grid(row=7,column=1,sticky="e",padx=8,pady=12)

    def add_expense(self):
        try:
            v=self.exp_vars; amount=float(v["amount"].get().strip() or 0)
            if amount<0: raise ValueError("金额不能为负数")
            self.db.add_expense({k:v[k].get().strip() for k in ("expense_date","category","note")} | {"amount":amount})
            self.exp_vars["amount"].set("0"); self.exp_vars["note"].set("")
            self.refresh_all()
        except Exception as e: messagebox.showerror("保存失败",str(e))

    def refresh_stock(self):
        for x in self.tree.get_children(): self.tree.delete(x)
        for r in self.db.all_items(self.search_var.get().strip(),self.status_var.get()):
            age=""
            if r["status"]=="在库" and r["purchase_date"]:
                try: age=max(0,(date.today()-date.fromisoformat(r["purchase_date"][:10])).days)
                except ValueError: pass
            self.tree.insert("", "end", iid=str(r["id"]), values=(r["code"],r["brand"],r["model"],r["category"],r["lens"],r["condition"],r["purchase_date"],f"{self.db.cost(r):.2f}",r["status"],age,r["sale_price"] or "",f"{self.db.profit(r):.2f}" if r["status"]=="已售" else ""))
        # 库龄颜色提醒
        for iid in self.tree.get_children():
            vals=self.tree.item(iid,"values")
            try: age=int(vals[9])
            except: continue
            if age>=60: self.tree.item(iid,tags=("old60",))
            elif age>=45: self.tree.item(iid,tags=("old45",))
        self.tree.tag_configure("old60",foreground="#c0392b")
        self.tree.tag_configure("old45",foreground="#b9770e")

    def refresh_all(self):
        s=self.db.stats()
        for k,v in s.items():
            self.stat_labels[k].config(text=(f"¥{v:,.2f}" if k in ("库存成本","累计销售额","已售商品毛利","本月销售额","累计费用") else str(v)))
        self.refresh_stock()
        if hasattr(self,"exp_tree"):
            for x in self.exp_tree.get_children(): self.exp_tree.delete(x)
            for r in self.db.conn.execute("SELECT * FROM expenses ORDER BY id DESC LIMIT 200"):
                self.exp_tree.insert("","end",values=(r["expense_date"],r["category"],f"{r['amount']:.2f}",r["note"]))

    def backup(self):
        target=filedialog.asksaveasfilename(title="备份数据库",defaultextension=".db",initialfile=f"雾雨进销存备份_{date.today():%Y%m%d}.db",filetypes=[("SQLite 数据库","*.db")])
        if target:
            self.db.conn.commit(); shutil.copy2(DB_PATH,target)
            messagebox.showinfo("备份成功",f"数据库已备份到：\n{target}")

    def export_csv(self):
        target=filedialog.asksaveasfilename(title="导出商品数据",defaultextension=".csv",initialfile=f"雾雨商品记录_{date.today():%Y%m%d}.csv",filetypes=[("CSV 文件","*.csv")])
        if not target:return
        rows=self.db.all_items()
        if not rows: messagebox.showinfo("提示","当前没有商品记录"); return
        with open(target,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f); w.writerow(rows[0].keys())
            for r in rows:w.writerow([r[k] for k in r.keys()])
        messagebox.showinfo("导出成功",f"已导出 {len(rows)} 条商品记录。")

    def on_close(self):
        self.db.close(); self.destroy()

if __name__ == "__main__":
    App().mainloop()
