# -*- coding: utf-8 -*-
import os, json, sqlite3, shutil
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

ROOT = Path(os.getenv("APPDATA", str(Path.home()))) / "WeeklyMarketResearch"
ROOT.mkdir(parents=True, exist_ok=True)
DB = ROOT / "research.db"
CFG = ROOT / "settings.json"
DEFAULT = {"recipient":"soltanifar.ali.1380@gmail.com","formats":["PDF","Word"],"weekday":"سه‌شنبه","hour":"18:00","missed_run":"اولین فرصت پس از روشن‌شدن کامپیوتر و اتصال به اینترنت","geographies":["ایران","بازارهای بین‌المللی"],"default_depth":"تحلیل استاندارد","source_policy":"فقط منابع رسمی و رسانه‌ای معتبر و به‌روز","ai_mode":"هوش مصنوعی آنلاین؛ آرشیو و گزارش‌ها آفلاین","email_provider":"Gmail OAuth","research_provider_configured":False,"gmail_oauth_configured":False}

def config():
    if CFG.exists():
        try: return {**DEFAULT, **json.loads(CFG.read_text(encoding="utf-8"))}
        except Exception: pass
    CFG.write_text(json.dumps(DEFAULT,ensure_ascii=False,indent=2),encoding="utf-8")
    return DEFAULT.copy()

