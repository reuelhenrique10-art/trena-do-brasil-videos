"""Partes comuns dos videos em pe (1080x1920): texto, mapa, voz, legenda e montagem.
Area segura do TikTok: x de 40 a 930, y de 160 a 1540."""
import json, math, os, re, subprocess
from base import *
import numpy as np, skia
W, H, FPS = 1080, 1920, 30
X0, X1, Y0, Y1 = 50, 920, 175, 1530      # area segura com folga
XC = (X0+X1)//2                          # centro da area segura
YLEG = 1475                              # linha da legenda
AM, TE, VERM, CINZA, BR = (255,194,46), (62,201,176), (239,108,87), (138,154,167), (255,255,255)
FUNDO, TERRA, DIVISA = (16,24,32), (36,50,62), (96,114,130)

# ---------- texto ----------
def tipo(peso):
    p = f'/usr/share/fonts/opentype/inter/Inter-{peso}.otf'
    return skia.Typeface.MakeFromFile(p) if os.path.exists(p) else skia.Typeface('DejaVu Sans', skia.FontStyle.Bold())
TB, TM, TX = tipo('Bold'), tipo('Medium'), tipo('ExtraBold')
cor = lambda c, a=1: skia.Color(int(c[0]), int(c[1]), int(c[2]), int(255*max(0, min(1, a))))
tinta = lambda c, a=1, **k: skia.Paint(AntiAlias=True, Color=cor(c, a), **k)
traco = lambda c, w, a=1, **k: tinta(c, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kRound_Join, **k)
def suave(t): t = max(0, min(1, t)); return t*t*(3-2*t)
def cabe(txt, tf, t, larg):
    while skia.Font(tf, t).measureText(txt) > larg: t -= 2
    return skia.Font(tf, t)
def escreve(cv, txt, x, y, f, c, a=1, borda=0, meio=False):
    if meio: x -= f.measureText(txt)/2
    if borda: cv.drawString(txt, x, y, f, traco(FUNDO, borda, a))
    cv.drawString(txt, x, y, f, tinta(c, a))
def linhas(cv, txt, y, z, c, a=1, tf=TB, larg=X1-X0, borda=0, passo=1.16):
    "linhas centradas; todas com o mesmo tamanho; devolve o y seguinte"
    L = txt.split('\n'); z = min(cabe(l, tf, z, larg).getSize() for l in L)
    for l in L: escreve(cv, l, XC, y, skia.Font(tf, z), c, a, borda, True); y += z*passo
    return y
def marca(cv): escreve(cv, 'TRENA DO BRASIL', XC, 1575, skia.Font(TB, 24), CINZA, 1, 0, True)
def imagem(s):
    from PIL import Image
    return Image.fromarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB')

