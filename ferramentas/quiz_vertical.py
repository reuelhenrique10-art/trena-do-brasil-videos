"""Quiz de contornos em pe. Le PASTA/quiz_config.py (VOZ, INTRO, ESTADOS, FIM, CAPA).
python3 quiz_vertical.py voz | teste saida.png | tudo saida.mp4 | capa capa.png"""
import sys
from comum_vertical import *
sys.path.insert(0, PASTA)
from multiprocessing import Pool
from quiz_config import VOZ, INTRO, ESTADOS, FIM, CAPA, SEG
NOMES = {r['uf']: r['nome'] for r in csv.DictReader(open(PASTA+'/dados/estados.csv', encoding='utf-8-sig'))}
CORN = {'FÁCIL': TE, 'MÉDIO': AM, 'DIFÍCIL': (255,145,70), 'IMPOSSÍVEL': (239,90,80)}
geo = carrega_geo(); YF = 800          # centro do contorno
def aneis():
    out = {}
    for f in json.load(open(PASTA+'/dados/uf.geojson'))['features']:
        g = f['geometry']; ps = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
        R = [np.array([q[:2] for q in p[0]], float) for p in ps]; ar = [abs(np.sum(r[:-1,0]*r[1:,1]-r[1:,0]*r[:-1,1])) for r in R]
        out[f['properties']['sigla']] = [r for r, a in zip(R, ar) if a > .01*max(ar)]
    return out
A = aneis()
def caminho(uf, cx, cy, w, h):
    T = np.concatenate(A[uf]); k = math.cos(math.radians(T[:,1].mean())); p = skia.Path()
    x0, x1, y0, y1 = T[:,0].min()*k, T[:,0].max()*k, T[:,1].min(), T[:,1].max(); z = min(w/(x1-x0), h/(y1-y0))
    for r in A[uf]:
        for i, (x, y) in enumerate(r): (p.moveTo if i == 0 else p.lineTo)(cx+(x*k-(x0+x1)/2)*z, cy-(y-(y0+y1)/2)*z)
        p.close()
    return p
GR = {u: caminho(u, XC, YF, 780, 700) for u in A}
def contorno(cv, u, c, a=1, z=1):
    cv.save(); cv.translate(XC, YF); cv.scale(z, z); cv.translate(-XC, -YF)
    cv.drawPath(GR[u], tinta(c, a)); cv.drawPath(GR[u], traco(BR, 7, a)); cv.restore()
def brasil(cv, us, a):
    z = 19.5; cv.save(); cv.translate(XC+54.2*K*z, YF-14.3*z); cv.scale(z, z)
    for u, p in geo.items(): cv.drawPath(p, tinta(AM if u in us else TERRA, a)); cv.drawPath(p, traco(DIVISA, 2/z, a))
    cv.restore()
def quadro(cv, c, t):
    cv.clear(cor(FUNDO)); k = c['tipo']; d = c['q']/FPS
    if k == 'texto':
        us = [u for u, *_ in ESTADOS]
        if c.get('fundo') == 'brasil': brasil(cv, us[:1+int(t/.7)] if len(c['texto']) > 1 else us, 1)
        else:      # contornos passando, sem dar as respostas
            v = [u for u in ('RS','SP','AM','CE','PA','MT','RJ','GO','MA') if u not in us]; contorno(cv, v[(int(t/.55)+c.get('giro', 0)) % len(v)], (58,80,97))
            f = skia.Font(TX, 380); escreve(cv, '?', XC, YF+135, f, AM, 1, 24, True)
        L = c['texto']; linhas(cv, L[0], 250, 84, BR, 1, TX, borda=10)
        if len(L) > 1: linhas(cv, L[1], 1290-60*L[1].count('\n'), 76, AM, 1, TX, borda=12)
    else:
        cr = CORN[c['nivel']]; topo = f"{c['n']} de {c['total']}"; f = skia.Font(TB, 46); w = f.measureText(topo); wn = f.measureText(c['nivel'])
        x = XC-(w+wn+90)/2; escreve(cv, topo, x, 225, f, CINZA); cv.drawRoundRect(skia.Rect.MakeXYWH(x+w+40, 178, wn+50, 64), 32, 32, tinta(cr)); escreve(cv, c['nivel'], x+w+65, 225, f, FUNDO)
        if k == 'resposta':
            e = suave(t/.25); m = d*.5; q = suave((t-m)/.35)
            if q < 1: contorno(cv, c['uf'], [a+(b-a)*e for a, b in zip((58,80,97), AM)], 1-q, 1+.05*math.sin(math.pi*min(1, t/.4)))
            if q > 0: brasil(cv, [c['uf']], q)
            escreve(cv, NOMES[c['uf']], XC, 365, cabe(NOMES[c['uf']], TX, 124, X1-X0), AM, e, 12, True); a = suave((t-m*.6)/.3); l1, l2 = c['texto'].split('\n'); linhas(cv, l1, 1300, 92, AM, a, TX, borda=12); linhas(cv, l2, 1368, 48, BR, a, TB, borda=12)
        else:
            contorno(cv, c['uf'], (58,80,97), 1, 1 if k == 'tempo' else .9+.1*suave(t/.35)); escreve(cv, 'Que estado é este?', XC, 355, cabe('Que estado é este?', TX, 92, X1-X0), BR, 1, 12, True)
            r = SEG-t if k == 'tempo' else SEG; cy, R = 1305, 95; ret = skia.Rect.MakeLTRB(XC-R, cy-R, XC+R, cy+R)
            if k == 'tempo':
                cv.drawCircle(XC, cy, R+14, tinta(FUNDO)); cv.drawArc(ret, -90, 360, False, traco((44,58,70), 22)); cv.drawArc(ret, -90, 360*r/SEG, False, traco(cr, 22))
                s = str(max(1, math.ceil(r-1e-6))); escreve(cv, s, XC, cy+42, skia.Font(TX, 118), BR, 1, 0, True)
    if c.get('leg'): legenda(cv, c['leg'], t)
    marca(cv)
