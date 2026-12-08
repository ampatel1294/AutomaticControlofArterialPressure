"""Fullscreen research UI. Display and documentation only; no device commands."""
import tkinter as tk
from tkinter import filedialog
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAVY = '#10274c'
BLUE = '#116fa5'
BG = '#e8eef4'
WHITE = '#ffffff'
INK = '#101d32'
MUTED = '#526579'
BORDER = '#c2cdd8'

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Closed-Loop Neuroprotective Hemodynamic System — Research Preview')
        self.geometry('1280x720')
        self.attributes('-fullscreen', True)
        self.bind('<Escape>', lambda e: self.attributes('-fullscreen', False))
        self.bind('<F11>', lambda e: self.attributes('-fullscreen', not self.attributes('-fullscreen')))
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        self.step = 0
        self.scenario = 0
        self.checks = [False, False]
        self.pump_selected = [True, False]
        self.entries = {}
        self.click_pending = False
        self.icp = False
        self.vars = {k: tk.StringVar(value=v) for k,v in dict(target='', band='5', duration='', hrmin='', hrmax='', ceiling='', weight='', drug='', concentration='', drug2='', concentration2='', path=str(ROOT/'DashExportData.csv')).items()}
        self.names = ['Hypertensive Intracerebral Hemorrhage (ICH)', 'Acute Ischemic Stroke', 'Severe Traumatic Brain Injury (TBI)', 'Experimental MAP Control']
        self.widgets = []
        self.status = 'File not checked'
        self.redraw_job = None
        self.canvas.bind('<Configure>', self.resize)
        self.after(50, self.draw)
        self.after(2000, self.refresh)

    def resize(self, event):
        if self.redraw_job is not None: self.after_cancel(self.redraw_job)
        self.redraw_job = self.after(80, self.draw)

    def pos(self,x,y): return self.ox+x*self.s, self.oy+y*self.s
    def box(self,x,y,w,h,fill=WHITE,outline=BORDER,width=1,r=12):
        c=self.canvas; x1,y1=self.pos(x,y); x2,y2=self.pos(x+w,y+h); R=min(r*self.s,(x2-x1)/2,(y2-y1)/2)
        pts=[x1+R,y1,x2-R,y1,x2,y1,x2,y1+R,x2,y2-R,x2,y2,x2-R,y2,x1+R,y2,x1,y2,x1,y2-R,x1,y1+R,x1,y1]
        return c.create_polygon(pts,smooth=True,splinesteps=24,fill=fill,outline=outline,width=max(1,width*self.s))
    def text(self,x,y,t,size=24,bold=False,color=INK,anchor='nw',width=None):
        a,b=self.pos(x,y)
        kw={} if width is None else {'width':width*self.s}
        return self.canvas.create_text(a,b,text=t,anchor=anchor,fill=color,font=('Arial',max(9,round(size*self.s)),'bold' if bold else 'normal'),**kw)
    def hit(self,ids,fn):
        c = self.canvas
        base = c.itemcget(ids[0], 'fill')
        def hover(e):
            c.configure(cursor='hand2')
        def leave(e):
            c.configure(cursor='')
        def press(e):
            if self.click_pending: return
            self.click_pending = True
            c.itemconfigure(ids[0], fill='#b8dcef' if base != BLUE else '#084d79')
            def finish():
                self.click_pending = False
                if c.type(ids[0]): c.itemconfigure(ids[0], fill=base)
                fn()
            self.after(110, finish)
        for item in ids:
            c.tag_bind(item,'<Button-1>',press)
            c.tag_bind(item,'<Enter>',hover)
            c.tag_bind(item,'<Leave>',leave)
    def button(self,x,y,w,h,t,fn,secondary=False):
        ids=[self.box(x,y,w,h,WHITE if secondary else BLUE,BORDER if secondary else BLUE,1,10),self.text(x+w/2,y+h/2,t,24,True,NAVY if secondary else WHITE,'center')]
        self.hit(ids,fn)
    def entry(self,x,y,w,h,key):
        e=tk.Entry(self.canvas,textvariable=self.vars[key],font=('Arial',max(10,round(23*self.s))),fg=INK,bg=WHITE,relief='solid',bd=1,highlightthickness=2,highlightbackground=BORDER,highlightcolor=BLUE,insertbackground=NAVY,insertwidth=3,justify='center')
        e.configure(insertontime=600, insertofftime=300)
        e.bind('<Button-1>', lambda event: event.widget.focus_set(), add='+')
        e.bind('<FocusIn>', lambda event: event.widget.configure(bg='#f0f8ff'))
        e.bind('<FocusOut>', lambda event: event.widget.configure(bg=WHITE))
        self.entries[key] = e
        self.widgets.append(e); a,b=self.pos(x,y); self.canvas.create_window(a,b,window=e,anchor='nw',width=w*self.s,height=h*self.s)
    def adjust(self,key,delta):
        try: value=float(self.vars[key].get())
        except ValueError: value=0
        if not math.isfinite(value): value=0
        self.vars[key].set(f'{value+delta:g}')
    def stepper(self,x,y,w,h,key):
        self.button(x,y,60,h,'−',lambda:self.adjust(key,-1),True)
        self.entry(x+65,y,w-130,h,key)
        self.button(x+w-60,y,60,h,'+',lambda:self.adjust(key,1),True)
    def select_band(self,value):
        self.vars['band'].set(value); self.draw()
    def toggle_check(self,i):
        self.checks[i]=not self.checks[i]
        if self.checks[i]: self.pump_selected[i]=True
        self.draw()
    def toggle_pump(self,i):
        self.pump_selected[i]=not self.pump_selected[i]
        if not self.pump_selected[i]: self.checks[i]=False
        self.draw()
    def line(self,x,y,x2,y2,**kw): self.canvas.create_line(*self.pos(x,y),*self.pos(x2,y2),**kw)
    def go(self,n): self.step=n; self.draw()
    def choose(self,n): self.scenario=n; self.draw()
    def choose_icp(self,b): self.icp=b; self.draw()
    def header(self,t):
        self.box(30,38,1340,76,NAVY,NAVY,r=10); self.text(700,76,t,30,True,WHITE,'center',1280)
    def footer(self, next_text='Next', next_step=None):
        if self.step>0: self.button(40,680,150,52,'Back',lambda:self.go(self.step-1),True)
        if next_step is not None: self.button(910,680,450,52,next_text,lambda:self.go(next_step))
    def draw(self):
        self.redraw_job=None
        focused=self.focus_get()
        focus_key=next((k for k,w in self.entries.items() if w==focused),None)
        cursor=focused.index('insert') if focus_key else None
        self.entries={}
        for w in self.widgets: w.destroy()
        self.widgets=[]; self.canvas.delete('all')
        w=max(1,self.canvas.winfo_width()); h=max(1,self.canvas.winfo_height())
        self.s=min(w/1400,h/780); self.ox=(w-1400*self.s)/2; self.oy=(h-780*self.s)/2
        self.text(700,13,'RESEARCH INTERFACE PREVIEW • NO DEVICE CONTROL • Esc: exit full screen',14,True,MUTED,'n')
        getattr(self,'screen'+str(self.step))()
        if focus_key in self.entries:
            e=self.entries[focus_key]; e.focus_set(); e.icursor(cursor)
    def screen0(self):
        self.text(700,105,'Select Neurological Emergency Scenario',44,True,NAVY,'center')
        titles=['1. Hypertensive Intracerebral Hemorrhage (ICH)','2. Acute Ischemic Stroke','3. Severe Traumatic Brain Injury (TBI)','4. Experimental MAP Control']
        subs=['Target SBP Control','Post-Thrombolysis / Permissive BP','Bounded CPP Management','Mean Arterial Pressure']
        for i in range(4):
            x=70+(i%2)*650; y=180+(i//2)*205; selected=self.scenario==i
            ids=[self.box(x,y,630,185,'#e4f3fa' if selected else WHITE,BLUE if selected else BORDER,4 if selected else 1,17),self.text(x+30,y+28,titles[i],30,True,INK,width=515),self.text(x+30,y+130,subs[i],23,False,MUTED,width=550),self.text(x+585,y+35,'✓' if selected else '○',30,True,BLUE,'center')]
            self.hit(ids,lambda i=i:self.choose(i))
        self.button(70,620,1280,94,'Next: Configure Targets',lambda:self.go(1))
    def screen1(self):
        self.header('Step 1: Scenario & ICP Monitoring Status')
        self.box(45,145,640,455); self.box(710,145,645,455)
        self.text(70,170,'Selected Scenario',30,True)
        for i,name in enumerate(self.names):
            y=225+i*88; selected=i==self.scenario
            ids=[self.box(70,y,590,76,'#e4f3fa' if selected else '#f7f9fb',BLUE if selected else BORDER,2 if selected else 1),self.text(92,y+38,'✓' if selected else '○',32,True,BLUE,'w'),self.text(145,y+38,name,25,True,INK,'w',490)]
            self.hit(ids,lambda i=i:self.choose(i))
        self.text(735,170,'Is Invasive ICP Monitoring Active?',29,True)
        for i,(v,title,sub) in enumerate([(True,'YES — ICP Active','CPP = MAP − ICP target mode concept'),(False,'NO — Arterial BP Only','MAP / SBP / DBP Modes')]):
            y=230+i*155; selected=self.icp==v
            ids=[self.box(735,y,595,132,'#e4f3fa' if selected else WHITE,BLUE if selected else BORDER,2 if selected else 1),self.text(760,y+25,title,30,True),self.text(760,y+75,sub,22,color=MUTED,width=530),self.text(1290,y+30,'✓' if selected else '○',27,True,BLUE,'center')]; self.hit(ids,lambda v=v:self.choose_icp(v))
        self.footer('Next: Configure Targets',2)
    def screen2(self):
        cpp=self.scenario==2 and self.icp
        mode='CPP' if cpp else ('MAP' if self.scenario in (2,3) else 'SBP')
        self.header('Screen 2: Target & Safety Guardrail Configuration — '+['ICH','Ischemic Stroke','Severe TBI','Experimental MAP'][self.scenario])
        self.box(100,140,1200,510)
        rows=[('Target '+mode+' (mmHg)','target'),('Target Tolerance Band (± mmHg)','band'),('Time to Target (min)','duration')]
        if cpp: rows.append(('Hard Upper MAP Ceiling Override (mmHg)','ceiling'))
        for i,(label,key) in enumerate(rows):
            y=165+i*65; self.text(135,y+22,label,25,anchor='w')
            if key=='band':
                for j,value in enumerate(('2','5','10')):
                    x=700+j*145; selected=self.vars['band'].get()==value
                    ids=[self.box(x,y,130,48,BLUE if selected else WHITE,BLUE if selected else BORDER,2,8),self.text(x+65,y+24,'±'+value,23,True,WHITE if selected else NAVY,'center')]
                    self.hit(ids,lambda value=value:self.select_band(value))
            else: self.stepper(700,y,400,48,key)
        self.box(130,435,1140,150,'#f7f9fb',BORDER)
        self.text(155,451,'Heart Rate Safety Interlocks',27,True)
        self.text(160,520,'Min HR (bpm)',24,anchor='w'); self.stepper(350,495,280,48,'hrmin'); self.text(690,520,'Max HR (bpm)',24,anchor='w'); self.stepper(900,495,280,48,'hrmax')
        self.text(700,612,'Documentation fields only — no clinical limits or trajectories are enforced.',17,color=MUTED,anchor='center')
        self.footer('Confirm Control Targets',3)
    def screen3(self):
        self.header('Steps 3–4: Pump & Medication Setup')
        for i,(x,title,drug,conc) in enumerate([(45,'PUMP #1  ANTIHYPERTENSIVE','drug','concentration'),(710,'PUMP #2  VASOPRESSOR','drug2','concentration2')]):
            self.box(x,145,645,385); self.text(x+25,170,title,27,True,NAVY)
            self.text(x+25,230,'Selected medication',23); self.entry(x+25,265,590,52,drug)
            self.text(x+25,340,'Concentration with units',23); self.entry(x+25,375,590,52,conc)
            selected=self.checks[i]
            ids=[self.box(x+25,450,590,60,'#e4f3fa' if selected else WHITE,BLUE if selected else BORDER,2,8),self.text(x+55,480,'✓' if selected else '□',27,True,BLUE,'center'),self.text(x+95,480,'Setup checklist acknowledged' if selected else 'Acknowledge setup checklist',22,True,NAVY,'w')]
            self.hit(ids,lambda i=i:self.toggle_check(i))
        self.text(65,579,'Subject weight (kg)',25,True); self.entry(355,565,230,50,'weight')
        self.text(720,586,'Checklist only — device status not verified.',21,color=MUTED,anchor='w')
        self.footer('Next: Sensor Verification',4)
    def browse(self):
        p=filedialog.askopenfilename(initialdir=ROOT,filetypes=[('CSV files','*.csv'),('All files','*')]);
        if p: self.vars['path'].set(p); self.status='File not checked'; self.draw()
    def read(self):
        vals=[]
        with open(self.vars['path'].get(),newline='') as f:
            for row in csv.reader(f):
                if len(row)<4: continue
                try: v=float(row[3])
                except ValueError: continue
                if math.isfinite(v): vals.append(v)
        return vals
    def check(self):
        try: self.status=f'{len(self.read())} numeric MAP readings found (file only).'
        except (OSError,csv.Error) as e: self.status='CSV unavailable: '+str(e)
        self.draw()
    def screen4(self):
        self.header('Steps 5–6: Sensor Check & Mutual-Exclusion Interlock')
        for i,(title,desc) in enumerate([('ARTERIAL LINE & ECG SENSOR CHECK','Arterial BP / HR: Not verified'),('Y-CONNECTOR PATIENT LINE','Mutual-exclusion interlock: Not implemented')]):
            x=45+i*665; self.box(x,145,645,190); self.text(x+25,170,title,26,True,NAVY,width=595); self.text(x+25,265,desc,23,color=MUTED,width=595)
        self.box(45,350,1310,130); self.text(70,365,'Pumps included in this experiment (select all that apply)',24,True)
        for i,title in enumerate(['Pump #1 — Antihypertensive','Pump #2 — Vasopressor']):
            x=70+i*650; selected=self.pump_selected[i]
            ids=[self.box(x,405,610,55,'#e4f3fa' if selected else WHITE,BLUE if selected else BORDER,3 if selected else 1,8),self.text(x+28,432,'✓' if selected else '□',26,True,BLUE,'center'),self.text(x+60,432,title,22,True,NAVY,'w'),self.text(x+590,432,'Included' if selected else 'Not used',16,False,MUTED,'e')]
            self.hit(ids,lambda i=i:self.toggle_pump(i))
        self.box(45,495,1310,158); self.text(70,508,'Pressure data source',25,True)
        self.entry(70,548,920,43,'path'); self.button(1010,548,310,43,'Browse CSV',self.browse)
        self.button(70,601,260,40,'Check file',self.check); self.text(355,621,self.status,19,color=MUTED,anchor='w',width=950)
        self.footer('Next: Final Review',5)
    def screen5(self):
        self.header('Final Review — Configuration Summary')
        self.box(45,145,1310,500)
        rows=[('Selected scenario',self.names[self.scenario]),('ICP monitoring','Yes' if self.icp else 'No'),('Target / tolerance',self.vars['target'].get()+' / ±'+self.vars['band'].get()+' mmHg'),('Time to target',self.vars['duration'].get()),('Pump #1',(self.vars['drug'].get()+' '+self.vars['concentration'].get()).strip() or 'Included — details not entered' if self.pump_selected[0] else 'Not used'),('Pump #2',(self.vars['drug2'].get()+' '+self.vars['concentration2'].get()).strip() or 'Included — details not entered' if self.pump_selected[1] else 'Not used'),('Setup checklist',f'{sum(c and p for c,p in zip(self.checks,self.pump_selected))} of {sum(self.pump_selected)} selected pumps acknowledged (manual only)'),('Subject weight',self.vars['weight'].get()),('MAP data file',self.vars['path'].get())]
        for i,(k,v) in enumerate(rows):
            y=165+i*48; self.text(75,y,k,23,True); self.text(450,y,v.strip() or 'Not entered',23,width=850); self.line(75,y+39,1325,y+39,fill=BORDER)
        self.text(700,610,'Review only — hardware activation is unavailable.',20,True,MUTED,'center')
        self.footer('Preview Monitoring Dashboard',6)
    def screen6(self):
        self.header('BP CONTROL SYSTEM — MONITORING DASHBOARD PREVIEW')
        try: vals=self.read()
        except (OSError,csv.Error): vals=[]
        metrics=[('Current MAP (recorded)',f'{vals[-1]:.1f} mmHg' if vals else '—'),('Display reference',self.vars['target'].get() or '—'),('Current HR','Not available'),('Active pump','Not connected'),('On-Target Percentage','Not evaluated')]
        self.box(40,135,1320,110,WHITE,BORDER)
        for i,(label,value) in enumerate(metrics):
            x=172+i*264; self.text(x,155,label,19,anchor='n'); self.text(x,190,value,25,True,NAVY,'n')
            if i: self.line(x-132,150,x-132,230,fill=BORDER)
        self.box(40,260,1320,390); self.text(700,278,'RECORDED MAP TREND',28,True,NAVY,'n')
        x0,y0,x1,y1=125,585,1300,330
        try: target=float(self.vars['target'].get()); band=float(self.vars['band'].get()); ref=math.isfinite(target) and math.isfinite(band) and band>=0 and (self.scenario==3 or (self.scenario==2 and not self.icp))
        except ValueError: ref=False
        shown=vals[-300:]; numbers=shown+([target-band,target+band] if ref else [])
        lo=min(numbers) if numbers else 0; hi=max(numbers) if numbers else 100
        margin=max(1,(hi-lo)*.1); lo-=margin; hi+=margin
        def yy(v): return y0-(v-lo)/(hi-lo)*(y0-y1)
        if ref: self.canvas.create_rectangle(*self.pos(x0,yy(target+band)),*self.pos(x1,yy(target-band)),fill='#d8e9f1',outline=''); self.line(x0,yy(target),x1,yy(target),fill=NAVY,dash=(5,4))
        for i in range(5):
            v=lo+(hi-lo)*i/4; y=yy(v); self.line(x0,y,x1,y,fill='#e1e7ee'); self.text(x0-12,y,f'{v:.0f}',17,color=MUTED,anchor='e')
        self.line(x0,y1,x0,y0,fill=NAVY); self.line(x0,y0,x1,y0,fill=NAVY)
        if len(shown)>1:
            coords=[]
            for i,v in enumerate(shown): coords.extend(self.pos(x0+(x1-x0)*i/(len(shown)-1),yy(v)))
            self.canvas.create_line(*coords,fill=BLUE,width=max(2,3*self.s))
        elif shown: self.text(x0+30,yy(shown[0]),'●',20,color=BLUE,anchor='center')
        else: self.text(700,450,'Waiting for recorded MAP data',26,color=MUTED,anchor='center')
        self.text(700,615,'Measurement index • CSV review only; freshness not verified',17,color=MUTED,anchor='center')
        self.footer('Return to Setup',0)
    def refresh(self):
        if self.step==6: self.draw()
        self.after(2000,self.refresh)

if __name__=='__main__':
    App().mainloop()
