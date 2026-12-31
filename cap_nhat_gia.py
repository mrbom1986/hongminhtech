import json,re,sys,datetime,urllib.request
from html.parser import HTMLParser
URL='https://tinhocducanh.com/pages/bang-gia'

class Rows(HTMLParser):
    def __init__(s):
        super().__init__(); s.rows=[]; s.row=None; s.cell=None
    def handle_starttag(s,t,a):
        if t=='tr': s.row=[]
        elif t in('td','th') and s.row is not None: s.cell=''
    def handle_data(s,d):
        if s.cell is not None: s.cell+=d
    def handle_endtag(s,t):
        if t in('td','th') and s.cell is not None:
            s.row.append(' '.join(s.cell.split())); s.cell=None
        elif t=='tr' and s.row is not None:
            s.rows.append(s.row); s.row=None

def nhom(n):
    u=n.upper()
    for g,p in (('SSD NVMe',('NVME',)),('SSD',('SSD ','M2 (SSD)','MSATA ')),('RAM',('DDR',)),
                ('CPU',('CPU ',)),('Ổ cứng HDD',('HDD ',)),('Thẻ nhớ',('THẺ NHỚ',))):
        if u.startswith(p): return g

def doc(html):
    r=Rows(); r.feed(html); out={}
    for c in r.rows:
        if len(c)<2: continue
        n=re.sub(r'[;|<>]',' ',c[0]); m=re.fullmatch(r'([\d.,]+)\s*[₫đ]',c[1]); g=nhom(n)
        if not(m and g): continue
        v=int(re.sub(r'\D','',m[1]))
        if v<=0: continue
        w=next((x.split()[0] for x in c[2:] if 'tháng' in x),'')
        out.setdefault(g,[]).append(f'{n}|{v//1000}|{w}')
    return out

if __name__=='__main__':
    req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0'})
    g=doc(urllib.request.urlopen(req,timeout=60).read().decode('utf-8'))
    tong=sum(map(len,g.values()))
    if tong<100: sys.exit(f'Chỉ đọc được {tong} sản phẩm, giữ nguyên giá cũ')
    nay=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
    # trang web tự cộng 20.000đ (MARKUP trong index.html)
    json.dump({'updated':nay.strftime('%d/%m/%Y'),'groups':{k:';'.join(v) for k,v in g.items()}},
              open('gia.json','w',encoding='utf-8'),ensure_ascii=False)
    print('Đã cập nhật',tong,'sản phẩm')
