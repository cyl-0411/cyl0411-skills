"""Generate an editable teaching figure. Python 3.9+, standard library only."""
import argparse
from pathlib import Path
from xml.sax.saxutils import escape

def draw(zh=False):
    ink, muted, red = '#152F45', '#425A6E', '#B43919'
    tint = {'A':'#D9EBFF','B':'#FFE7BA','C':'#CEF1E5'}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="178mm" height="109.47mm" viewBox="0 0 1000 615" font-family="Arial, Microsoft YaHei, sans-serif">',
           '<title>Three independent jobs on three one-cycle stages</title>',
           '<defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#152F45"/></marker></defs>']
    def label(x,y,s,size=17,weight=400,anchor="middle",color=ink):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>')
    def box(x,y,w,h,fill='white',stroke='none',sw=1):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def section(key,y,cn,en):
        out.append(f'<g id="{key}">')
        box(0,y,1000,36,'#E8F1F7')
        label(12,y+25,cn if zh else en,21,700,'start')
    def arrow(x,y,x2):
        out.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y}" stroke="{ink}" stroke-width="2" marker-end="url(#arrow)"/>')
    box(0,0,1000,615)
    section('snapshot',0,'(a)  第 3 拍的流水线快照','(a)  Pipeline snapshot at cycle 3')
    label(22,86,'输入' if zh else 'Input',18,700,'start')
    arrow(80,80,139)
    for i,(job,name) in enumerate(zip('CBA',['读取','处理','写回'] if zh else ['Read','Process','Write'])):
        x=144+i*252
        box(x,51,208,58,'white',ink,2)
        box(x+152,53,54,54,tint[job])
        label(x+76,87,f'S{i+1}  {name}',19,700)
        label(x+179,88,job,23,700)
        arrow(x+209,80,x+247)
    label(905,86,'输出' if zh else 'Output',18,700,'start')
    out.append('</g>')
    section('timing',125,'(b)  同一批任务的两种执行顺序','(b)  Two schedules for the same three jobs')
    label(12,191,'时钟周期' if zh else 'Cycle',18,700,'start')
    for k in range(9):
        label(237+89*k,191,k+1,18,700,color=red if k==2 else muted)
    for mode in (0,1):
        y=202+mode*127
        out.append(f'<g id="mode{mode}">')
        label(12,y+59,(['串行','流水'] if zh else ['Serial','Pipelined'])[mode],19,700,'start')
        for i in range(3):
            label(163,y+23+i*35,f'S{i+1}',17,700)
            for k in range(9):
                job=next((j for n,j in enumerate('ABC') if k==i+n*(1 if mode else 3)),None)
                x=193+k*89
                box(x,y+i*35,88,34,tint[job] if job else '#F4F6F8','#A9B9C4',1)
                if job: label(x+44,y+i*35+24,job,19,700)
        out.append('</g>')
    box(370,326,90,110,'none',red,4)
    label(414,457,'第 3 拍见 (a)' if zh else 'Cycle 3 in (a)',17,700,color=red)
    out.append('</g>')
    section('comparison',469,'(c)  从串行到流水的周期数变化','(c)  Cycle counts from serial to pipelined execution')
    for i,name in enumerate(['单任务延迟','启动间隔','三个任务完成时间'] if zh else ['Latency per job','Initiation interval','Three-job makespan']):
        x=[160,483,825][i]
        label(x,537,name,18,700)
        label(x,565,['3 → 3','3 → 1','9 → 5'][i],23,700,color=ink if i==0 else '#006859')
    label(12,600,'推导示例。任务 A、B、C 彼此独立，每级耗时一拍，无停顿。空格表示该级空闲。' if zh else 'Ideal schedule. Jobs A, B and C are independent. Each stage takes one cycle. Blank cells indicate idle stages.',17,400,'start',muted)
    out.append('</g></svg>')
    return '\n'.join(out)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--lang',choices=('en','zh'),default='en')
    args=p.parse_args()
    args.output.write_text(draw(args.lang=='zh'),encoding='utf-8')
