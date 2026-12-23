# -*- coding: utf-8 -*-
"""雾雨中古铺子 V1.0 货源雷达：本地搜索任务、跨平台检索入口、货源登记与价格整理。"""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from urllib.parse import quote_plus
import webbrowser

PRESETS = [
    ("Canon", "AE-1", "Canon AE-1", "キヤノン AE-1"),
    ("Canon", "A-1", "Canon A-1", "キヤノン A-1"),
    ("Canon", "F-1", "Canon F-1", "キヤノン F-1"),
    ("Nikon", "FM2", "Nikon FM2", "ニコン FM2"),
    ("Nikon", "FE2", "Nikon FE2", "ニコン FE2"),
    ("Nikon", "F3", "Nikon F3", "ニコン F3"),
    ("Nikon", "F4", "Nikon F4", "ニコン F4"),
    ("Nikon", "F5", "Nikon F5", "ニコン F5"),
    ("Pentax", "K1000", "Pentax K1000", "ペンタックス K1000"),
    ("Pentax", "LX", "Pentax LX", "ペンタックス LX"),
    ("Pentax", "67", "Pentax 67", "ペンタックス 67"),
    ("Pentax", "67II", "Pentax 67II", "ペンタックス 67II"),
    ("Pentax", "645", "Pentax 645", "ペンタックス 645"),
    ("Mamiya", "M645 1000S", "Mamiya M645 1000S", "マミヤ M645 1000S"),
    ("Mamiya", "RB67", "Mamiya RB67", "マミヤ RB67"),
    ("Mamiya", "RZ67", "Mamiya RZ67", "マミヤ RZ67"),
    ("Mamiya", "Mamiya 6", "Mamiya 6", "マミヤ 6"),
    ("Mamiya", "Mamiya 7", "Mamiya 7", "マミヤ 7"),
    ("Hasselblad", "500C/M", "Hasselblad 500C/M", "ハッセルブラッド 500C/M"),
    ("Olympus", "OM-1", "Olympus OM-1", "オリンパス OM-1"),
    ("Olympus", "OM-2", "Olympus OM-2", "オリンパス OM-2"),
    ("Minolta", "X-700", "Minolta X-700", "ミノルタ X-700"),
    ("Contax", "T2", "Contax T2", "コンタックス T2"),
    ("Leica", "M6", "Leica M6", "ライカ M6"),
    ("Rolleiflex", "2.8F", "Rolleiflex 2.8F", "ローライフレックス 2.8F"),
]
PLATFORMS = [
    ("闲鱼", "https://www.goofish.com/search?q={q}"),
    ("转转", "https://www.zhuanzhuan.com/"),
    ("淘宝", "https://s.taobao.com/search?q={q}"),
    ("Yahoo拍卖", "https://auctions.yahoo.co.jp/search/search?p={q}"),
    ("Mercari日本", "https://www.mercari.com/jp/search/?keyword={q}"),
    ("Rakuma", "https://fril.jp/s?query={q}"),
]
RISK_WORDS = {
    "高风险": ["ジャンク", "故障", "動作不良", "不動", "快门不良", "无法开机", "无法通电", "漏光"],
    "待核实": ["動作未確認", "未確認", "現状品", "未检查", "未测试", "测光不准", "粘叶片"],
}

