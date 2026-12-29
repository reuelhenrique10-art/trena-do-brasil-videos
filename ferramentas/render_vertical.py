"""Video em pe com mapa. Le PASTA/projeto.py (TITULO, B, MODOS, CAPA).
python3 render_vertical.py voz | teste saida.png | tudo saida.mp4 | capa capa.png
Cada cena de B: fala + planos. A cena e dividida em partes iguais entre os planos (ou use 'corte': fracoes)."""
import sys
from comum_vertical import *
sys.path.insert(0, PASTA)
from multiprocessing import Pool
from projeto import B, MODOS, CAPA, VOZ
YC = 960                      # centro do mapa na tela
geo = carrega_geo()
S = {n: np.array([fn(m) for m in M], float) for n, fn in MODOS.items()}
P = np.array([[m[3]*K, -m[2]] for m in M])
PL = [(i, j, p) for i, b in enumerate(B) for j, p in enumerate(b['planos'])]
def mapa(cv, a, b, t, dur, e):
    c0, c1 = a['camera'], b['camera']; zh = c0[2]*(c1[2]/c0[2])**e*(1-.05*t/dur)
    lon, lat = c0[0]+(c1[0]-c0[0])*e, c0[1]+(c1[1]-c0[1])*e; z = H/zh
    X = lambda x: XC+(x-lon*K)*z; Y = lambda y: YC+(y+lat)*z
    e0, e1 = a.get('estados', {}), b.get('estados', {})
    cv.save(); cv.translate(XC-lon*K*z, YC+lat*z); cv.scale(z, z)
    for u, p in geo.items():
        q = (1-e)*(u in e0)+e*(u in e1); cv.drawPath(p, tinta([x+(y-x)*q for x, y in zip(TERRA, (62,84,102))]))
    for p in geo.values(): cv.drawPath(p, traco(DIVISA, 2.2/z))
    for u in e1: cv.drawPath(geo[u], traco((235,240,244), 4/z, e*.9))
    cv.restore()
    s0 = S[a.get('modo', 'cinza')]; st = s0+(S[b.get('modo', 'cinza')]-s0)*e; r = 2.6*(42/zh)**.45
    sx, sy = X(P[:,0]), Y(P[:,1]); on = (sx > -9) & (sx < W+9) & (sy > -9) & (sy < H+9)
    for i in np.where(on)[0]: cv.drawCircle(sx[i], sy[i], r*st[i][3], tinta(st[i]))
    if zh > 3:
        k = 9
        for c in CAP: cv.drawRect(skia.Rect.MakeXYWH(X(c[3]*K)-k/2, Y(-c[2])-k/2, k, k), tinta(BR, .8))
    q = suave((t-.35)/.7); lab = {}
    for n, u, d in b.get('linhas', []):
        m, g = IDX[(n, u)], CAPN[d]; ax, ay, bx, by = X(m[3]*K), Y(-m[2]), X(g[3]*K), Y(-g[2])
        cv.drawLine(ax, ay, ax+(bx-ax)*q, ay+(by-ay)*q, traco(AM, 9, StrokeCap=skia.Paint.kRound_Cap))
        lab[n] = (ax, ay, bx, by, 1); lab[d] = (bx, by, ax, ay, q)
    for n, u in b.get('pontos', []): m = IDX[(n, u)]; x, y = X(m[3]*K), Y(-m[2]); lab.setdefault(n, (x, y, x, y-99, 1))
    f = skia.Font(TB, 46)
    for n, (x, y, ox, oy, v) in lab.items():
        cap = n in CAPN; cv.drawCircle(x, y, 19, tinta(BR, e*v)); cv.drawCircle(x, y, 12, tinta(TE if cap else VERM, e*v))
        # rotulo para cima ou para baixo do ponto, longe da linha, dentro da area segura
        lw = f.measureText(n); tx = max(X0, min(x-lw/2, X1-lw)); ty = y+66 if y >= oy else y-34
        escreve(cv, n, tx, ty, f, BR, e*v, 12)
    for txt, lo, la in b.get('rotulos', []): escreve(cv, txt, X(lo*K), Y(-la), skia.Font(TB, 40), CINZA, e, 10, True)
