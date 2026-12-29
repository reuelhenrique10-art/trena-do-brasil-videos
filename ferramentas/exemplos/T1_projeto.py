"""T1: a cidade mais colada numa capital que nao e a dela. Copie para PASTA/projeto.py."""
from comum_vertical import *
VOZ = 'pm_alex'
G = (110,128,142)
L = []       # (km ate a capital de outro estado mais perto, municipio, capital, km ate a propria capital)
for m in M:
    if m[4]: continue
    o = min((c for c in CAP if c[1] != m[1]), key=lambda c: km(m, c)); p = next(c for c in CAP if c[1] == m[1]); L.append((km(m, o), m, o, km(m, p)))
L.sort(key=lambda r: r[0])
d1, m1, c1, p1 = L[0]; d2, m2, c2, p2 = L[1]; d3, m3, c3, p3 = L[2]
assert (m3[0], c3[0]) == ('Cidade Ocidental', 'Brasília')
assert (m1[0], c1[0], m2[0], c2[0]) == ('Timon', 'Teresina', 'Valparaíso de Goiás', 'Brasília')
VV = km(IDX[('Vila Velha', 'ES')], CAPN['Vitória'])
assert d1 < min(km(m, c) for m in M if not m[4] and m[0] != 'Timon' for c in CAP)      # campea do pais inteiro
troca = {(r[1][0], r[1][1]) for r in L if r[0] < r[3]}; TOTAL = len(troca)
vezes, vezes2 = p1/d1, d2/d1
assert 9.5 < vezes2 < 10
kmt = lambda d, c=0: (f'{d:.1f}'.replace('.', ',') if c else milhar(round(d)))+' km'
MODOS = {'cinza': lambda m: G+(1,), 'troca': lambda m: AM+(1.5,) if (m[0], m[1]) in troca else G+(.8,), 'nada': lambda m: G+(0,)}
BRA, TIM, MAR = (-54.2, -14.3, 88), (-42.818, -5.094, .17), (-44.0, -4.6, 19)
TT, TS = [('Timon', 'MA', 'Teresina')], [('Timon', 'MA', 'São Luís')]
B = [
 dict(fala=f'Esta cidade fica a {N(d1)} quilômetros de uma capital. Só que não é a dela.', corte=[.6], vel=1.15, planos=[
   dict(camera=TIM, modo='nada', linhas=TT, titulo='Esta cidade fica a', numero=kmt(d1), texto='de uma capital que não é a dela'),
   dict(camera=(-42.818, -5.094, .3), modo='nada', linhas=TT, estados=['MA'], titulo='Só que não é\na capital dela')]),
 dict(fala='O nome dela é Timon, e ela fica no Maranhão.', planos=[
   dict(camera=MAR, modo='cinza', pontos=[('Timon', 'MA')], estados=['MA'], titulo='Timon\nMaranhão')]),
 dict(fala='Mas a capital ali do lado é Teresina, no Piauí.', planos=[
   dict(camera=(-42.818, -5.094, .24), modo='nada', linhas=TT, estados=['PI'], titulo='Teresina é a\ncapital do Piauí')]),
 dict(fala=f'E a capital do Maranhão? São Luís fica a {N(p1)} quilômetros dali.', corte=[.33], planos=[
   dict(camera=(-44.6, -4.6, 17), modo='cinza', pontos=[('Timon', 'MA')], estados=['MA'], titulo='E a capital\ndo Maranhão?'),
   dict(camera=(-43.6, -3.5, 12), modo='cinza', linhas=TS, estados=['MA'], titulo='Até São Luís,\na capital dela', numero=kmt(p1))], ),
 dict(fala=f'São Luís está {N(vezes, fem=True)} vezes mais longe que Teresina.', planos=[
   dict(trena=dict(max=350, passo=10, cheio=5, marcas=[(d1, 'Teresina', kmt(d1), TE), (p1, 'São Luís', kmt(p1), AM)]), camera=MAR, titulo='Distância até Timon', numero=f'{round(vezes)} vezes')]),
 dict(fala='Será que existe outra cidade assim? Para responder, a conta passou pelo Brasil inteiro.', planos=[
   dict(camera=(-54.2, -14.3, 104), modo='cinza', titulo='Existe outra\ncidade assim?'),
   dict(camera=BRA, modo='cinza', titulo='Brasil inteiro', numero=milhar(len(M)), texto='municípios medidos')]),
 dict(fala=f'Em segundo lugar vem a cidade de Valparaíso de Goiás, a {N(d2)} quilômetros de Brasília.', planos=[
   dict(camera=(-48.6, -15.9, 14), modo='cinza', pontos=[('Valparaíso de Goiás', 'GO')], estados=['GO'], titulo='2º lugar', texto=''),
   dict(camera=(-47.95, -15.92, 1.3), modo='nada', linhas=[('Valparaíso de Goiás', 'GO', 'Brasília')], estados=['DF'], titulo='2º lugar', numero=kmt(d2), texto='até Brasília')]),
 dict(fala='É quase dez vezes a distância de Timon.', planos=[
   dict(trena=dict(max=35, passo=1, cheio=5, marcas=[(d1, 'Timon', kmt(d1, 1), TE), (d2, 'Valparaíso de Goiás', kmt(d2, 1), AM)]), camera=BRA, titulo='Distância até a capital\nde outro estado', numero='quase 10 vezes')]),
 dict(fala=f'O terceiro é Cidade Ocidental, também em Goiás, a {N(d3)} quilômetros de Brasília.', planos=[
   dict(camera=(-47.95, -15.92, 2.6), modo='nada', linhas=[('Cidade Ocidental', 'GO', 'Brasília')], estados=['DF'], titulo='3º lugar'),
   dict(camera=(-47.93, -15.92, 1.3), modo='nada', linhas=[('Cidade Ocidental', 'GO', 'Brasília')], estados=['DF'], titulo='3º lugar', numero=kmt(d3), texto='até Brasília')]),
 dict(fala=f'Dos {N(d1)} aos {N(d2)} quilômetros, não aparece mais ninguém.', planos=[
   dict(trena=dict(max=35, passo=1, cheio=5, marcas=[(d1, 'Timon', kmt(d1, 1), TE), (d2, 'Valparaíso de Goiás', kmt(d2, 1), AM)], vazio=(8.5, 28, 'ninguém aqui')), camera=BRA, titulo='Distância até a capital\nde outro estado')]),
 dict(fala='E Timon ganha até das cidades coladas na própria capital.', planos=[
   dict(camera=(-42.818, -5.094, .24), modo='nada', linhas=TT, titulo='E ainda tem mais')]),
 dict(fala=f'Vila Velha está a {N(VV, 1)} quilômetros de Vitória. Timon está a {N(d1, 1)} de Teresina.', planos=[
   dict(camera=(-40.303, -20.333, .2), modo='nada', linhas=[('Vila Velha', 'ES', 'Vitória')], titulo='Vila Velha', numero=kmt(VV, 1), texto='até Vitória'),
   dict(camera=TIM, modo='nada', linhas=TT, titulo='Timon', numero=kmt(d1, 1), texto='até Teresina')]),
 dict(fala='Só que essa medida engana. Ela é feita em linha reta, de sede a sede.', planos=[
   dict(camera=(-42.818, -5.094, .24), modo='nada', linhas=TT, titulo='Só que a medida\nengana'),
   dict(camera=(-42.818, -5.094, .34), modo='nada', linhas=TT, titulo='Ela é feita\nem linha reta')]),
 dict(fala='Entre as duas passa o rio Parnaíba. Quem atravessa anda mais do que isso.', planos=[
   dict(camera=(-42.818, -5.094, .2), modo='nada', linhas=TT, estados=['MA'], titulo='No meio, passa\no rio Parnaíba'),
   dict(camera=(-42.9, -5.1, 1.2), modo='nada', linhas=TT, estados=['MA'], titulo='O caminho real\né maior')]),
 dict(fala=f'Mas Timon não está sozinha. {N(TOTAL, fem=True)} cidades estão mais perto da capital de outro estado.', planos=[
   dict(camera=(-49, -12, 66), modo='troca', titulo='Timon não está sozinha'),
   dict(camera=BRA, modo='troca', titulo='Mais perto da capital\nde outro estado', numero=milhar(TOTAL), texto='cidades')]),
 dict(fala='E a sua cidade, fica mais perto de qual capital? Escreve aqui nos comentários.', pausa=.7, planos=[
   dict(camera=(-49, -13, 68), modo='troca', titulo='E a sua cidade?', texto=''),
   dict(camera=BRA, modo='troca', titulo='Qual capital fica mais\nperto da sua cidade?', texto='Escreve nos comentários')]),
]
CAPA = dict(plano=dict(camera=(-42.809, -5.129, .15), modo='nada', linhas=TT),
            linhas=[('COLADA NA', 130, BR), ('CAPITAL', 210, AM), ('ERRADA', 210, AM), (f'só {kmt(d1)} de distância', 80, BR)])
