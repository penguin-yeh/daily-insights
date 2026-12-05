#!/usr/bin/env python3
"""Build one self-contained index.html from data/YYYY-MM-DD.json + data/threads.json.

Usage:  python3 build.py                 -> writes index.html
        python3 build.py -o out.html
        python3 build.py --news ../daily-news/data   (default: /workspace/daily-news/data if it exists)
The --news check makes sure every source link exists in that day's (or an earlier day's) news JSON.
"""
import argparse, glob, html, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
WEEK = "一二三四五六日"
e = lambda s: html.escape(str(s), quote=True)

CSS = r""":root{--bg:#0f1218;--card:#171b23;--ink:#e8e6e1;--mute:#9a9ba3;--line:#2a2f3a;--amber:#e0a458;--teal:#5fb3a1;--violet:#9b8cd6;--link:#e0a458;--serif:Georgia,"Noto Serif TC","PingFang TC",serif;--sans:-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;--mono:ui-monospace,SFMono-Regular,Consolas,monospace}
@media (prefers-color-scheme:light){:root{--bg:#f5f1e8;--card:#fffdf8;--ink:#23221f;--mute:#6f6a5f;--line:#e0d9c8;--amber:#a8651a;--teal:#2f7d6d;--violet:#6a58b0;--link:#a8651a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.8 var(--sans);-webkit-text-size-adjust:100%}
a{color:var(--link)}
.wrap{max-width:760px;margin:0 auto;padding:20px 16px 64px}
.nav{position:sticky;top:0;z-index:10;display:flex;gap:8px;justify-content:center;align-items:center;flex-wrap:wrap;padding:10px;background:var(--bg);border-bottom:1px solid var(--line)}
.nav button,.nav select{font:inherit;font-size:.88rem;font-family:var(--mono);color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:6px;padding:6px 12px;cursor:pointer}
.nav button:disabled{opacity:.4;cursor:default}
.day[hidden]{display:none}
header{padding:36px 0 8px}
header .date{font:600 .8rem var(--mono);letter-spacing:.14em;color:var(--amber);text-transform:uppercase}
header h1{margin:.25em 0 .15em;font:700 2rem/1.25 var(--serif)}
header p{margin:0;color:var(--mute);font-size:.9rem}
.hero{margin:20px 0 34px;padding:2px 0 2px 18px;border-left:4px solid var(--amber)}
.hero h2{margin:0 0 6px;font:600 .75rem var(--mono);letter-spacing:.14em;color:var(--amber);text-transform:uppercase}
.hero p{margin:0 0 10px;font-family:var(--serif);font-weight:400;font-size:1.05rem;line-height:1.75}
.hero strong,.hero b{font-weight:600;color:var(--amber)}
.today{margin:0;padding:0;border:0;background:none;font-size:.95rem;color:var(--mute)}
.today::before{content:"今日學到　";font:600 .75rem var(--mono);letter-spacing:.1em;color:var(--teal)}
.newslink{display:inline-block;margin-top:10px;font:.82rem var(--mono)}
h2.sh{margin:34px 0 14px;font:600 .75rem var(--mono);letter-spacing:.14em;color:var(--mute);text-transform:uppercase;padding-bottom:8px;border-bottom:1px solid var(--line)}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:22px 22px 20px;margin:0 0 26px;scroll-margin-top:70px}
.card:target,.card.flash{border-color:var(--amber)}
.card h3{margin:0 0 12px;font:600 1.18rem/1.5 var(--serif)}
.lbl{display:block;margin:0 0 6px;font:600 .68rem var(--mono);letter-spacing:.14em;color:var(--mute);text-transform:uppercase}
.ana{margin:0 0 20px;font-size:.96rem}
.ana strong,.ana b{font-weight:600;color:var(--ink)}
.view,.learn{margin:14px 0 0;padding:6px 0 6px 14px;border:0;border-radius:0;background:none;font-size:.96rem}
.view{border-left:3px solid var(--amber)}
.view .lbl{color:var(--amber)}
.view p{font-family:var(--serif);font-size:1rem}
.learn{border-left:3px solid var(--teal)}
.learn .lbl{color:var(--teal)}
.view p,.learn p{margin:4px 0 0}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px}
.tag{font:600 .7rem var(--mono);color:var(--violet);border:1px solid var(--violet);border-radius:4px;padding:1px 8px;text-decoration:none}
.src{margin:22px 0 0;padding:2px 0 2px 14px;border-left:3px solid var(--line)}
.links{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 0}
.lnk{font:.8rem var(--mono);color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:4px;padding:3px 10px}
.relwrap{margin:14px 0 0;padding:2px 0 2px 14px;border-left:3px solid var(--violet)}
.relwrap .lbl{color:var(--violet)}
.rel{margin:6px 0 0;padding-left:1.2em;font-size:.88rem}
.rel li{margin:.2em 0}
.rel .d{font-family:var(--mono);color:var(--mute);font-variant-numeric:tabular-nums}
.thread{position:relative;background:none;border:0;border-radius:0;padding:0 0 0 22px;margin:0 0 26px;border-left:2px solid var(--line)}
.thread h3{margin:0 0 4px;font:700 1.02rem var(--serif);color:var(--violet)}
.thread .desc{margin:0 0 8px;color:var(--mute);font-size:.86rem}
.thread ol{list-style:none;margin:0;padding:0;font-size:.9rem}
.thread li{position:relative;margin:.35em 0}
.thread li::before{content:"";position:absolute;left:-28px;top:.62em;width:9px;height:9px;border-radius:50%;background:var(--violet)}
footer{margin-top:36px;padding-top:14px;border-top:1px solid var(--line);color:var(--mute);font:.78rem var(--mono)}
:focus-visible{outline:2px solid var(--amber);outline-offset:2px}
@media (max-width:600px){header h1{font-size:1.6rem}.hero p{font-size:1rem}.card{padding:16px 14px 10px}}
/* ---- 手機閱讀模式（≤768px）：卡片預設只顯示主線標籤＋標題，點開才看內文；桌面與無 JS 完全不變 ---- */
.mbtn,.sbtn,.cbtn{display:none}
@media (max-width:768px){
.nav .mbtn{display:inline-block}
.nav{gap:6px;padding:8px 6px}
.nav button,.nav select{padding:6px 8px;font-size:.8rem}
.card.cmp .tags{align-items:center}
.card.cmp .cbtn{display:inline-flex}
.cbtn,.sbtn{align-items:center;justify-content:center;gap:4px;min-width:68px;min-height:40px;padding:0 10px;font:600 .78rem var(--mono);color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:6px;cursor:pointer}
.card.cmp .cbtn{margin-left:auto}
.card.cmp:not(.open)>:not(.tags):not(h3){display:none}
.card.cmp h3{cursor:pointer;margin-bottom:0}
.card.cmp.open h3{margin-bottom:12px}
.card.cmp{margin-bottom:14px;scroll-margin-top:96px}
.hero.cmp:not(.open) p.hv{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.hero.cmp:not(.open) .today{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.hero .hbtn{display:flex;align-items:center;justify-content:center;width:100%;min-height:40px;margin:0 0 10px;font:600 .78rem var(--mono);color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:6px;cursor:pointer}
.thread.cmp:not(.open) ol{display:none}
.thread.cmp h3{cursor:pointer}
.thread.cmp .tbtn{display:inline-flex;align-items:center;justify-content:center;min-height:40px;padding:0 12px;margin:0 0 8px;font:600 .78rem var(--mono);color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:6px;cursor:pointer}
h2.sh.cmp{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:44px;cursor:pointer}
h2.sh.cmp .sbtn{display:inline-flex;min-height:36px}
.sg-hide{display:none!important}
}
.hbtn,.tbtn{display:none}
"""