class SourceRadarTab:
    def __init__(self, parent, db_path, on_import=None):
        self.parent, self.db_path, self.on_import = parent, db_path, on_import
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS source_tasks(
          id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT, model TEXT NOT NULL,
          keywords TEXT NOT NULL, enabled INTEGER DEFAULT 1, interval_hours INTEGER DEFAULT 1,
          last_scan TEXT, next_scan TEXT, created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS source_items(
          id INTEGER PRIMARY KEY AUTOINCREMENT, platform TEXT, title TEXT NOT NULL,
          model TEXT, price REAL DEFAULT 0, currency TEXT DEFAULT 'CNY',
          condition_text TEXT, description TEXT, url TEXT UNIQUE, status TEXT DEFAULT '待评估',
          risk TEXT DEFAULT '', discovered_at TEXT, updated_at TEXT, note TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS source_candidates(
          id INTEGER PRIMARY KEY AUTOINCREMENT, source_item_id INTEGER UNIQUE,
          candidate_status TEXT DEFAULT '待评估', landed_cost REAL DEFAULT 0,
          target_sale REAL DEFAULT 0, note TEXT DEFAULT '',
          FOREIGN KEY(source_item_id) REFERENCES source_items(id) ON DELETE CASCADE
        );
        """)
        self._seed_tasks()
        self._build()
        self._refresh_items()
        self._schedule_tick()

    def _seed_tasks(self):
        if self.conn.execute("SELECT COUNT(*) FROM source_tasks").fetchone()[0]:
            return
        now = datetime.now() + timedelta(hours=1)
        for brand, model, en, jp in PRESETS:
            terms = " | ".join(dict.fromkeys([f"{brand} {model}", en, jp, model]))
            self.conn.execute("INSERT INTO source_tasks(brand,model,keywords,enabled,interval_hours,last_scan,next_scan,created_at) VALUES(?,?,?,?,?,?,?,?)",
                (brand, model, terms, 1, 1, "", now.isoformat(timespec="minutes"), now.isoformat(timespec="minutes")))
        self.conn.commit()

    def _build(self):
        head = ttk.Frame(self.parent); head.pack(fill="x", pady=(0,8))
        ttk.Label(head, text="货源雷达", font=("Microsoft YaHei UI",16,"bold")).pack(side="left")
        ttk.Label(head, text="国内 + 日本 · 每小时监控任务 · 本地保存", foreground="#777568").pack(side="left", padx=12)
        bar = ttk.Frame(self.parent); bar.pack(fill="x", pady=5)
        ttk.Label(bar,text="机型").pack(side="left")
        self.model_var=tk.StringVar()
        self.model_box=ttk.Combobox(bar,textvariable=self.model_var,values=[f"{b} {m}" for b,m,*_ in PRESETS],width=25)
        self.model_box.pack(side="left",padx=5)
        ttk.Button(bar,text="添加监控机型",command=self._add_task).pack(side="left",padx=4)
        ttk.Button(bar,text="打开平台搜索",command=self._search_selected).pack(side="left",padx=4)
        ttk.Button(bar,text="登记货源",command=self._add_item).pack(side="left",padx=4)
        ttk.Button(bar,text="刷新列表",command=self._refresh_items).pack(side="left",padx=4)
        note=ttk.Label(self.parent,text="说明：本版提供跨平台搜索入口、每小时任务提醒和货源整理。平台没有统一免费搜索接口；未接入授权数据源前，不会伪称后台已自动抓取商品。",foreground="#8a5a00",wraplength=1050)
        note.pack(anchor="w",pady=(2,8))
        panes=ttk.Panedwindow(self.parent,orient="horizontal");panes.pack(fill="both",expand=True)
        left=ttk.Frame(panes);right=ttk.Frame(panes);panes.add(left,weight=1);panes.add(right,weight=3)
        ttk.Label(left,text="监控机型（每小时检查）",font=("Microsoft YaHei UI",10,"bold")).pack(anchor="w",pady=4)
        self.task_tree=ttk.Treeview(left,columns=("model","next"),show="headings",height=18)
        self.task_tree.heading("model",text="机型");self.task_tree.heading("next",text="下次提醒")
        self.task_tree.column("model",width=145);self.task_tree.column("next",width=125)
        self.task_tree.pack(fill="both",expand=True)
        task_btn=ttk.Frame(left);task_btn.pack(fill="x",pady=5)
        ttk.Button(task_btn,text="启用/停用",command=self._toggle_task).pack(side="left")
        ttk.Button(task_btn,text="删除任务",command=self._delete_task).pack(side="left",padx=4)
        ttk.Label(right,text="已收集货源（手动登记 / 后续接口采集共用）",font=("Microsoft YaHei UI",10,"bold")).pack(anchor="w",pady=4)
        cols=("platform","title","model","price","currency","risk","status")
        self.item_tree=ttk.Treeview(right,columns=cols,show="headings",height=18)
        labels={"platform":"平台","title":"商品标题","model":"识别机型","price":"价格","currency":"币种","risk":"风险提示","status":"状态"}
        widths={"platform":90,"title":260,"model":120,"price":85,"currency":65,"risk":90,"status":80}
        for c in cols:self.item_tree.heading(c,text=labels[c]);self.item_tree.column(c,width=widths[c],anchor="center")
        self.item_tree.pack(fill="both",expand=True)
        actions=ttk.Frame(right);actions.pack(fill="x",pady=5)
        ttk.Button(actions,text="打开原商品链接",command=self._open_item).pack(side="left")
        ttk.Button(actions,text="加入采购候选",command=self._candidate).pack(side="left",padx=5)
        ttk.Button(actions,text="成本估算",command=self._cost_dialog).pack(side="left")
        self._refresh_tasks()

    def _schedule_tick(self):
        now=datetime.now()
        due=self.conn.execute("SELECT id,brand,model,keywords FROM source_tasks WHERE enabled=1 AND (next_scan IS NULL OR next_scan<=?)",(now.isoformat(timespec="minutes"),)).fetchall()
        for t in due:
            next_time=now+timedelta(hours=1)
            self.conn.execute("UPDATE source_tasks SET last_scan=?,next_scan=? WHERE id=?",
                (now.isoformat(timespec="minutes"),next_time.isoformat(timespec="minutes"),t["id"]))
        if due:
            self.conn.commit();self._refresh_tasks()
            self.parent.after(100,lambda:self._show_due(due))
        self.parent.after(60000,self._schedule_tick)

    def _show_due(self, tasks):
        if not self.parent.winfo_exists(): return
        names="、".join(t["model"] for t in tasks[:8])
        messagebox.showinfo("货源雷达监控提醒",
            f"以下机型已到每小时检索时间：{names}\n\n当前V1.0先生成检索提醒，请点击“打开平台搜索”逐个平台查看并登记。后续接入获授权的数据源后，才能实现无人值守自动采集。")

    def _refresh_tasks(self):
        for x in self.task_tree.get_children():self.task_tree.delete(x)
        for r in self.conn.execute("SELECT * FROM source_tasks ORDER BY brand,model"):
            label=f"{r['brand']} {r['model']}".strip()
            self.task_tree.insert("","end",iid=str(r["id"]),values=(label,r["next_scan"] or "待安排"))

    def _refresh_items(self):
        if not hasattr(self,"item_tree"): return
        for x in self.item_tree.get_children():self.item_tree.delete(x)
        for r in self.conn.execute("SELECT * FROM source_items ORDER BY id DESC"):
            price=f"{float(r['price'] or 0):,.2f}"
            self.item_tree.insert("","end",iid=str(r["id"]),values=(r["platform"],r["title"],r["model"],price,r["currency"],r["risk"],r["status"]))

    def _add_task(self):
        value=self.model_var.get().strip()
        if not value: messagebox.showwarning("提示","请先选择或输入机型");return
        brand, _, model=value.partition(" ")
        existing=self.conn.execute("SELECT id FROM source_tasks WHERE model=?",(model,)).fetchone()
        if existing: messagebox.showinfo("提示","该机型已经在监控列表中");return
        terms=f"{value} | {model} | {model} 中古 | {model} ジャンク"
        now=(datetime.now()+timedelta(hours=1)).isoformat(timespec="minutes")
        self.conn.execute("INSERT INTO source_tasks(brand,model,keywords,enabled,interval_hours,last_scan,next_scan,created_at) VALUES(?,?,?,?,?,?,?,?)",
            (brand,model,terms,1,1,"",now));self.conn.commit()
        self._refresh_tasks()

    def _selected_task(self):
        sel=self.task_tree.selection()
        return self.conn.execute("SELECT * FROM source_tasks WHERE id=?",(int(sel[0]),)).fetchone() if sel else None

    def _toggle_task(self):
        r=self._selected_task()
        if not r:return
        self.conn.execute("UPDATE source_tasks SET enabled=? WHERE id=?",(0 if r["enabled"] else 1,r["id"]))
        self.conn.commit();self._refresh_tasks()

    def _delete_task(self):
        r=self._selected_task()
        if not r:return
        if messagebox.askyesno("删除监控","确定删除该机型监控任务吗？已登记货源不会删除。"):
            self.conn.execute("DELETE FROM source_tasks WHERE id=?",(r["id"],));self.conn.commit();self._refresh_tasks()

    def _search_selected(self):
        r=self._selected_task()
        if not r:
            value=self.model_var.get().strip()
            if not value:messagebox.showwarning("提示","请先选择监控机型");return
            query=value
        else:query=r["keywords"].split(" | ")[0]
        for name,template in PLATFORMS:
            if name in ("转转","Rakuma"):
                url=template
            else:url=template.format(q=quote_plus(query))
            try:webbrowser.open_new_tab(url)
            except Exception:pass

    def _add_item(self):
        win=tk.Toplevel(self.parent);win.title("登记货源");win.resizable(False,False)
        fields=[("平台","platform","闲鱼"),("商品标题","title",""),("识别机型","model",self.model_var.get().strip()),("价格","price","0"),("币种 CNY/JPY","currency","CNY"),("成色","condition_text",""),("商品描述","description",""),("商品链接","url",""),("备注","note","")]
        vars={}
        for i,(label,key,default) in enumerate(fields):
            ttk.Label(win,text=label).grid(row=i,column=0,sticky="e",padx=7,pady=5)
            vars[key]=tk.StringVar(value=default)
            ttk.Entry(win,textvariable=vars[key],width=54).grid(row=i,column=1,padx=7,pady=5)
        def save():
            try:
                title=vars["title"].get().strip()
                if not title:raise ValueError("商品标题不能为空")
                desc=vars["description"].get().strip()
                risk="高风险" if any(w in title+" "+desc for w in RISK_WORDS["高风险"]) else ("待核实" if any(w in title+" "+desc for w in RISK_WORDS["待核实"]) else "")
                now=datetime.now().isoformat(timespec="seconds")
                self.conn.execute("""INSERT INTO source_items(platform,title,model,price,currency,condition_text,description,url,status,risk,discovered_at,updated_at,note)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (vars["platform"].get().strip(),title,vars["model"].get().strip(),float(vars["price"].get() or 0),vars["currency"].get().strip().upper(),vars["condition_text"].get().strip(),desc,vars["url"].get().strip() or None,"待评估",risk,now,now,vars["note"].get().strip()))
                self.conn.commit();win.destroy();self._refresh_items()
            except sqlite3.IntegrityError:messagebox.showerror("重复链接","这个商品链接已经登记过。")
            except Exception as e:messagebox.showerror("登记失败",str(e))
        ttk.Button(win,text="保存货源",command=save).grid(row=len(fields),column=1,sticky="e",pady=10)

    def _selected_item(self):
        sel=self.item_tree.selection()
        return self.conn.execute("SELECT * FROM source_items WHERE id=?",(int(sel[0]),)).fetchone() if sel else None

    def _open_item(self):
        r=self._selected_item()
        if not r:return
        if r["url"]:webbrowser.open(r["url"])
        else:messagebox.showwarning("缺少链接","该货源没有商品链接。")

    def _candidate(self):
        r=self._selected_item()
        if not r:return
        self.conn.execute("INSERT OR IGNORE INTO source_candidates(source_item_id) VALUES(?)",(r["id"],))
        self.conn.execute("UPDATE source_items SET status='采购候选' WHERE id=?",(r["id"],))
        self.conn.commit();self._refresh_items()

    def _cost_dialog(self):
        r=self._selected_item()
        if not r:return
        win=tk.Toplevel(self.parent);win.title("采购到手成本估算")
        fields=[("商品价格",float(r["price"] or 0)),("代购/平台费用",0),("国内外运费",0),("税费预留",0),("检测维修预留",0)]
        vars=[]
        for i,(label,value) in enumerate(fields):
            ttk.Label(win,text=label).grid(row=i,column=0,sticky="e",padx=8,pady=5)
            v=tk.StringVar(value=str(value));vars.append(v);ttk.Entry(win,textvariable=v,width=20).grid(row=i,column=1,padx=8,pady=5)
        result=ttk.Label(win,text="预计到手成本：—",font=("Microsoft YaHei UI",11,"bold"));result.grid(row=len(fields),column=0,columnspan=2,pady=10)
        def calc(*_):
            try:total=sum(float(v.get() or 0) for v in vars);result.config(text=f"预计到手成本：¥{total:,.2f}（按输入币种/金额单位）")
            except ValueError:result.config(text="请输入有效数字")
        for v in vars:v.trace_add("write",calc)
        ttk.Button(win,text="保存成本估算",command=lambda:self._save_cost(r,vars,win)).grid(row=len(fields)+1,column=1,sticky="e",pady=8)
        calc()

    def _save_cost(self,r,vars,win):
        try:
            total=sum(float(v.get() or 0) for v in vars)
            self.conn.execute("INSERT OR IGNORE INTO source_candidates(source_item_id,landed_cost) VALUES(?,?)",(r["id"],total))
            self.conn.execute("UPDATE source_candidates SET landed_cost=? WHERE source_item_id=?",(total,r["id"]))
            self.conn.commit();win.destroy();messagebox.showinfo("已保存",f"已保存估算到手成本：{total:,.2f}")
        except Exception as e:messagebox.showerror("保存失败",str(e))

    def close(self):
        try:self.conn.close()
        except Exception:pass
