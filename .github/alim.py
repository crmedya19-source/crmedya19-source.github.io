"""Kamu alım ilanları sitesi: ilanlar.json'dan statik sayfalar üretir.

Kullanım: python .github/alim.py ilanlar.json
Çıktı: index.html, alim/**, sitemap.xml, robots.txt
Eski ilanlar alim/veri.json arşivinde tutulur; sayfaları silinmez (Google'da 404 olmasın).
İletişim satırı istenirse ILETISIM ortam değişkeninden okunur.
"""
import datetime, html, json, os, re, sys
from zoneinfo import ZoneInfo

SITE = "https://crmedya19-source.github.io"
PLAY = "https://play.google.com/store/apps/details?id=com.memurmevzuat.rehber"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOW = datetime.datetime.now(ZoneInfo("Europe/Istanbul"))
TODAY = NOW.date()
AYLAR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
MESLEK = {"z": "Zabıta", "f": "İtfaiye", "s": "Sağlık", "p": "Polis/Bekçi", "j": "Jandarma", "o": "Eğitim",
          "i": "İnfaz koruma", "d": "Diyanet", "k": "Adalet", "g": "Belediye/İl idaresi"}


def esc(s):
    return html.escape(str(s or ""), quote=True)


def tr_lower(s):
    return str(s).replace("I", "ı").replace("İ", "i").lower()


def slug(s, n=70):
    s = tr_lower(s)
    for a, b in (("ç", "c"), ("ğ", "g"), ("ı", "i"), ("ö", "o"), ("ş", "s"), ("ü", "u"), ("â", "a"), ("î", "i"), ("û", "u")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:n].rstrip("-") or "ilan"


def il_ad(s):
    s = str(s or "").strip()
    def k(w):
        if "." in w or w.startswith("(") or w in ("TOBB", "ETÜ", "İSKİ", "TÜBA", "HSK", "TRT", "SGK", "PTT", "DMO"):
            return w
        return w[:1] + tr_lower(w[1:])
    return " ".join(k(w) for w in s.split()) if s else ""


def tarih(iso, gun_adi=False):
    try:
        d = datetime.date.fromisoformat(iso)
    except Exception:
        return ""
    t = f"{d.day} {AYLAR[d.month]} {d.year}"
    if gun_adi:
        t += " " + ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"][d.weekday()]
    return t


def kalan(sb):
    if not sb:
        return None
    try:
        return (datetime.date.fromisoformat(sb) - TODAY).days
    except Exception:
        return None


def url_of(it):
    return f"/alim/{slug(it['t'])}-{it['id']}/"


def il_url(il):
    return f"/alim/il/{slug(il)}/"


CSS = """*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#f3f6fb;color:#14213a;line-height:1.55}
a{color:#1d4f91}header{background:linear-gradient(150deg,#1d4f91,#0f2c55);color:#fff;padding:14px 16px}
header .w{display:flex;align-items:center;gap:10px}header a{color:#fff;text-decoration:none;font-weight:700}header img{width:34px;height:34px;border-radius:9px}
header nav{margin-left:auto;font-size:14px}header nav a{font-weight:600;margin-left:12px;opacity:.92}
.w{max-width:760px;margin:0 auto}main{padding:16px}h1{font-size:1.45rem;line-height:1.3;margin:6px 0 10px}h2{font-size:1.12rem;margin:22px 0 8px}
.card{background:#fff;border:1px solid #dbe3ef;border-radius:14px;padding:14px 16px;margin:10px 0}
.li{display:block;background:#fff;border:1px solid #dbe3ef;border-radius:12px;padding:11px 13px;margin:8px 0;text-decoration:none;color:#14213a}
.li b{display:block;font-size:.98rem;line-height:1.35}.li small{color:#5b6b83}
.tag{display:inline-block;font-size:.78rem;font-weight:700;border-radius:20px;padding:2px 9px;margin:4px 4px 0 0;background:#e8eef8;color:#1d4f91}
.r{background:#fde8e6;color:#b42318}.y{background:#fff4d6;color:#8a5a00}.gr{background:#e6f4ea;color:#1e6b34}.gy{background:#eceff3;color:#5b6b83}
dl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:0}dt{color:#5b6b83}dd{margin:0;font-weight:600}
.btn{display:block;text-align:center;font-weight:800;text-decoration:none;border-radius:40px;padding:13px 16px;margin:10px 0}
.b1{background:#ffd166;color:#10294d}.b2{background:#1d4f91;color:#fff}
.cta{background:linear-gradient(150deg,#1d4f91,#0f2c55);color:#fff;border:0}.cta p{color:#d6e4f8;margin:4px 0 0}
.ara{display:flex;gap:8px;flex-wrap:wrap}.ara input,.ara select{flex:1 1 160px;font-size:16px;padding:10px 12px;border:1px solid #c9d4e4;border-radius:10px;background:#fff}
#say:empty{display:none}footer{color:#5b6b83;font-size:.82rem;padding:18px 16px 30px}footer a{color:#5b6b83}.bos{color:#5b6b83;padding:10px 2px}"""