JS = r"""
(function(){
  var days=[].slice.call(document.querySelectorAll('.day'));
  var dates=days.map(function(d){return d.dataset.date;});   // newest first
  var sel=document.getElementById('sel'),prev=document.getElementById('prev'),next=document.getElementById('next');
  function parse(h){h=decodeURIComponent(h||'');var p=h.split('--');return {d:p[0],a:p[1]?h:null};}
  function show(dt,anchor,push){
    var i=dates.indexOf(dt); if(i<0){i=0;dt=dates[0];anchor=null;}
    days.forEach(function(d,k){d.hidden=(k!==i);});
    sel.value=dt; prev.disabled=(i>=dates.length-1); next.disabled=(i<=0);
    document.title=days[i].dataset.title;
    var want=anchor||dt;
    if(push!==false && location.hash.slice(1)!==want){history.replaceState(null,'','#'+want);}
    var el=anchor&&document.getElementById(anchor);
    if(el){mopen(el);el.scrollIntoView();el.classList.add('flash');setTimeout(function(){el.classList.remove('flash');},1600);}
    else window.scrollTo(0,0);
  }
  sel.addEventListener('change',function(){show(sel.value);});
  prev.addEventListener('click',function(){var i=dates.indexOf(sel.value);if(i<dates.length-1)show(dates[i+1]);});
  next.addEventListener('click',function(){var i=dates.indexOf(sel.value);if(i>0)show(dates[i-1]);});
  window.addEventListener('hashchange',function(){var p=parse(location.hash.slice(1));show(p.d,p.a,false);});
  document.addEventListener('keydown',function(e){if(/SELECT|INPUT|TEXTAREA/.test(e.target.tagName))return;if(e.key==='ArrowLeft')prev.click();if(e.key==='ArrowRight')next.click();});
  /* ---- 手機閱讀模式：精簡／完整、卡片點開、區塊收合（CSS 只在 ≤768px 生效，桌面不受影響） ---- */
  var MQ=window.matchMedia('(max-width:768px)'),MKEY='di-mode',mode='compact';
  try{mode=localStorage.getItem(MKEY)==='full'?'full':'compact';}catch(_){}
  var nav=document.querySelector('.nav'),mbtn=document.createElement('button');
  mbtn.type='button';mbtn.className='mbtn';nav.appendChild(mbtn);
  var tg=[];  // {el, btn, o, c}
  function mk(cls,txt){var b=document.createElement('button');b.type='button';b.className=cls;b.textContent=txt;return b;}
  function paint(t){var o=t.el.classList.contains('open');t.btn.textContent=o?t.c:t.o;t.btn.setAttribute('aria-expanded',o?'true':'false');}
  function setOpen(el,o){el.classList.toggle('open',o);for(var i=0;i<tg.length;i++)if(tg[i].el===el)paint(tg[i]);}
  function flip(el){setOpen(el,!el.classList.contains('open'));}
  function reg(el,btn,o,c){var t={el:el,btn:btn,o:o,c:c};tg.push(t);paint(t);}
  days.forEach(function(day){
    [].forEach.call(day.querySelectorAll('.card'),function(card){
      card.classList.add('cmp');
      var b=mk('cbtn','');card.querySelector('.tags').appendChild(b);reg(card,b,'展開 ▾','收合 ▴');
      b.addEventListener('click',function(e){e.stopPropagation();flip(card);});
      card.querySelector('h3').addEventListener('click',function(){if(MQ.matches)flip(card);});
    });
    var hp=day.querySelector('.hero p');
    if(hp){var hero=hp.parentNode;hero.classList.add('cmp');hp.classList.add('hv');
      var hb=mk('hbtn','');hp.parentNode.insertBefore(hb,hp.nextSibling);reg(hero,hb,'看完整判讀 ▾','收起判讀 ▴');
      hb.addEventListener('click',function(){flip(hero);});}
    [].forEach.call(day.querySelectorAll('.thread'),function(th){
      if(!th.querySelector('ol'))return;
      th.classList.add('cmp');
      var tb=mk('tbtn','');var d=th.querySelector('.desc');th.insertBefore(tb,d?d.nextSibling:th.querySelector('ol'));
      reg(th,tb,'展開 ▾','收合 ▴');
      tb.addEventListener('click',function(){flip(th);});
      th.querySelector('h3').addEventListener('click',function(){if(MQ.matches)flip(th);});
    });
    [].forEach.call(day.querySelectorAll('h2.sh'),function(h){
      var grp=[],n=h.nextElementSibling;
      while(n&&!n.matches('h2.sh')){grp.push(n);n=n.nextElementSibling;}
      h.classList.add('cmp');h._grp=grp;
      var sb=mk('sbtn','收合 ▴');h.appendChild(sb);h._sb=sb;
      h.addEventListener('click',function(e){if(MQ.matches&&!e.target.closest('a'))toggleSec(h);});
    });
  });
  function toggleSec(h,open){
    var closed=open===undefined?!h._closed:!open;h._closed=closed;
    h._grp.forEach(function(x){x.classList.toggle('sg-hide',closed);});
    h._sb.textContent=closed?'展開 ▾':'收合 ▴';h.setAttribute('aria-expanded',closed?'false':'true');
  }
  function applyMode(m,save){
    mode=m;var o=m==='full';
    tg.forEach(function(t){setOpen(t.el,o);});
    [].forEach.call(document.querySelectorAll('h2.sh.cmp'),function(h){toggleSec(h,!(m==='compact'&&/--threads$/.test(h.id)));});
    mbtn.textContent=o?'全部收合':'全部展開';mbtn.setAttribute('aria-pressed',o?'true':'false');
    if(save){try{localStorage.setItem(MKEY,m);}catch(_){}}
  }
  mbtn.addEventListener('click',function(){applyMode(mode==='full'?'compact':'full',true);});
  applyMode(mode,false);
  function mopen(el){   // 用 #錨點 或相關連結跳到某張卡／某個區塊時，自動展開它
    if(!el)return;
    if(el.classList.contains('cmp')&&el.classList.contains('card'))setOpen(el,true);
    if(el.matches&&el.matches('h2.sh.cmp'))toggleSec(el,true);
  }
  var p0=parse(location.hash.slice(1)); show(p0.d||dates[0],p0.a,false);
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a.lnk'); if(!a||e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey)return;
    var w=null; try{w=window.open(a.href,'_blank');}catch(_){w=null;}
    if(w){try{w.opener=null;}catch(_){} e.preventDefault();}
  });
})();
"""