def cenas():
    L = [dict(tipo='texto', **x) for x in INTRO]
    for i, (u, nv, perg, resp, txt) in enumerate(ESTADOS):
        b = dict(uf=u, nivel=nv, n=i+1, total=len(ESTADOS)); L += [dict(b, tipo='pergunta', fala=perg), dict(b, tipo='tempo'), dict(b, tipo='resposta', fala=resp, texto=txt)]
    return L+[dict(tipo='texto', **x) for x in FIM]
def bip(fr, d, v, r=24000): t = np.arange(int(r*d))/r; return v*np.sin(2*np.pi*fr*t)*np.exp(-t*7/d)
def voz():
    import soundfile as sf
    C, out, r, T = cenas(), [], 24000, 0
    for c in C:
        if c['tipo'] == 'tempo':
            a = np.zeros(SEG*r); c['q'] = SEG*FPS
            for s in range(SEG): b = bip(880 if s == SEG-1 else 620, .12, .16); a[s*r:s*r+len(b)] += b
        else:
            v, r, c['leg'] = falar(c['fala'], VOZ, c.get('vel', 1.08)); c['q'] = math.ceil((len(v)/r+c.get('pausa', {'resposta': .4, 'pergunta': .1}.get(c['tipo'], .22)))*FPS)
            a = np.concatenate([v, np.zeros(2*r)])[:c['q']*r//FPS]
            if c['tipo'] == 'resposta':
                for j, fq in enumerate((784, 1047)): b = bip(fq, .3, .07); i0 = int(j*.1*r); a[i0:i0+len(b)] += b
        out.append(a); T += c['q']/FPS; print(f"{T-c['q']/FPS:5.1f}s {c['q']/FPS:4.1f}s", c['tipo'], escrito(c.get('fala', '')))
    sf.write(PASTA+'/tts/voz.wav', np.concatenate(out), r); json.dump(C, open(PASTA+'/tts/cenas.json', 'w'), ensure_ascii=False); print('duracao (s):', round(T, 1))
def faz(a): i, c = a; o = f'{PASTA}/cenas/{i:03d}.mp4'; codifica(o, c['q'], lambda cv, j: quadro(cv, c, j/FPS)); return o
def capa(arq):
    s = skia.Surface(W, H)
    with s as cv:
        cv.clear(cor(FUNDO)); p = caminho(CAPA['uf'], W/2, 960, 900, 1250); cv.drawPath(p, tinta((58,80,97))); cv.drawPath(p, traco((150,168,182), 9)); y = 700
        for txt, z, cr in CAPA['linhas']: f = cabe(txt, TX, z, 840); y += f.getSize()*.92; escreve(cv, txt, W/2, y, f, cr, 1, 30, True); y += 26
    s.makeImageSnapshot().save(arq, skia.kPNG)
if __name__ == '__main__':
    o = sys.argv[1]; C = json.load(open(PASTA+'/tts/cenas.json')) if o in ('teste', 'tudo') else None
    if o == 'voz': voz()
    elif o == 'capa': capa(sys.argv[2])
    elif o == 'teste':
        from PIL import Image
        I = []
        for c in C:
            for x in ((.35, .9) if c['tipo'] == 'resposta' else (.6,)):
                s = skia.Surface(W, H)
                with s as cv: quadro(cv, c, c['q']/FPS*x)
                I.append(imagem(s).resize((360, 640)))
        im = Image.new('RGB', (360*8, 640*math.ceil(len(I)/8)))
        for k, m in enumerate(I): im.paste(m, (360*(k % 8), 640*(k//8)))
        im.save(sys.argv[2])
    else:
        os.makedirs(PASTA+'/cenas', exist_ok=True)
        with Pool(os.cpu_count()) as p: L = p.map(faz, list(enumerate(C)), chunksize=1)
        junta(L, PASTA+'/tts/voz.wav', sys.argv[2]); print(sys.argv[2])