KALAN_JS = ('<script>document.querySelectorAll("[data-sb]").forEach(function(e){var s=e.getAttribute("data-sb");if(!s)return;'
            'var t=new Date();t=new Date(t.getFullYear(),t.getMonth(),t.getDate());var p=s.split("-"),d=new Date(+p[0],p[1]-1,+p[2]);'
            'var k=Math.round((d-t)/864e5);e.className="tag "+(k<0?"gy":k<=3?"r":k<=7?"y":"gr");'
            'e.textContent=k<0?"Süresi doldu":k==0?"Son gün bugün":k==1?"Son gün yarın":k+" gün kaldı";});</script>')


def sayfa(title, desc, path, body, noindex=False):
    can = SITE + path
    rob = '<meta name="robots" content="noindex,follow">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">{rob}
<link rel="canonical" href="{can}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{can}"><meta property="og:image" content="{SITE}/indir/simge.png">
<link rel="icon" href="/indir/simge.png">
<style>{CSS}</style></head><body>
<header><div class="w"><a href="/"><img src="/indir/simge.png" alt=""></a><a href="/">Memur Mevzuat</a>
<nav><a href="/alim/">Alımlar</a><a href="https://play.google.com/store/apps/details?id=com.memurmevzuat.rehber&amp;referrer=utm_source%3Dweb%26utm_medium%3Dalim" rel="noopener">Uygulamayı indir</a></nav></div></header>
<main class="w">{body}</main>
<footer class="w">Bu site resmî bir kurum sitesi değildir; hiçbir kamu kurumuyla bağlantısı yoktur. İlan bilgileri <a href="https://www.ilan.gov.tr" rel="nofollow noopener">ilan.gov.tr</a> (Basın İlan Kurumu) kaynaklıdır ve otomatik derlenir; başvurmadan önce ilanın aslını mutlaka okuyun.<br>
Son güncelleme: {NOW.strftime('%d.%m.%Y %H:%M')} · <a href="/">CRM</a> · <a href="{SITE}/memur-rehberi-web/gizlilik.html">Gizlilik</a></footer>
{KALAN_JS}
</body></html>"""


def rozet(it):
    k = kalan(it.get("sb"))
    if k is None:
        return '<span class="tag gy">Son gün ilanda</span>'
    cls = "gy" if k < 0 else "r" if k <= 3 else "y" if k <= 7 else "gr"
    txt = "Süresi doldu" if k < 0 else "Son gün bugün" if k == 0 else "Son gün yarın" if k == 1 else f"{k} gün kaldı"
    return f'<span class="tag {cls}" data-sb="{esc(it.get("sb"))}">{txt}</span>'


def satir(it):
    alt = " · ".join(x for x in [il_ad(it.get("il")), ("Son gün " + tarih(it["sb"])) if it.get("sb") else ""] if x)
    return (f'<a class="li" href="{url_of(it)}" data-il="{esc(il_ad(it.get("il")))}" data-q="{esc(tr_lower(" ".join([it["t"], it.get("k", ""), il_ad(it.get("il"))])))}">'
            f'<b>{esc(it["t"])}</b><small>{esc(alt)}</small><br>{rozet(it)}</a>')


def aktif(it):
    k = kalan(it.get("sb"))
    if k is not None:
        return k >= 0
    # son günü bilinmeyen ilan: yayından 30 gün sonra listeden düş
    try:
        return (TODAY - datetime.date.fromisoformat(it["d"])).days <= 30
    except Exception:
        return False


def sirala(items):
    return sorted(items, key=lambda i: (i.get("sb") or "9999", i.get("d", ""), i["id"]))


def detay(it, hepsi):
    k = kalan(it.get("sb"))
    il = il_ad(it.get("il"))
    tur = "Akademik personel" if it.get("c") == "akademik" else "Kamu personeli"
    tl = tr_lower(it["t"])
    bas = f"{tarih(it['bb'])} – {tarih(it['sb'])}" if it.get("bb") and it.get("sb") else ""
    dl = [("Kurum", esc(il_ad(it.get("k")) or it.get("k"))), ("İl", esc(il) or "-"), ("Tür", tur), ("Yayın tarihi", tarih(it["d"]))]
    if bas:
        dl.append(("Başvuru tarihleri", bas))
    dl.append(("Son başvuru", (tarih(it["sb"], True) if it.get("sb") else "İlanın aslında yazıyor") + " " + rozet(it)))
    meslek = [MESLEK[c] for c in it.get("p", "") if c in MESLEK]
    tags = "".join(f'<span class="tag">{esc(m)}</span>' for m in meslek)
    if it.get("x") or "iptal" in tl:
        tags += '<span class="tag r">İptal ilanı</span>'
    if "düzeltme" in tl:
        tags += '<span class="tag y">Düzeltme ilanı</span>'
    uyari = ""
    if k is not None and k < 0:
        uyari = '<div class="card" style="border-color:#f3b5ae"><b>Bu ilanın başvuru süresi doldu.</b> Güncel alımlar için <a href="/alim/">tüm kamu alım ilanlarına</a> göz at.</div>'
    nasil = []
    if "sözleşmeli" in tl:
        nasil.append("Sözleşmeli personel alımlarında başvurular çoğunlukla Kariyer Kapısı üzerinden e-Devlet ile yapılır.")
    if it.get("c") == "kamu":
        nasil.append("Kadro sayısı, öğrenim şartı, KPSS puan türü ve taban puanı ilanın aslındaki tabloda yer alır.")
    else:
        nasil.append("Akademik ilanlarda başvuru şekli (şahsen, posta ya da e-posta) ve istenen belgeler üniversiteden üniversiteye değişir.")
    nasil.append("Son gün saatine dikkat et: bazı ilanlarda başvuru son gün öğlen kapanır.")
    ayni_il = [x for x in sirala(hepsi) if x["id"] != it["id"] and il and il_ad(x.get("il")) == il and aktif(x)][:5]
    yakin = [x for x in sirala(hepsi) if x["id"] != it["id"] and x.get("c") == it.get("c") and aktif(x) and x.get("sb")][:5]
    body = f"""<p><a href="/alim/">‹ Tüm alımlar</a></p>
