"""Seção regional (HTML autônomo, Plotly): duas escalas.

  A) Bacia do Paraná, esquema NW–SE (~1150 km): Figura 7 de Morelatto (2017, ANP/R15), que reproduz Milani e Zalán (1998),
     DIGITALIZADA E SIMPLIFICADA (contatos por cor + corpos básicos da figura). É esquema: não serve para medir.
  B) Seção de poços ANP de Santa Catarina (W→E, ~250 km), com os topos de unidade e os intervalos de corpos intrusivos
     de cada poço (2_Banco_de_Dados/dados_base/pocos_ANP_isolados.xlsx, só leitura). Entre poços é interpolação linear.

A faixa do Taió e as superfícies do modelo de camadas do projeto aparecem só como referência (o modelo extrapola o plano local).
Uso:  python gerar_secao_regional.py   ->  secao_regional.html
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from plotly.offline import get_plotlyjs

import modelo_camadas as MC
import gerar_secao_interativa as S
import tps_i18n

AQUI = Path(__file__).parent
OUT_HTML = AQUI / "secao_regional.html"
MILANI = AQUI / "dados_regionais" / "milani_esquema.json"
XLSX = AQUI.parents[1] / "2_Banco_de_Dados" / "dados_base" / "pocos_ANP_isolados.xlsx"
TAIO = (582500.0, 6995000.0, 604500.0, 7029000.0)   # janela do modelo (UTM 22S)

# unidades dos poços, de cima para baixo: (coluna, rótulo, cor). Cores das unidades do projeto mantidas (Serra Alta/Irati/Palermo/Rio Bonito);
# as demais são cores neutras só deste esquema.
UNIDADES = [
    ("Gp_SerraGeral", "Serra Geral", "#2E8B57"),   # cor da CPRM (SIG SC) para a Serra Geral
    ("Fm_Botucatu", "Botucatu", "#E8D27A"),
    ("Fm_Piramboia", "Pirambóia", "#F2E24A"),
    ("Fm_RosarioDoSul", "Rosário do Sul", "#E3C65A"),
    ("Fm_RioDoRasto", "Rio do Rasto", "#D9A88A"),
    ("sbGp_EstradaNova", "Estrada Nova (Teresina + Serra Alta)", "#FB8D74"),
    ("Fm_Irati", "Irati", "#C8625D"),
    ("Fm_Palermo", "Palermo", "#FF7757"),
    ("Fm_RioBonito", "Rio Bonito", "#E3644F"),
    ("Gp_Itarare", "Itararé", "#CDBA96"),
    ("Gp_Parana", "Grupo Paraná", "#B7D6C6"),
    ("Gp_RioIvai", "Rio Ivaí", "#DB7C28"),
    ("Embasamento", "Embasamento", "#B72D22"),
]


def montar_pocos():
    xl = pd.read_excel(XLSX, sheet_name=None)
    res, top, cor = xl["Resumo"], xl["Topos_unidades"], xl["Corpos_intrusivos"]
    x = res["E_utm22s"].to_numpy(float)
    y = res["N_utm22s"].to_numpy(float)
    # reta de mínimos quadrados pelos poços (orientada de oeste para leste)
    cx, cy = x.mean(), y.mean()
    u, sv, vt = np.linalg.svd(np.c_[x - cx, y - cy], full_matrices=False)
    d = vt[0] if vt[0][0] > 0 else -vt[0]
    n = np.array([-d[1], d[0]])   # normal (esquerda do sentido W→E = norte)

    def proj(px, py):
        px, py = np.asarray(px, float), np.asarray(py, float)
        return ((px - cx) * d[0] + (py - cy) * d[1]) / 1000.0, ((px - cx) * n[0] + (py - cy) * n[1]) / 1000.0

    s, off = proj(x, y)
    s0 = s.min()
    s = s - s0
    ordem = np.argsort(s)
    nomes_u = [u[0] for u in UNIDADES]
    pocos, topos, bases = [], [], []   # por poço: elevação do topo e da base de cada unidade (NaN = desconhecido)
    for i in ordem:
        nome = res.loc[i, "Poco"]
        collar, td = float(res.loc[i, "Cota_boca_m"]), float(res.loc[i, "Profundidade_total_m"])
        t = top[top["Poco"] == nome].set_index("unidade")
        presentes = [k for k, u in enumerate(nomes_u) if u in t.index]
        primeira, ultima = presentes[0], presentes[-1]
        tz, bz = [], []
        for k, u in enumerate(nomes_u):
            if u in t.index:
                tz.append(collar - float(t.loc[u, "prof_topo_m"])); bz.append(collar - float(t.loc[u, "prof_base_m"]))
            elif k < primeira:
                tz.append(collar); bz.append(collar)          # erodida/ausente acima da 1ª unidade medida
            elif k < ultima:                                    # ausente entre duas medidas: espessura zero
                prox = next(j for j in presentes if j > k)
                v = collar - float(t.loc[nomes_u[prox], "prof_topo_m"])
                tz.append(v); bz.append(v)
            else:
                tz.append(np.nan); bz.append(np.nan)           # abaixo do fundo do poço: desconhecido
        topos.append(tz); bases.append(bz)
        pocos.append(dict(nome=nome, mun=str(res.loc[i, "Municipio"]), s=round(float(s[i]), 2), off=round(float(off[i]), 1), collar=collar, td=td,
                          e=float(x[i]), n=float(y[i]), prof_ultima=UNIDADES[ultima][1],
                          corpos=[[round(collar - float(r.prof_topo_m), 1), round(collar - float(r.prof_base_m), 1), round(float(r.espessura_m), 1),
                                   str(r.unidade_encaixante)] for r in cor[cor["Poco"] == nome].itertuples()]))
    topos, bases = np.array(topos), np.array(bases)

    # polígonos por unidade (interpolação linear entre os poços que definem a unidade; sem extrapolar)
    sp = np.array([p["s"] for p in pocos])
    grade = np.arange(sp.min(), sp.max() + 0.01, 1.0)
    poligonos = []
    for k, (u, rot, c) in enumerate(UNIDADES):
        ok = ~np.isnan(topos[:, k]) & ~np.isnan(bases[:, k])
        if ok.sum() < 2:
            continue
        g = grade[(grade >= sp[ok].min()) & (grade <= sp[ok].max())]
        zt = np.interp(g, sp[ok], topos[ok, k]); zb = np.interp(g, sp[ok], bases[ok, k])
        if np.nanmax(zt - zb) < 0.5:
            continue
        poligonos.append(dict(rot=rot, cor=c, x=[round(float(a), 2) for a in g], ztopo=[round(float(a), 1) for a in zt], zbase=[round(float(a), 1) for a in zb],
                              pocos=[p["nome"] for p, o in zip(pocos, ok) if o]))
    superficie = dict(x=[round(float(a), 2) for a in grade], z=[round(float(a), 1) for a in np.interp(grade, sp, [p["collar"] for p in pocos])])
    # ---- "cuia": além do primeiro e do último poço, os contatos sobem em DIAGONAL (mesma inclinação para todos) até a superfície,
    #      sem extrapolar na horizontal; a inclinação é a que leva o piso do poço extremo à superfície em CUIA_KM. Esquema, sem controle. ----
    CUIA_KM = 20.0
    for lado in (-1, +1):
        borda = sp.min() if lado < 0 else sp.max()
        alc = [g for g in poligonos if (g["x"][0] <= borda + 1.01 if lado < 0 else g["x"][-1] >= borda - 1.01)]
        if not alc:
            continue
        i_ = 0 if lado < 0 else -1
        surf = float(np.interp(borda, sp, [p["collar"] for p in pocos]))
        piso_b = min(g["zbase"][i_] for g in alc)
        incl = max(surf - piso_b, 50.0) / CUIA_KM
        for g in alc:
            xs_, zt_, zb_ = [], [], []
            for k in range(1, int(CUIA_KM) + 1):
                xs_.append(round(g["x"][i_] + lado * k, 2))
                zt_.append(round(min(surf, g["ztopo"][i_] + incl * k), 1)); zb_.append(round(min(surf, g["zbase"][i_] + incl * k), 1))
            if lado < 0:
                g["x"][:0] = xs_[::-1]; g["ztopo"][:0] = zt_[::-1]; g["zbase"][:0] = zb_[::-1]
            else:
                g["x"].extend(xs_); g["ztopo"].extend(zt_); g["zbase"].extend(zb_)
    grade_x = np.arange(sp.min() - CUIA_KM, sp.max() + CUIA_KM + 0.01, 1.0)
    superficie = dict(x=[round(float(a), 2) for a in grade_x], z=[round(float(a), 1) for a in np.interp(grade_x, sp, [p["collar"] for p in pocos])])

    # ---- embasamento (esquema): faixa de 500 m abaixo do piso das unidades; abaixo do fundo dos poços não há controle ----
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    secao = []
    for g in poligonos:
        secao.append(Polygon(list(zip(g["x"], g["ztopo"])) + list(zip(g["x"][::-1], g["zbase"][::-1]))).buffer(0))
    piso = []
    for xg in grade_x:
        zs_ = [np.interp(xg, g["x"], g["zbase"]) for g in poligonos if g["x"][0] <= xg <= g["x"][-1]]
        piso.append(min(zs_) if zs_ else np.nan)
    piso = np.array(piso); ok_ = ~np.isnan(piso)
    xe = grade_x[ok_]                                   # espessura do embasamento: 500 m a oeste, afinando para 250 m a leste
    esp_e = 500.0 - 250.0 * (xe - xe.min()) / (xe.max() - xe.min())
    emb = dict(x=[round(float(a), 2) for a in xe], ztopo=[round(float(a), 1) for a in piso[ok_]], zbase=[round(float(a - t_), 1) for a, t_ in zip(piso[ok_], esp_e)])
    secao.append(Polygon(list(zip(emb["x"], emb["ztopo"])) + list(zip(emb["x"][::-1], emb["zbase"][::-1]))).buffer(0))
    area_secao = unary_union(secao)

    # ---- soleiras: cada corpo vai de um poço a outro (mesma encaixante, cotas mais próximas); sobe/desce na diagonal entre eles e afila
    #      EXT_KM além dos poços; só poços a menos de RAIO_KM da reta participam; tudo recortado pela seção. Continuidade = hipótese, não dado.
    RAIO_KM, EXT_KM, ESP_MIN = 15.0, 20.0, 40.0
    part = [p for p in pocos if abs(p["off"]) < RAIO_KM]
    estacoes = []                                        # poços a menos de 3 km um do outro viram uma estação
    for p in part:
        if estacoes and abs(p["s"] - estacoes[-1]["s"]) < 3.0:
            estacoes[-1]["pocos"].append(p)
        else:
            estacoes.append(dict(s=p["s"], pocos=[p]))
    for e_ in estacoes:
        e_["corpos"] = []
        for p in e_["pocos"]:
            for c in p["corpos"]:
                e_["corpos"].append(dict(poco=p["nome"], off=p["off"], zt=c[0], zb=min(c[1], c[0] - ESP_MIN), esp=c[2], host=c[3], s=p["s"]))

    def corpo_xz(a, b):
        # a, b = (s, zt, zb) nos dois poços. Polígono (x, z): linha central linear entre eles, espessura linear, afilando a zero EXT_KM além
        (s1, t1, b1), (s2, t2, b2) = a, b
        if s2 - s1 < 0.5:
            s2 = s1 + 0.5
        xs = [s1 - EXT_KM, s1, s2, s2 + EXT_KM]
        c1, c2, h1, h2 = (t1 + b1) / 2, (t2 + b2) / 2, (t1 - b1) / 2, (t2 - b2) / 2
        pend = (c2 - c1) / (s2 - s1)
        zc = [c1 - pend * EXT_KM, c1, c2, c2 + pend * EXT_KM]
        hh = [0.0, h1, h2, 0.0]
        return list(zip(xs, [c + h for c, h in zip(zc, hh)])) + list(zip(xs[::-1], [c - h for c, h in zip(zc[::-1], hh[::-1])]))

    corpos_out, usados = [], set()
    for ia in range(len(estacoes) - 1):
        A, Bn = estacoes[ia], estacoes[ia + 1]
        cand = []
        for i, ca in enumerate(A["corpos"]):
            for j, cb in enumerate(Bn["corpos"]):
                if ca["host"] == cb["host"]:
                    dz = abs((ca["zt"] + ca["zb"]) / 2 - (cb["zt"] + cb["zb"]) / 2)
                    if dz < 700.0:
                        cand.append((dz, i, j))
        cand.sort()
        ja, jb = set(), set()
        for dz, i, j in cand:
            if i in ja or j in jb:
                continue
            ja.add(i); jb.add(j)
            ca, cb = A["corpos"][i], Bn["corpos"][j]
            poli = corpo_xz((ca["s"], ca["zt"], ca["zb"]), (cb["s"], cb["zt"], cb["zb"]))
            usados.add((ia, i)); usados.add((ia + 1, j))
            corpos_out.append((poli, ca["poco"] + " → " + cb["poco"], ca["host"], (ca["esp"] + cb["esp"]) / 2))
    for k, e_ in enumerate(estacoes):                      # sem par: lente centrada no poço, largura = corda do buffer na reta
        for i, c in enumerate(e_["corpos"]):
            if (k, i) in usados:
                continue
            hw = float(np.sqrt(RAIO_KM ** 2 - c["off"] ** 2))
            zc, hz = (c["zt"] + c["zb"]) / 2, (c["zt"] - c["zb"]) / 2
            poli = [(c["s"] - hw, zc), (c["s"], zc + hz), (c["s"] + hw, zc), (c["s"], zc - hz)]
            corpos_out.append((poli, c["poco"], c["host"], c["esp"]))
    soleiras = []
    for poli, rot, host, esp in corpos_out:
        g = Polygon(poli).buffer(0).intersection(area_secao)
        for q in getattr(g, "geoms", [g]):
            if q.is_empty or q.geom_type != "Polygon" or q.area < 1.0:
                continue
            xs_, zs_ = q.exterior.coords.xy
            soleiras.append(dict(x=[round(float(a), 2) for a in xs_], z=[round(float(a), 1) for a in zs_], rot=rot, host=host, esp=round(float(esp), 1)))
    print("  soleiras desenhadas:", len(soleiras), "(poços a menos de", RAIO_KM, "km da reta:", len(part), ")")

    # faixa do Taió projetada na reta e referência do modelo de camadas (plano regional; não é dado de poço)
    cantos = [(TAIO[0], TAIO[1]), (TAIO[0], TAIO[3]), (TAIO[2], TAIO[1]), (TAIO[2], TAIO[3])]
    sc, _ = proj([c[0] for c in cantos], [c[1] for c in cantos])
    sc = sc - s0
    ctr = (593463.0, 7012062.0)
    s_ctr, off_ctr = proj([ctr[0]], [ctr[1]])
    s_ctr = float(s_ctr[0] - s0)
    sm = np.linspace(sc.min(), sc.max(), 12)
    # pontos da reta dentro da faixa: x,y = centro + (s + s0)*d ... (s em km)
    px = cx + (sm + s0) * 1000.0 * d[0]
    py = cy + (sm + s0) * 1000.0 * d[1]
    plano = MC.plano(px, py)
    modelo = dict(x=[round(float(a), 2) for a in sm],
                  irati=[round(float(v - 430.0), 1) for v in plano], base_rb=[round(float(v - 854.0), 1) for v in plano])
    return dict(pocos=pocos, poligonos=poligonos, superficie=superficie, embasamento=emb, soleiras=soleiras,
                taio=dict(x0=round(float(sc.min()), 2), x1=round(float(sc.max()), 2), centro=round(s_ctr, 2), off_centro=round(float(off_ctr[0]), 1)),
                modelo=modelo, azimute=round(float(np.degrees(np.arctan2(d[0], d[1])) % 360), 1),
                extensao=[round(float(grade_x.min()), 1), round(float(grade_x.max()), 1)],
                mapa=dict(e=[float(a) for a in x], n=[float(a) for a in y], nomes=[res.loc[i, "Poco"] for i in range(len(res))],
                          linha=[[float(cx + (grade.min() + s0) * 1000 * d[0]), float(cy + (grade.min() + s0) * 1000 * d[1])],
                                 [float(cx + (grade.max() + s0) * 1000 * d[0]), float(cy + (grade.max() + s0) * 1000 * d[1])]],
                          taio=[TAIO[0], TAIO[1], TAIO[2], TAIO[3]]))


def main():
    milani = json.loads(MILANI.read_text(encoding="utf-8"))
    pocos = montar_pocos()
    print(f"poços: {len(pocos['pocos'])}, polígonos: {len(pocos['poligonos'])}, azimute da reta {pocos['azimute']}°, extensão {pocos['extensao']} km; "
          f"deslocamento máx. dos poços à reta: {max(abs(p['off']) for p in pocos['pocos'])} km")
    tpl = (AQUI / "secao_regional_template.html").read_text(encoding="utf-8")
    logo = S.logo_base64() or ""
    html = (tpl.replace("__NAVY__", S.MARCA_NAVY).replace("__PAINEL__", S.MARCA_ROXO_ESCURO).replace("__TXT__", S.MARCA_CINZA_CLARO)
            .replace("__AC__", S.MARCA_ROXO).replace("__FONTE__", S.MARCA_FONTE).replace("__LOGO__", logo)
            .replace("__PLOTLY__", get_plotlyjs())
            .replace("__DADOS__", json.dumps(dict(milani=milani, pocos=pocos), ensure_ascii=False, separators=(",", ":"))))
    OUT_HTML.write_text(html, encoding="utf-8")
    tps_i18n.injetar(OUT_HTML, css="#barra{padding-right:260px}")
    print(f"Salvo em: {OUT_HTML} ({OUT_HTML.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