def long_date(d):
    y, m, dd = map(int, d.split("-"))
    return f"{y} 年 {m} 月 {dd} 日 · 週{WEEK[date(y, m, dd).weekday()]}"

def md(d):  # 2026-10-25 -> 10/25
    return f"{int(d[5:7])}/{int(d[8:10])}"

def aid(d, i):
    return f"{d}--{i}"

def load(data_dir):
    with open(os.path.join(data_dir, "threads.json"), encoding="utf-8") as f:
        threads = json.load(f)
    days = []
    for p in sorted(glob.glob(os.path.join(data_dir, "*.json"))):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.json", os.path.basename(p)):
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            d.setdefault("date", os.path.basename(p)[:-5])
            days.append(d)
    days.sort(key=lambda d: d["date"])  # oldest first for linking
    return threads, days

def check(threads, days, news_dir):
    errs = []
    tids = {t["id"] for t in threads}
    seen = set()
    for d in days:
        for k in ("verdict", "learned", "insights"):
            if not d.get(k):
                errs.append(f'{d["date"]}: missing "{k}"')
        for it in d.get("insights", []):
            where = f'{d["date"]} {it.get("id")}'
            for k in ("id", "headline", "analysis", "view", "lesson", "sources"):
                if not it.get(k):
                    errs.append(f"{where}: missing {k}")
            if (d["date"], it.get("id")) in seen:
                errs.append(f"{where}: duplicate id")
            seen.add((d["date"], it.get("id")))
            for t in it.get("threads", []):
                if t not in tids:
                    errs.append(f"{where}: unknown thread {t} (add it to threads.json)")
    if news_dir and os.path.isdir(news_dir):
        known = {}
        for p in glob.glob(os.path.join(news_dir, "*.json")):
            dt = os.path.basename(p)[:-5]
            with open(p, encoding="utf-8") as f:
                n = json.load(f)
            known[dt] = {l["href"] for t in n.get("topics", []) for i in t.get("items", []) for l in i.get("links", [])}
        for d in days:
            ok = set().union(*[v for k, v in known.items() if k <= d["date"]] or [set()])
            if d["date"] not in known:
                errs.append(f'{d["date"]}: no news JSON in {news_dir}')
            for it in d.get("insights", []):
                for s in it.get("sources", []):
                    if s["href"] not in ok:
                        errs.append(f'{d["date"]} {it["id"]}: source not in news JSON: {s["href"]}')
    return errs