<h1>{esc(it['t'])}</h1>{tags}
{uyari}
<div class="card"><dl>{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in dl)}</dl>
<a class="btn b2" href="{esc(it['u'])}" rel="nofollow noopener" target="_blank">İlanın aslını ilan.gov.tr'de oku</a></div>
<div class="card cta"><b>📲 Yeni alımları kaçırma</b><p>Memur Mevzuat uygulamasında tüm kamu alım ilanları, son başvuru tarihleri ve ilanı arkadaşına gönderme tek yerde. Maaş, zam, izin ve nöbet hesaplama da içinde. Ücretsiz.</p>
<a class="btn b1" href="https://play.google.com/store/apps/details?id=com.memurmevzuat.rehber&amp;referrer=utm_source%3Dweb%26utm_medium%3Dalim" rel="noopener">Uygulamayı Google Play'den indir</a></div>
<h2>Başvurmadan önce</h2><div class="card"><ul>{''.join(f'<li>{esc(n)}</li>' for n in nasil)}</ul></div>"""
    if ayni_il:
        body += f'<h2><a href="{il_url(il)}">{esc(il)}</a> ilindeki diğer alımlar</h2>' + "".join(satir(x) for x in ayni_il)
    if yakin:
        body += "<h2>Son günü yaklaşan diğer alımlar</h2>" + "".join(satir(x) for x in yakin)
    sbt = f" – Son Başvuru {tarih(it['sb'])}" if it.get("sb") else ""
    title = f"{it['t']}{sbt}"
    if len(title) > 95:
        title = title[:92].rstrip() + "…"
    desc = (f"{il_ad(it.get('k')) or it.get('k')} alım ilanı" + (f", {il}" if il else "")
            + (f". Son başvuru: {tarih(it['sb'], True)}." if it.get("sb") else ".") + " Başvuru tarihleri, kalan gün ve ilanın aslı.")
    return sayfa(title, desc, url_of(it), body, noindex=(k is not None and k < -60))


def liste_sayfasi(path, h1, intro, items, title, desc, filtre=True, ek=""):
    ils = sorted({il_ad(i.get("il")) for i in items if i.get("il")})
    f = ""
    if filtre and len(items) > 8:
        f = ('<div class="ara"><input id="q" type="search" placeholder="Ara: kurum, kadro…" aria-label="Ara">'
             '<select id="il" aria-label="İl"><option value="">Tüm iller</option>' + "".join(f"<option>{esc(i)}</option>" for i in ils) + "</select></div>"
             '<p id="say" class="bos"></p>'
             '<script>(function(){var q=document.getElementById("q"),s=document.getElementById("il"),n=document.getElementById("say");'
             'function lw(x){return x.replace(/I/g,"ı").replace(/İ/g,"i").toLowerCase();}'
             'function f(){var v=lw(q.value.trim()),il=s.value,c=0;document.querySelectorAll("#ls .li").forEach(function(e){'
             'var dq=e.getAttribute("data-q");var ok=v.split(/\\s+/).every(function(w){return !w||dq.indexOf(w)>=0||(w.length>4&&dq.indexOf(w.slice(0,-2))>=0);})&&(!il||e.getAttribute("data-il")==il);e.style.display=ok?"":"none";if(ok)c++;});'
             'n.textContent=(v||il)?c+" ilan":"";}q.oninput=f;s.onchange=f;})();</script>')
    lst = "".join(satir(i) for i in items) or '<p class="bos">Şu an bu bölümde başvurusu açık ilan yok.</p>'
    body = f'<h1>{esc(h1)}</h1><p>{intro}</p>{f}<div id="ls">{lst}</div>{ek}'
    body += ('<div class="card cta"><b>📲 Yeni alımları kaçırma</b><p>Memur Mevzuat: kamu alım ilanları ve son başvuru tarihleri, '
             'maaş, zam, nöbet ve izin hesaplama tek uygulamada. Ücretsiz.</p><a class="btn b1" href="https://play.google.com/store/apps/details?id=com.memurmevzuat.rehber&amp;referrer=utm_source%3Dweb%26utm_medium%3Dalim" rel="noopener">Uygulamayı Google Play\'den indir</a></div>')
    return sayfa(title, desc, path, body)


def norm(x):
    # yalnızca saat/geri sayım farkı varsa aynı say (gereksiz commit olmasın)
    x = re.sub(r"Son güncelleme: [0-9.: ]+", "", x or "")
    return re.sub(r'(data-sb="[^"]*">)[^<]*<', r"\1<", x)


def yaz(rel, s):
    rel = rel.strip("/")
    p = os.path.join(ROOT, rel) if rel.endswith((".xml", ".txt")) else os.path.join(ROOT, rel, "index.html")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    if old is not None and norm(old) == norm(s):
        return 0
    open(p, "w", encoding="utf-8").write(s)
    return 1


def main():
    src = json.load(open(sys.argv[1], encoding="utf-8"))
    arsiv_p = os.path.join(ROOT, "alim", "veri.json")
    try:
        arsiv = json.load(open(arsiv_p, encoding="utf-8"))
    except Exception:
        arsiv = {}
    for it in src.get("items", []):
        if not it.get("id") or not it.get("t"):
            continue
        it = dict(it)
        it["ilk"] = arsiv.get(it["id"], {}).get("ilk") or TODAY.isoformat()
        arsiv[it["id"]] = it
    sinir = (TODAY - datetime.timedelta(days=400)).isoformat()
    arsiv = {k: v for k, v in arsiv.items() if v.get("d", "") >= sinir}
    hepsi = list(arsiv.values())
    degisen = 0
    for it in hepsi:
        degisen += yaz(url_of(it), detay(it, hepsi))
    kamu = sirala([i for i in hepsi if i.get("c") == "kamu" and aktif(i)])
    akad = sirala([i for i in hepsi if i.get("c") == "akademik" and aktif(i)])
    ay = f"{AYLAR[TODAY.month]} {TODAY.year}"
    degisen += yaz("/alim/", liste_sayfasi(
        "/alim/", f"Kamu Alım İlanları {ay}",
        f"Başvurusu açık <b>{len(kamu)}</b> kamu personeli alım ilanı, son başvuru tarihine göre sıralı. Liste her gün ilan.gov.tr'den güncellenir.",
        kamu, f"Kamu Alım İlanları {ay} – Son Başvuru Tarihleri",
        f"Başvurusu açık {len(kamu)} kamu personeli alım ilanı: sözleşmeli personel, memur, zabıta, işçi alımları ve son başvuru tarihleri.",
        ek=f'<h2>Akademik ilanlar</h2><p><a href="/alim/akademik/">Başvurusu açık {len(akad)} akademik personel ilanı ›</a></p>'))
    degisen += yaz("/alim/akademik/", liste_sayfasi(
        "/alim/akademik/", f"Akademik Personel İlanları {ay}",
        f"Üniversitelerin başvurusu açık <b>{len(akad)}</b> öğretim üyesi, öğretim görevlisi ve araştırma görevlisi ilanı.",
        akad, f"Akademik Personel İlanları {ay} – Üniversite Alımları",
        f"Başvurusu açık {len(akad)} akademik personel ilanı: öğretim üyesi, öğretim görevlisi, araştırma görevlisi alımları ve son başvuru tarihleri."))
    il_say = {}
    for it in kamu + akad:
        il = il_ad(it.get("il"))
        if il:
            il_say.setdefault(il, []).append(it)
    for il, lst in il_say.items():
        degisen += yaz(il_url(il), liste_sayfasi(
            il_url(il), f"{il} Kamu Personel Alımları", f"{il} ilinde başvurusu açık <b>{len(lst)}</b> kamu ve akademik personel ilanı.",
            sirala(lst), f"{il} Kamu Personel Alımları {ay}",
            f"{il} ilindeki güncel kamu personeli ve akademik personel alım ilanları, son başvuru tarihleri.", filtre=False))
    # artık açık ilanı kalmayan illerin eski sayfaları: "açık ilan yok" olarak güncelle (URL kalsın)
    il_dir = os.path.join(ROOT, "alim", "il")
    aktif_slug = {slug(i) for i in il_say}
    if os.path.isdir(il_dir):
        for sl in os.listdir(il_dir):
            if sl in aktif_slug or not os.path.isfile(os.path.join(il_dir, sl, "index.html")):
                continue
            eski = open(os.path.join(il_dir, sl, "index.html"), encoding="utf-8").read()
            m = re.search(r"<h1>(.*?) Kamu Personel Alımları</h1>", eski)
            il = html.unescape(m.group(1)) if m else sl.capitalize()
            degisen += yaz(f"/alim/il/{sl}/", liste_sayfasi(
                f"/alim/il/{sl}/", f"{il} Kamu Personel Alımları",
                f"{il} ilinde şu an başvurusu açık kamu ilanı yok. Tüm illerdeki açık ilanlar için <a href=\"/alim/\">kamu alım ilanları</a> sayfasına bak.",
                [], f"{il} Kamu Personel Alımları {ay}",
                f"{il} ilindeki kamu personeli alım ilanları ve son başvuru tarihleri.", filtre=False))
    yakin = [i for i in kamu if i.get("sb")][:8]
    ilet = os.environ.get("ILETISIM", "").strip()
    ilet_html = f'<br>İletişim: <a href="mailto:{esc(ilet)}">{esc(ilet)}</a>' if ilet else ""
    ana = f"""<div class="card cta" style="text-align:center"><img src="/indir/simge.png" alt="" style="width:84px;height:84px;border-radius:20px">