def trena(cv, b, t):
    "regua em pe: marcas = [(km, linha1, linha2, cor)]"
    d = b['trena']; y0, y1, x = 700, 1330, 190; mx = d['max']; e = suave(t/.9); py = lambda k: y0+(y1-y0)*k/mx
    cv.drawRoundRect(skia.Rect.MakeLTRB(x-70, y0-26, x+30, y0+(y1-y0)*e+26), 14, 14, tinta(AM))
    for i in range(0, mx//d['passo']+1):
        k = i*d['passo']; g = i % d['cheio'] == 0
        if py(k) <= y0+(y1-y0)*e+1:
            cv.drawLine(x+30-(44 if g else 22), py(k), x+30, py(k), traco(FUNDO, 5 if g else 3))
            if g: ff = skia.Font(TB, 26); escreve(cv, str(k), x-62, py(k)+9, ff, FUNDO)
    for i, (k, l1, l2, c) in enumerate(d['marcas']):
        a = suave((t-.5-.35*i)/.4); y = py(k)
        cv.drawLine(x+30, y, x+110, y, traco(c, 7, a)); cv.drawCircle(x+110, y, 13, tinta(c, a))
        escreve(cv, l1, x+145, y+4, cabe(l1, TB, 50, X1-x-145), BR, a); escreve(cv, l2, x+145, y+54, skia.Font(TB, 42), c, a)
    if 'vazio' in d:
        k0, k1, txt = d['vazio']; a = suave((t-1.3)/.5)
        cv.drawRoundRect(skia.Rect.MakeLTRB(x+110, py(k0), X1, py(k1)), 16, 16, traco(CINZA, 4, a, PathEffect=skia.DashPathEffect.Make([16, 14], 0)))
        escreve(cv, txt, (x+110+X1)/2, (py(k0)+py(k1))/2+16, skia.Font(TB, 46), CINZA, a, 0, True)
def painel(cv, y0, y1, a=.94):
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, y1), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [cor(FUNDO, a), cor(FUNDO, 0)])))
def topo(cv, b, al, dy=0):
    "titulo branco no alto, numero amarelo e texto pequeno"
    y = 240
    if b.get('titulo'): y = linhas(cv, b['titulo'], y, 70, BR, 1, borda=10)
    if b.get('numero'):
        f = cabe(b['numero'], TX, 190, X1-X0); y += f.getSize()*.72-30; escreve(cv, b['numero'], XC, y+dy, f, AM, al, 14, True); y += 64
    if b.get('texto'): linhas(cv, b['texto'], y, 46, BR, al, TM, borda=10)
def quadro(cv, n, t, dur, leg, tc):
    i, j, b = PL[n]; a = PL[n-1][2] if n else b; e = suave(t/.8) if n else 1
    cv.clear(cor(FUNDO))
    if 'trena' in b: trena(cv, b, t)
    else:
        if 'trena' in a: a = b; e = suave(t/.4)
        mapa(cv, a, b, t, dur, e if a is not b else 1); painel(cv, 430, 640)
        cv.drawRect(skia.Rect.MakeLTRB(0, 1360, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1360), (0, 1620)], [cor(FUNDO, 0), cor(FUNDO, .97)])))
    ant = PL[n-1][2] if n else {}; igual = n == 0 or ant.get('numero') == b.get('numero')
    al = 1 if igual else suave((t-.1)/.35); topo(cv, b, al, (1-al)*24)
    legenda(cv, leg, tc); marca(cv)
def tempos():
    "[(plano, inicio na cena, quadros, cena)]"
    V = json.load(open(PASTA+'/tts/voz.json')); out, n = [], 0
    for i, b in enumerate(B):
        q, k = V[i]['q'], len(b['planos']); c = [0]+[round(q*x) for x in b.get('corte', [(x+1)/k for x in range(k-1)])]+[q]
        for j in range(k): out.append((n, c[j], c[j+1]-c[j], i)); n += 1
    return out, V
def faz(a):
    n, ini, q, i = a; leg = json.load(open(PASTA+'/tts/voz.json'))[i]['leg']; o = f'{PASTA}/cenas/{n:03d}.mp4'
    codifica(o, q, lambda cv, f: quadro(cv, n, f/FPS, q/FPS, leg, (ini+f)/FPS)); return o
def voz():
    import soundfile as sf
    out, V, T = [], [], 0
    for b in B:
        a, r, leg = falar(b['fala'], VOZ, b.get('vel', 1.08)); q = math.ceil((len(a)/r+b.get('pausa', .22))*FPS)
        out.append(np.concatenate([a, np.zeros(2*r)])[:q*r//FPS]); V.append(dict(q=q, leg=leg)); T += q/FPS
        print(f'{T-q/FPS:5.1f}s {q/FPS:4.1f}s', escrito(b['fala']))
    sf.write(PASTA+'/tts/voz.wav', np.concatenate(out), r); json.dump(V, open(PASTA+'/tts/voz.json', 'w'), ensure_ascii=False)
    print('duracao (s):', round(T, 1), '| plano mais longo (s):', max(x[2] for x in tempos()[0])/FPS)
def capa(arq):
    s = skia.Surface(W, H); c = CAPA; b = c['plano']
    with s as cv:
        cv.clear(cor(FUNDO)); mapa(cv, b, b, 9, 1e9, 1); cv.drawRect(skia.Rect.MakeWH(W, H), tinta(FUNDO, .45))
        y = 700
        for txt, z, cr in c['linhas']:
            f = cabe(txt, TX, z, 840); y += f.getSize()*.92; escreve(cv, txt, W/2, y, f, cr, 1, 26, True); y += 26
    s.makeImageSnapshot().save(arq, skia.kPNG)
if __name__ == '__main__':
    o = sys.argv[1]
    if o == 'voz': voz()
    elif o == 'capa': capa(sys.argv[2])
    elif o == 'teste':
        from PIL import Image
        T, V = tempos(); I = []
        for n, ini, q, i in T:
            s = skia.Surface(W, H)
            with s as cv: quadro(cv, n, q/FPS*.85, q/FPS, V[i]['leg'], (ini+q*.85)/FPS)
            I.append(imagem(s).resize((360, 640)))
        im = Image.new('RGB', (360*8, 640*math.ceil(len(I)/8)))
        for k, m in enumerate(I): im.paste(m, (360*(k % 8), 640*(k//8)))
        im.save(sys.argv[2])
    else:
        os.makedirs(PASTA+'/cenas', exist_ok=True); T, V = tempos()
        with Pool(os.cpu_count()) as p: A = p.map(faz, T, chunksize=1)
        junta(A, PASTA+'/tts/voz.wav', sys.argv[2]); print(sys.argv[2])