def db():
    c=sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS topics(id INTEGER PRIMARY KEY, category TEXT, topic TEXT, geo TEXT, depth TEXT, question TEXT, created TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, title TEXT, geo TEXT, date TEXT, summary TEXT, body TEXT, sources TEXT, created TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS opportunities(id INTEGER PRIMARY KEY, title TEXT, market TEXT, customer TEXT, problem TEXT, revenue TEXT, score INTEGER, evidence TEXT, created TEXT)")
    c.commit()
    return c

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("دستیار پژوهش بازار | نسخه اولیه")
        self.geometry("1080x720")
        self.minsize(900,600)
        self.c=db(); self.cfg=config()
        self.style()
        self.ui()
        self.refresh()

    def style(self):
        self.option_add("*Font","Segoe UI 10")
        s=ttk.Style(self)
        try:s.theme_use("vista")
        except:pass
        s.configure("Title.TLabel",font=("Segoe UI",18,"bold"))
        s.configure("Treeview",rowheight=27)

    def ui(self):
        h=ttk.Frame(self,padding=16);h.pack(fill="x")
        ttk.Label(h,text="دستیار پژوهش بازار",style="Title.TLabel").pack(anchor="e")
        ttk.Label(h,text="نسخه اولیه ویندوز | آرشیو و گزارش‌سازی آفلاین",foreground="#555").pack(anchor="e")
        self.nb=ttk.Notebook(self);self.nb.pack(fill="both",expand=True,padx=12,pady=8)
        self.home=ttk.Frame(self.nb,padding=14);self.topics=ttk.Frame(self.nb,padding=14);self.reports=ttk.Frame(self.nb,padding=14);self.opps=ttk.Frame(self.nb,padding=14);self.settings=ttk.Frame(self.nb,padding=14)
        for t,n in [(self.home,"نمای کلی"),(self.topics,"موضوعات پژوهش"),(self.reports,"گزارش‌ها"),(self.opps,"بانک فرصت‌ها"),(self.settings,"تنظیمات")]:self.nb.add(t,text=n)
        self.home_ui();self.topics_ui();self.reports_ui();self.opps_ui();self.settings_ui()

    def home_ui(self):
        ttk.Label(self.home,text="نمای کلی پروژه",style="Title.TLabel").pack(anchor="e")
        self.stats=ttk.Label(self.home,text="");self.stats.pack(anchor="e",pady=12)
        ttk.Label(self.home,text="برنامه هفتگی: سه‌شنبه ساعت ۱۸:۰۰ به وقت محلی ویندوز",font=("Segoe UI",12,"bold")).pack(anchor="e",pady=10)
        ttk.Label(self.home,text="وضعیت نسخه فعلی",font=("Segoe UI",12,"bold")).pack(anchor="e",pady=8)
        msg=("فعال: آرشیو محلی SQLite، ثبت موضوعات، گزارش‌ها و فرصت‌ها، خروجی PDF/Word و پشتیبان‌گیری.\n\n"
             "نیازمند اتصال در مرحله توسعه بعد: جست‌وجوی وب و موتور پژوهش هوش مصنوعی، اجرای زمان‌بندی‌شده واقعی، و ارسال ایمیل Gmail OAuth.\n\n"
             "این نسخه هنوز پژوهش اینترنتی خودکار یا ارسال ایمیل انجام نمی‌دهد؛ برای فعال‌سازی آن‌ها باید سرویس جست‌وجو، کلید API و مشخصات OAuth گوگل تنظیم شود.")
        t=tk.Text(self.home,height=12,wrap="word",relief="flat",bg="#f4f5f6");t.pack(fill="both",expand=True);t.insert("1.0",msg);t.configure(state="disabled")

    def topics_ui(self):
        ttk.Label(self.topics,text="موضوعات پژوهش",style="Title.TLabel").pack(anchor="e",pady=(0,8))
        f=ttk.LabelFrame(self.topics,text="افزودن موضوع",padding=10);f.pack(fill="x")
        self.cat=tk.StringVar(value="هنر و فرهنگ");self.topic=tk.StringVar();self.geo=tk.StringVar(value="ایران");self.depth=tk.StringVar(value="تحلیل استاندارد");self.question=tk.StringVar()
        row=ttk.Frame(f);row.pack(fill="x")
        self.field(row,"حوزه مادر",self.cat,["هنر و فرهنگ","تئاتر و هنرهای نمایشی","ادبیات و نشر","رسانه و اقتصاد محتوا","تبلیغات و روابط عمومی","فناوری و هوش مصنوعی","آموزش و سرگرمی","گردشگری فرهنگی","سایر"])
        self.field(row,"موضوع",self.topic)
        self.field(row,"محدوده",self.geo,["ایران","بازارهای بین‌المللی"])
        self.field(row,"عمق",self.depth,["پایش سریع","تحلیل استاندارد","تحقیق عمیق"])
        ttk.Label(f,text="پرسش پژوهش (اختیاری)").pack(anchor="e",pady=(6,0));ttk.Entry(f,textvariable=self.question).pack(fill="x")
        ttk.Button(f,text="افزودن",command=self.add_topic).pack(anchor="e",pady=6)
        self.tt=ttk.Treeview(self.topics,columns=("cat","topic","geo","depth"),show="headings")
        for c,n,w in [("cat","حوزه",180),("topic","موضوع",360),("geo","محدوده",180),("depth","عمق",150)]:self.tt.heading(c,text=n);self.tt.column(c,width=w,anchor="e")
        self.tt.pack(fill="both",expand=True,pady=10)
        ttk.Button(self.topics,text="حذف موضوع انتخاب‌شده",command=self.del_topic).pack(anchor="e")

    def field(self,parent,label,var,values=None):
        b=ttk.Frame(parent);b.pack(side="right",fill="x",expand=True,padx=4);ttk.Label(b,text=label).pack(anchor="e")
        if values:ttk.Combobox(b,textvariable=var,values=values,state="readonly").pack(fill="x")
        else:ttk.Entry(b,textvariable=var).pack(fill="x")

    def add_topic(self):
        if not self.topic.get().strip():messagebox.showwarning("موضوع لازم است","موضوع پژوهش را وارد کن.");return
        self.c.execute("INSERT INTO topics(category,topic,geo,depth,question,created) VALUES(?,?,?,?,?,?)",(self.cat.get(),self.topic.get().strip(),self.geo.get(),self.depth.get(),self.question.get(),datetime.now().isoformat()))
        self.c.commit();self.topic.set("");self.question.set("");self.refresh()

    def del_topic(self):
        s=self.tt.selection()
        if not s:return
        tid=self.tt.item(s[0],"tags")[0]
        if messagebox.askyesno("حذف","موضوع انتخاب‌شده حذف شود؟"):self.c.execute("DELETE FROM topics WHERE id=?",(tid,));self.c.commit();self.refresh()

    def reports_ui(self):
        ttk.Label(self.reports,text="آرشیو گزارش‌ها",style="Title.TLabel").pack(anchor="e",pady=(0,8))
        self.rt=ttk.Treeview(self.reports,columns=("date","title","geo"),show="headings")
        for c,n,w in [("date","تاریخ",140),("title","عنوان",470),("geo","محدوده",180)]:self.rt.heading(c,text=n);self.rt.column(c,width=w,anchor="e")
        self.rt.pack(fill="both",expand=True)
        b=ttk.Frame(self.reports);b.pack(fill="x",pady=8)
        ttk.Button(b,text="ثبت گزارش",command=self.report_editor).pack(side="right",padx=4)
        ttk.Button(b,text="ویرایش",command=self.edit_report).pack(side="right",padx=4)
        ttk.Button(b,text="خروجی PDF",command=lambda:self.export("pdf")).pack(side="right",padx=4)
        ttk.Button(b,text="خروجی Word",command=lambda:self.export("docx")).pack(side="right",padx=4)

    def report_editor(self,row=None):
        w=tk.Toplevel(self);w.title("گزارش پژوهش");w.geometry("820x680")
        vals=[row[1],row[2],row[3],row[4] or "",row[5] or "",row[6] or ""] if row else ["گزارش پژوهش","ایران",datetime.now().strftime("%Y-%m-%d"),"","",""]
        ttk.Label(w,text="عنوان").pack(anchor="e",padx=10);title=tk.Entry(w);title.pack(fill="x",padx=10);title.insert(0,vals[0])
        line=ttk.Frame(w);line.pack(fill="x",padx=10,pady=5);geo=ttk.Combobox(line,values=["ایران","بازارهای بین‌المللی"],state="readonly",width=24);geo.pack(side="right");geo.set(vals[1]);date=tk.Entry(line,width=18);date.pack(side="right",padx=8);date.insert(0,vals[2])
        boxes=[]
        for label,val,height in [("خلاصه مدیریتی",vals[3],5),("متن گزارش",vals[4],14),("منابع و لینک‌ها (هر منبع یک خط)",vals[5],5)]:
            ttk.Label(w,text=label).pack(anchor="e",padx=10);x=tk.Text(w,height=height,wrap="word");x.pack(fill="both" if height==14 else "x",expand=(height==14),padx=10);x.insert("1.0",val);boxes.append(x)
        def save():
            data=(title.get().strip(),geo.get(),date.get().strip(),*[x.get("1.0","end").strip() for x in boxes])
            if not data[0]:messagebox.showwarning("عنوان","عنوان گزارش لازم است.");return
            if row:self.c.execute("UPDATE reports SET title=?,geo=?,date=?,summary=?,body=?,sources=? WHERE id=?",(*data,row[0]))
            else:self.c.execute("INSERT INTO reports(title,geo,date,summary,body,sources,created) VALUES(?,?,?,?,?,?,?)",(*data,datetime.now().isoformat()))
            self.c.commit();w.destroy();self.refresh()
        ttk.Button(w,text="ذخیره گزارش",command=save).pack(anchor="e",padx=10,pady=10)

    def edit_report(self):
        s=self.rt.selection()
        if not s:return
        rid=self.rt.item(s[0],"tags")[0];row=self.c.execute("SELECT id,title,geo,date,summary,body,sources FROM reports WHERE id=?",(rid,)).fetchone()
        if row:self.report_editor(row)

    def export(self,kind):
        s=self.rt.selection()
        if not s:messagebox.showinfo("انتخاب گزارش","یک گزارش انتخاب کن.");return
        rid=self.rt.item(s[0],"tags")[0];r=self.c.execute("SELECT id,title,geo,date,summary,body,sources FROM reports WHERE id=?",(rid,)).fetchone()
        ext=".pdf" if kind=="pdf" else ".docx"
        path=filedialog.asksaveasfilename(defaultextension=ext,initialfile=f"research_{rid}{ext}")
        if not path:return
        try:
            if kind=="docx":
                from docx import Document
                d=Document();d.add_heading(r[1],0);d.add_paragraph(f"تاریخ: {r[3]} | محدوده: {r[2]}")
                for h,v in [("خلاصه مدیریتی",r[4]),("متن گزارش",r[5]),("منابع",r[6])]:d.add_heading(h,1);d.add_paragraph(v or "")
                d.save(path)
            else:
                from reportlab.lib.pagesizes import A4
                from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
                from reportlab.lib.styles import getSampleStyleSheet
                from reportlab.pdfbase import pdfmetrics
                from reportlab.pdfbase.ttfonts import TTFont
                font="Helvetica"
                for fp in [r"C:\\Windows\\Fonts\\tahoma.ttf",r"C:\\Windows\\Fonts\\arial.ttf"]:
                    if os.path.exists(fp):
                        try:pdfmetrics.registerFont(TTFont("FaFont",fp));font="FaFont";break
                        except:pass
                st=getSampleStyleSheet();st["Normal"].fontName=font;st["Title"].fontName=font
                story=[Paragraph(r[1],st["Title"]),Spacer(1,10),Paragraph(f"تاریخ: {r[3]} | محدوده: {r[2]}",st["Normal"])]
                for h,v in [("خلاصه مدیریتی",r[4]),("متن گزارش",r[5]),("منابع",r[6])]:story += [Spacer(1,10),Paragraph(h,st["Heading2"]),Paragraph((v or "").replace("\\n","<br/>"),st["Normal"])]
                SimpleDocTemplate(path,pagesize=A4).build(story)
            messagebox.showinfo("خروجی",f"فایل ذخیره شد:\\n{path}")
        except ImportError:messagebox.showerror("وابستگی نصب نیست","در ترمینال اجرا کن: pip install -r requirements.txt")
        except Exception as e:messagebox.showerror("خطا",str(e))

    def opps_ui(self):
        ttk.Label(self.opps,text="بانک فرصت‌های کسب‌وکار",style="Title.TLabel").pack(anchor="e",pady=(0,8))
        f=ttk.LabelFrame(self.opps,text="ثبت فرصت",padding=10);f.pack(fill="x")
        self.ot=tk.StringVar();self.om=tk.StringVar();self.oc=tk.StringVar();self.oscore=tk.StringVar(value="50")
        row=ttk.Frame(f);row.pack(fill="x")
        for l,v in [("عنوان",self.ot),("بازار",self.om),("مشتری هدف",self.oc),("امتیاز از ۱۰۰",self.oscore)]:self.field(row,l,v)
        ttk.Label(f,text="مسئله مشتری").pack(anchor="e");self.problem=tk.Text(f,height=3);self.problem.pack(fill="x")
        ttk.Label(f,text="مدل درآمدی / شواهد").pack(anchor="e");self.revenue=tk.Text(f,height=3);self.revenue.pack(fill="x")
        ttk.Button(f,text="ذخیره فرصت",command=self.add_opp).pack(anchor="e",pady=5)
        self.otree=ttk.Treeview(self.opps,columns=("title","market","customer","score"),show="headings")
        for c,n,w in [("title","فرصت",320),("market","بازار",180),("customer","مشتری",220),("score","امتیاز",100)]:self.otree.heading(c,text=n);self.otree.column(c,width=w,anchor="e")
        self.otree.pack(fill="both",expand=True,pady=8)

    def add_opp(self):
        if not self.ot.get().strip():messagebox.showwarning("عنوان","عنوان فرصت را وارد کن.");return
        try:score=max(0,min(100,int(self.oscore.get())))
        except:score=0
        self.c.execute("INSERT INTO opportunities(title,market,customer,problem,revenue,score,evidence,created) VALUES(?,?,?,?,?,?,?,?)",(self.ot.get(),self.om.get(),self.oc.get(),self.problem.get("1.0","end").strip(),self.revenue.get("1.0","end").strip(),score,"",datetime.now().isoformat()))
        self.c.commit();self.ot.set("");self.om.set("");self.oc.set("");self.problem.delete("1.0","end");self.revenue.delete("1.0","end");self.refresh()

    def settings_ui(self):
        ttk.Label(self.settings,text="تنظیمات",style="Title.TLabel").pack(anchor="e",pady=(0,8))
        f=ttk.LabelFrame(self.settings,text="تحویل ایمیلی",padding=10);f.pack(fill="x")
        self.email=tk.StringVar(value=self.cfg["recipient"]);ttk.Label(f,text="گیرنده").pack(anchor="e");ttk.Entry(f,textvariable=self.email).pack(fill="x")
        self.pdf=tk.BooleanVar(value="PDF" in self.cfg["formats"]);self.word=tk.BooleanVar(value="Word" in self.cfg["formats"])
        rr=ttk.Frame(f);rr.pack(anchor="e",pady=5);ttk.Checkbutton(rr,text="PDF",variable=self.pdf).pack(side="right",padx=6);ttk.Checkbutton(rr,text="Word",variable=self.word).pack(side="right",padx=6)
        ttk.Label(f,text="ارسال از طریق Gmail OAuth؛ اتصال واقعی در مرحله بعد نیازمند پیکربندی Google Cloud است.",foreground="#555").pack(anchor="e")
        ttk.Button(self.settings,text="ذخیره تنظیمات",command=self.save_settings).pack(anchor="e",pady=10)
        ttk.Label(self.settings,text="زمان‌بندی انتخاب‌شده: سه‌شنبه ساعت ۱۸:۰۰؛ اجرای ازدست‌رفته پس از روشن‌شدن سیستم و اتصال اینترنت.",font=("Segoe UI",11)).pack(anchor="e",pady=10)
        ttk.Label(self.settings,text=f"پایگاه داده محلی: {DB}",foreground="#555").pack(anchor="w",pady=6)
        ttk.Button(self.settings,text="پشتیبان‌گیری از پایگاه داده",command=self.backup).pack(anchor="e",pady=6)
        ttk.Label(self.settings,text="موتور پژوهش آنلاین و ارسال خودکار هنوز به سرویس‌های بیرونی متصل نشده‌اند.",foreground="#9a5b00").pack(anchor="e",pady=8)

    def save_settings(self):
        self.cfg["recipient"]=self.email.get().strip();self.cfg["formats"]=[x for x,v in [("PDF",self.pdf.get()),("Word",self.word.get())] if v]
        CFG.write_text(json.dumps(self.cfg,ensure_ascii=False,indent=2),encoding="utf-8")
        messagebox.showinfo("تنظیمات","تنظیمات ذخیره شد.");self.refresh()

    def backup(self):
        p=filedialog.asksaveasfilename(defaultextension=".db",initialfile="market_research_backup.db",filetypes=[("SQLite","*.db")])
        if p:self.c.commit();shutil.copy2(DB,p);messagebox.showinfo("پشتیبان","پشتیبان ذخیره شد.")

    def refresh(self):
        topics=self.c.execute("SELECT id,category,topic,geo,depth FROM topics ORDER BY id DESC").fetchall()
        for x in self.tt.get_children():self.tt.delete(x)
        for r in topics:self.tt.insert("","end",values=r[1:],tags=(str(r[0]),))
        reports=self.c.execute("SELECT id,date,title,geo FROM reports ORDER BY id DESC").fetchall()
        for x in self.rt.get_children():self.rt.delete(x)
        for r in reports:self.rt.insert("","end",values=(r[1],r[2],r[3]),tags=(str(r[0]),))
        opps=self.c.execute("SELECT id,title,market,customer,score FROM opportunities ORDER BY score DESC").fetchall()
        for x in self.otree.get_children():self.otree.delete(x)
        for r in opps:self.otree.insert("","end",values=r[1:],tags=(str(r[0]),))
        nrep=len(reports);nopp=len(opps)
        self.stats.config(text=f"موضوعات فعال: {len(topics)}     گزارش‌های ذخیره‌شده: {nrep}     فرصت‌های ثبت‌شده: {nopp}")

if __name__=="__main__":
    App().mainloop()