<h1 style="color:#fff;margin:10px 0 4px">Memur Mevzuat Rehberi</h1><p>Kamu alım ilanları, nöbet ücreti, zam, maaş ve izin hesaplama, dilekçe örnekleri. Ücretsiz Android uygulaması.</p>
<a class="btn b1" href="https://play.google.com/store/apps/details?id=com.memurmevzuat.rehber&amp;referrer=utm_source%3Dweb%26utm_medium%3Dana" rel="noopener">Google Play'den indir</a></div>
<h2>Son günü yaklaşan kamu alımları</h2>{''.join(satir(i) for i in yakin) or '<p class="bos">Şu an listelenecek ilan yok.</p>'}
<a class="btn b2" href="/alim/">Tüm kamu alım ilanları ({len(kamu)}) ›</a>
<h2>İllere göre alımlar</h2><p>{' · '.join(f'<a href="{il_url(i)}">{esc(i)}</a>' for i in sorted(il_say, key=lambda x: (-len(il_say[x]), x))[:20])}</p>
<h2>Geliştirici</h2><div class="card"><b>CRM</b> · Android uygulamaları<br><a href="{PLAY}">Memur Mevzuat Rehberi – Google Play</a>{ilet_html}</div>"""
    degisen += yaz("/", sayfa("Memur Mevzuat Rehberi – Kamu Alım İlanları, Maaş ve İzin Hesaplama",
                              "Güncel kamu alım ilanları ve son başvuru tarihleri. Memur maaş, zam, nöbet ücreti ve izin hesaplama uygulaması.", "/", ana))
    json.dump(arsiv, open(arsiv_p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    urls = [("/", None, "daily"), ("/alim/", None, "daily"), ("/alim/akademik/", None, "daily"), ("/indir/", None, "monthly")]
    urls += [(il_url(i), None, "daily") for i in sorted(il_say)]
    for it in sorted(hepsi, key=lambda x: x["id"]):
        k = kalan(it.get("sb"))
        if k is not None and k < -60:
            continue
        urls.append((url_of(it), it.get("ilk") or it.get("d"), "weekly"))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm, cf in urls:
        sm.append(f"<url><loc>{SITE}{esc(u)}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + f"<changefreq>{cf}</changefreq></url>")
    sm.append("</urlset>")
    yaz("sitemap.xml", "\n".join(sm) + "\n")
    yaz("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"ilan: {len(hepsi)} (kamu açık {len(kamu)}, akademik açık {len(akad)}), il sayfası: {len(il_say)}, değişen sayfa: {degisen}")


if __name__ == "__main__":
    main()