# ---------- numeros ----------
_U = 'zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove'.split()
_D = '_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa'.split()
_C = '_ cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos'.split()
def extenso(n, fem=False):
    "0 a 9999 por extenso"
    if n < 20: r = _U[n]; return {'um': 'uma', 'dois': 'duas'}.get(r, r) if fem else r
    if n < 100: return _D[n//10]+(' e '+extenso(n % 10, fem) if n % 10 else '')
    if n == 100: return 'cem'
    if n < 1000: c = _C[n//100]; c = c.replace('tos', 'tas') if fem else c; return c+(' e '+extenso(n % 100, fem) if n % 100 else '')
    m = 'mil' if n < 2000 else extenso(n//1000, fem)+' mil'; r = n % 1000
    return m+('' if not r else (' e ' if r < 100 or r % 100 == 0 else ' ')+extenso(r, fem))
milhar = lambda n: f'{n:,}'.replace(',', '.')
def N(v, casas=0, fem=False):
    "numero da conta -> '{327|trezentos e vinte e sete}': esquerda vai na legenda, direita vai na voz"
    if casas: s = f'{v:.1f}'; a, b = s.split('.'); return '{%s,%s|%s vírgula %s}' % (a, b, extenso(int(a)), extenso(int(b)))
    n = round(v); return '{%s|%s}' % (milhar(n), extenso(n, fem))
falado = lambda t: re.sub(r'\{[^|]*\|([^}]*)\}', r'\1', t)
escrito = lambda t: re.sub(r'\{([^|]*)\|[^}]*\}', r'\1', t)

# ---------- voz e legenda ----------
def pedacos(fala, maxp=5, maxc=24):
    "divide a fala em blocos de ate 5 palavras: [(texto da tela, texto falado, termina em pausa)]"
    toks = re.findall(r'(?:\{[^}]*\}|[^\s{])+', fala); frases, f = [], []
    for w in toks:
        f.append(w)
        if w[-1] in '.!?,:;': frases.append(f); f = []
    if f: frases.append(f)
    out = []
    for f in frases:
        n = 1
        while True:
            k = len(f)/n; cs = [f[round(i*k):round((i+1)*k)] for i in range(n)]
            if n >= len(f) or all(len(c) <= maxp and len(escrito(' '.join(c))) <= maxc for c in cs): break
            n += 1
        out += [(escrito(' '.join(c)), falado(' '.join(c)), c is cs[-1]) for c in cs]
    j = []
    for a in out:      # junta palavra solta ao bloco anterior quando cabe
        if j and len(a[0].split()) == 1 and len(j[-1][0].split()) < maxp and len(j[-1][0]+a[0]) < maxc and j[-1][0][-1] == ',': b = j.pop(); a = (b[0]+' '+a[0], b[1]+' '+a[1], a[2])
        j.append(a)
    return j
_k = None
def falar(fala, voz='pm_alex', vel=1.08):
    "devolve (audio, taxa, legenda); legenda = [[texto, inicio, fim]] em segundos"
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(PASTA+'/tts/kokoro-v1.0.onnx', PASTA+'/tts/voices-v1.0.bin')
    assert len(falado(fala).split()) >= 4, 'fala curta demais: '+fala
    a, r = _k.create(falado(fala), voice=voz, speed=vel, lang='pt-br')
    e = np.convolve(a**2, np.ones(int(.08*r))/int(.08*r), 'same'); viva = np.where(e > e.max()*2e-4)[0]
    a = a[max(0, viva[0]-int(.02*r)):viva[-1]+int(.06*r)]; e = e[max(0, viva[0]-int(.02*r)):]; dur = len(a)/r
    P = pedacos(fala); pesos = [len(_k.tokenizer.phonemize(p[1], 'pt-br'))+(3 if p[2] else 0) for p in P]
    pesos[-1] -= 3; t = np.concatenate([[0], np.cumsum(pesos)])/sum(pesos)*dur
    for i, p in enumerate(P[:-1]):     # no fim de frase, encaixa na pausa real da voz
        if p[2]:
            i0, i1 = int(max(0, t[i+1]-.4)*r), int(min(dur, t[i+1]+.4)*r); t[i+1] = (i0+int(np.argmin(e[i0:i1])))/r
    return a, r, [[p[0], float(t[i]), float(t[i+1])] for i, p in enumerate(P)]
def legenda(cv, leg, t):
    for txt, a, b in leg:
        if a <= t < b or (txt is leg[-1][0] and t >= a):
            f = cabe(txt, TX, 64, X1-X0-50); w = f.measureText(txt)
            cv.drawRoundRect(skia.Rect.MakeLTRB(XC-w/2-26, YLEG-66, XC+w/2+26, YLEG+28), 18, 18, tinta((8,13,18), .86))
            escreve(cv, txt, XC, YLEG, f, BR, 1, 0, True); return

# ---------- montagem ----------
def codifica(arq, n, desenha):
    "grava n quadros; desenha(cv, j)"
    s = skia.Surface(W, H); t = arq+'.t.mp4'
    p = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-threads','1','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-video_track_timescale','30000',t], stdin=subprocess.PIPE)
    for j in range(n):
        with s as cv: desenha(cv, j)
        p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(t, arq)
def junta(arqs, wav, saida):
    lst = PASTA+'/lista.txt'; open(lst, 'w').write(''.join(f"file '{a}'\n" for a in arqs))
    C = 'acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,alimiter=limit=0.7:level=false,'     # segura os picos
    # volume em duas passadas, para chegar perto de -14 LUFS
    m = subprocess.run(['ffmpeg','-hide_banner','-i',wav,'-af',C+'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'], capture_output=True, text=True).stderr
    m = json.loads(m[m.rindex('{'):m.rindex('}')+1])
    af = C+f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000"
    subprocess.check_call(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af',af,'-movflags','+faststart',saida])
def folha(video, saida, passo=2.0, col=10):
    "folha de quadros para conferir com os olhos"
    subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',video,'-vf',f'fps=1/{passo},scale=270:-1,tile={col}x5','-frames:v','1',saida])

# ---------- mapa ----------
K = .97
def carrega_geo():
    geo = {}
    for f in json.load(open(PASTA+'/dados/uf.geojson'))['features']:
        g = f['geometry']; ps = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']; p = skia.Path()
        for poly in ps:
            for ring in poly:
                for i, q in enumerate(ring): (p.moveTo if i == 0 else p.lineTo)(q[0]*K, -q[1])
                p.close()
        geo[f['properties']['sigla']] = p
    return geo