def build(threads, days):
    tname = {t["id"]: t["name"] for t in threads}
    flat = [(d["date"], it) for d in days for it in d["insights"]]  # chronological
    def linked(dt, it, earlier=True):
        out = []
        for d2, it2 in flat:
            if (d2 < dt) if earlier else (d2 > dt):
                common = [t for t in it.get("threads", []) if t in it2.get("threads", [])]
                if common:
                    out.append((d2, it2, common))
        return out[-4:][::-1] if earlier else out[:4]

    def rel_li(d2, it2, common):
        return (f'<li><span class="d">{md(d2)}</span> <a href="#{aid(d2, it2["id"])}">{e(it2["headline"])}</a>'
                f'（{e("、".join(tname[c] for c in common))}）</li>')

    def card(d, it):
        dt = d["date"]
        tags = "".join(f'<a class="tag" href="#{aid(dt, "threads")}">{e(tname[t])}</a>' for t in it.get("threads", []))
        links = "".join(f'<a class="lnk" href="{e(s["href"])}" rel="noopener noreferrer">{e(s["title"])} ↗</a>' for s in it["sources"])
        prev = [rel_li(*x) for x in linked(dt, it)]
        prev += [f'<li><span class="d">{md(r["date"])}</span> <a href="{e(r["href"]) if r.get("href") else "#" + aid(r["date"], r["id"])}">{e(r.get("title") or r["id"])}</a></li>'
                 for r in it.get("related", [])]
        later = [rel_li(*x) for x in linked(dt, it, earlier=False)]
        rel = ""
        if prev:
            rel += f'<div class="relwrap"><span class="lbl">RELATED · 關聯（之前）</span><ul class="rel">{"".join(prev)}</ul></div>'
        if later:
            rel += f'<div class="relwrap"><span class="lbl">NEXT · 後續</span><ul class="rel">{"".join(later)}</ul></div>'
        return (f'<article class="card" id="{aid(dt, it["id"])}"><div class="tags">{tags}</div>'
                f'<h3>{e(it.get("icon", ""))} {e(it["headline"])}</h3>'
                f'<span class="lbl">ANALYSIS · 分析</span><p class="ana">{e(it["analysis"])}</p>'
                f'<div class="view"><span class="lbl">MY VIEW · 我的見解</span><p>{e(it["view"])}</p></div>'
                f'<div class="learn"><span class="lbl">LEARNED · 學到什麼</span><p>{e(it["lesson"])}</p></div>'
                f'<div class="src"><span class="lbl">SOURCES · 依據新聞</span><div class="links">{links}</div></div>{rel}</article>')

    def thread_block(dt):
        out = []
        for t in threads:
            steps = [(d2, it) for d2, it in flat if d2 <= dt and t["id"] in it.get("threads", [])]
            if not steps:
                continue
            lis = "".join(f'<li><span class="d">{md(d2)}</span> <a href="#{aid(d2, it["id"])}">{e(it["headline"])}</a></li>' for d2, it in steps)
            out.append(f'<div class="thread"><h3>{e(t["name"])}（{len(steps)}）</h3><p class="desc">{e(t["desc"])}</p><ol>{lis}</ol></div>')
        return "".join(out)

    newest = sorted(days, key=lambda d: d["date"], reverse=True)
    body = []
    for d in newest:
        dt = d["date"]
        title = f"Penguin 每日洞察 · {dt}"
        news = d.get("news_url") or f"https://penguin-yeh.github.io/daily-news/#{dt}"
        body.append(
            f'<div class="day" data-date="{e(dt)}" data-title="{e(title)}" hidden>'
            f'<header><div class="date">{e(long_date(dt))}</div><h1>Penguin 每日洞察</h1>'
            f'<p>從每日新聞統整挑出值得關注的點，寫成判讀、見解與學習</p></header>'
            f'<section class="hero"><h2>今日判讀 · 分析觀點</h2><p>{e(d["verdict"])}</p>'
            f'<div class="today">{e(d["learned"])}</div>'
            f'<a class="newslink lnk" href="{e(news)}" rel="noopener noreferrer">看當天完整新聞統整 ↗</a></section>'
            f'<h2 class="sh">今日洞察（{len(d["insights"])}）</h2>'
            + "".join(card(d, it) for it in d["insights"])
            + f'<h2 class="sh" id="{aid(dt, "threads")}">持續追蹤（截至 {md(dt)}）</h2>{thread_block(dt)}'
            + '<footer>「我的見解」「學到什麼」「今日判讀」為分析觀點；事實與數字皆取自當天新聞統整，原始出處見各卡片連結。</footer></div>')
    html_body = "".join(body).replace(" hidden>", ">", 1)
    opts = "".join(f'<option value="{e(d["date"])}">{e(d.get("label") or d["date"])}</option>' for d in newest)
    nav = (f'<nav class="nav"><button id="prev" type="button">◀ 前一天</button>'
           f'<select id="sel" aria-label="選擇日期">{opts}</select>'
           f'<button id="next" type="button">後一天 ▶</button></nav>')
    return ('<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="color-scheme" content="light dark">'
            f'<title>Penguin 每日洞察 · {e(newest[0]["date"])}</title>'
            '<link rel="icon" href="favicon.svg" type="image/svg+xml">'
            '<link rel="icon" href="favicon-32.png" type="image/png" sizes="32x32">'
            '<link rel="apple-touch-icon" href="apple-touch-icon.png" sizes="180x180">'
            '<link rel="manifest" href="site.webmanifest">'
            f'<style>{CSS}</style></head>'
            f'<body>{nav}<div class="wrap">{html_body}</div><script>{JS}</script></body></html>')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(HERE, "data"))
    ap.add_argument("--news", default="/workspace/daily-news/data")
    ap.add_argument("-o", "--out", default=os.path.join(HERE, "index.html"))
    a = ap.parse_args()
    threads, days = load(a.data)
    if not days:
        sys.exit("no data/YYYY-MM-DD.json found")
    errs = check(threads, days, a.news)
    if errs:
        print("\n".join("ERROR " + x for x in errs)); sys.exit(1)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(build(threads, days))
    print(f"wrote {a.out}  ({len(days)} days: {', '.join(d['date'] for d in days)})")

if __name__ == "__main__":
    main()
