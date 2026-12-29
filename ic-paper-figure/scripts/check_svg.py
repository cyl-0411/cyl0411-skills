"""Check SVG IDs and approximate printed sizes for simple untransformed SVGs."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

def check(path, mm, min_pt, min_rule):
    root = ET.parse(path).getroot()
    if root.tag.split('}')[-1] != 'svg':
        raise ValueError('Expected an SVG root')
    left,top,w,h=map(float,root.get('viewBox','').replace(',',' ').split())
    if min(mm,w,h)<=0:
        raise ValueError('Width and viewBox dimensions must be positive')
    scale=mm*72/25.4/w
    ids=Counter(el.get('id') for el in root.iter() if el.get('id'))
    errors=['duplicate id '+s for s,n in ids.items() if n>1]
    warnings=set()
    fonts,rules=[],[]
    def size(v):
        m=re.fullmatch(r'([0-9]*\.?[0-9]+)(px|pt|mm|in|cm)?',v.strip())
        if not m:
            warnings.add('Unknown or relative lengths omitted')
            return None
        return float(m[1])*{None:1,'px':1,'pt':96/72,'mm':96/25.4,'in':96,'cm':96/2.54}[m[2]]*scale
    def visit(el, props, skip=False):
        tag=el.tag.split('}')[-1]
        at=dict(el.attrib)
        for k,v in at.items():
            refs=re.findall(r'url\(\s*["\']?#([^"\')\s]+)',v)
            if k.split('}')[-1]=='href' and v.startswith('#'):
                refs.append(v[1:])
            errors.extend('missing id '+s for s in refs if s not in ids)
        at.update({k.strip():v.strip() for k,v in (p.split(':',1) for p in at.get('style','').split(';') if ':' in p)})
        if tag in ('style','use','image','foreignObject') or 'class' in at:
            warnings.add('Review CSS, reused or embedded objects manually')
        skip=skip or tag in ('defs','marker','clipPath','symbol')
        if not skip and ('transform' in at or 'vector-effect' in at or (el is not root and tag=='svg')):
            warnings.add('Transformed or nested geometry omitted')
            skip=True
        p={**props,**{k:at[k] for k in ('font-size','stroke','stroke-width') if k in at}}
        if not skip:
            if tag in ('text','tspan') and (el.text or '').strip():
                if 'font-size' in p:
                    fonts.append(size(p['font-size']))
                else:
                    warnings.add('Missing font size')
            if tag in ('rect','path','circle','ellipse','polygon','line','polyline') and p.get('stroke','none')!='none':
                rules.append(size(p.get('stroke-width','1')))
        for child in el:
            visit(child,p,skip)
    visit(root,{})
    print(f'At {mm:g} mm wide, height = {mm*h/w:.2f} mm')
    for name,items,limit in [('labels',fonts,min_pt),('strokes',rules,min_rule)]:
        nums=[v for v in items if v is not None]
        if nums:
            print(f'{name}: {len(nums)} inspected, minimum {min(nums):.2f} pt')
            below=sum(v<limit for v in nums)
            if below:
                warnings.add(f'{below} {name} below {limit:g} pt')
        else:
            warnings.add('No measurable '+name)
    for msg in sorted(warnings):
        print('REVIEW',msg)
    for msg in sorted(set(errors)):
        print('ERROR',msg)
    return 2 if errors else int(bool(warnings))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',type=Path)
    parser.add_argument('--width-mm',type=float,required=True)
    parser.add_argument('--min-pt',type=float,default=7)
    parser.add_argument('--min-rule',type=float,default=.35)
    a=parser.parse_args()
    try:
        sys.exit(check(a.path,a.width_mm,a.min_pt,a.min_rule))
    except (ValueError, OSError, ET.ParseError) as exc:
        parser.error(str(exc))
