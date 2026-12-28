# Seções 2D — Taió

**Versão 1.0** · Projeto *Taió Plumbing System* (Mestrado em Geologia, UFSC)

🔗 **Acesso:** [Seção 2D livre](https://tplumbingsystem.github.io/TPS_SEC2D/secao_livre.html) · [Seção regional](https://tplumbingsystem.github.io/TPS_SEC2D/secao_regional.html)

> A página antiga `secao_interativa.html` (cortes pré-calculados, 37 MB) foi **aposentada em 28/12/2026**: tinha um erro de script e já não era ligada ao hub. Continua no histórico do git. O gerador `gerar_secao_interativa.py` permanece, porque as outras seções o usam como biblioteca (constantes e caminhos do modelo); rodá-lo ainda gera a página antiga.

Visualizador (Plotly, página única) de seções geológicas transversais sincronizadas com um mapa em planta, para a área do sistema
intrusivo de Taió. A seção é calculada ao longo de qualquer linha de corte sobre o relevo real.

## Funcionalidades (página antiga, aposentada)

**Barra superior**
- **Linha de corte:** quatro direções livres (horizontal, diagonais e vertical) com **controle deslizante** de deslocamento (passos de 500 m) e clique no mapa para mover o corte; **traçados A–D** fixos (digitalizados em shapefile); e **“Todos os traçados”**, que empilha as quatro seções com rótulos A–D também no mapa.
- **Mapa:** satélite, hipsometria ou geologia atualizada.
- **Exagero vertical:** automático (preenche a área) ou 1×–10×.
- **Camadas:** OSM (rios, estradas e localidades projetados na seção), Campo, Estrutura e Geoquímica.
- **Vista 3D:** diagrama de cortina (fence diagram) com as seções A–D sobre o relevo, com as mesmas unidades e cores.
- **Tema** escuro/claro.

**Seção**
- Topografia real do MDE de drone; unidades sedimentares (Teresina, Serra Alta, Irati, Palermo, Rio Bonito), depósito quaternário, **soleira** e **dique** (amostrados com refinamento nas bordas para que corpos estreitos apareçam).
- **Estruturas:** falhas de campo (preto, com símbolo de falha), falhas CPRM (azul) e fraturas CPRM (rosa tracejado), calculadas no cruzamento da linha de corte com as feições.
- **Pins** de rios, estradas, localidades, pontos de campo e geoquímica, escalonados para evitar sobreposição.
- Zoom e pan nativos do Plotly (duplo clique restaura).

## Dados e métodos

- **Estratigrafia:** contatos como plano de mergulho regional ajustado a pontos de contato Teresina/Serra Alta, com espessuras fixas por unidade (0 / 350 / 430 / 485 / 585 / 854 m de profundidade cumulativa) e erosão pelo relevo real.
- **Quaternário:** onde o terreno está abaixo de 450 m, com 30 m de espessura.
- **Soleira:** do terreno até o topo da Serra Alta (espessura mínima de 27 m); **dique:** coluna vertical até a base do modelo.
- Corpos e unidades são definidos pelos polígonos da litologia atualizada; amostragem de 300 pontos por seção.

## Idioma e navegação

- **Idioma:** o botão **EN / PT**, ao lado do logotipo, alterna a interface entre português e inglês em tempo real (menus, legendas, dicas, popups, rótulos e textos 3D). O padrão é **sempre o português**; o inglês vale na página aberta com `?lang=en`, parâmetro que o botão e os links entre as páginas repassam.
- **Hub:** o botão **← Hub** volta à página inicial do projeto, mantendo o idioma.
- **Tradução:** feita no navegador por dicionário (`tps_i18n_dict.py`, embutido na página por `tps_i18n.py` ao gerar o HTML). Dados de origem em português (por exemplo, descrições de campo e nomes próprios de unidades) permanecem no idioma original.

## Uso

(Página antiga.) Use a barra superior para escolher a linha de corte; arraste o controle deslizante ou clique no mapa para deslocá-la.

## Regenerar os produtos

O repositório contém o HTML publicado e o script gerador. Para regenerar é necessário o conjunto de dados do projeto
(modelo digital de elevação, litologia, pontos de campo, lineamentos, poços), que **não é distribuído** neste repositório.

```bash
python gerar_secao_interativa.py
```

Dependências Python: `geopandas`, `numpy`, `pandas`, `plotly`, `rasterio`, `scipy`, `shapely`, `contextily`.

## Estrutura

```
secao_livre.html / secao_regional.html   produtos publicados
gerar_secao_livre.py, gerar_secao_regional.py   geradores
gerar_secao_interativa.py    biblioteca (constantes, caminhos) e gerador da página antiga
assets/                      logotipo e ícones
```

## Referências

1. Müller, C. (2018). *Caracterização petrográfica e geoquímica de rochas intrusivas do Grupo Serra Geral no município de Taió, Santa Catarina, Brasil*. Trabalho de Conclusão de Curso (Geologia), Universidade Federal de Santa Catarina, Florianópolis. Orientador: B. L. Waichel; coorientador: L. Del Mouro.
2. Milani, E. J.; Melo, J. H. G.; Souza, P. A.; Fernandes, L. A.; França, A. B. (2007). Bacia do Paraná. *Boletim de Geociências da Petrobras*, 15(2), 265–287.
3. Schneider, R. L.; Mühlmann, H.; Tommasi, E.; Medeiros, R. A.; Daemon, R. F.; Nogueira, A. A. (1974). Revisão estratigráfica da Bacia do Paraná. In: *Anais do 28º Congresso Brasileiro de Geologia*, Porto Alegre, SBG, 1, 41–65.
4. Frank, H. T.; Gomes, M. E. B.; Formoso, M. L. L. (2009). Review of the areal extent and the volume of the Serra Geral Formation, Paraná Basin, South America. *Pesquisas em Geociências*, 36(1), 49–57.
5. Peate, D. W. (1997). The Paraná–Etendeka Province. In: Mahoney, J. J.; Coffin, M. F. (eds.), *Large Igneous Provinces*. AGU Geophysical Monograph 100, 217–245.
6. Plotly Technologies Inc. (2015). **Collaborative data science** (Plotly.js). Montréal. <https://plot.ly>
7. OpenStreetMap contributors. **OpenStreetMap**. <https://www.openstreetmap.org/copyright>
8. CPRM/SGB — Serviço Geológico do Brasil. **Geologia e Recursos Minerais do Estado de Santa Catarina — Mapa Geológico 1:500.000 (SIG SC)**. <https://geosgb.sgb.gov.br>
9. Harris, C. R. et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362.
10. Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. *Nature Methods*, 17, 261–272.
11. Jordahl, K. et al. **GeoPandas**. Zenodo. <https://geopandas.org>; Gillies, S. et al. **Shapely** e **Rasterio**. <https://github.com/shapely/shapely>, <https://github.com/rasterio/rasterio>.

## Licença e uso

- **Código** (scripts de geração e JavaScript das páginas): licença **MIT** — ver [`LICENSE`](LICENSE).
- **Produtos gerados** (HTML, figuras, tabelas derivadas): **CC BY 4.0** — uso, adaptação e redistribuição permitidos com atribuição ao autor.
- **Dados de terceiros** incorporados mantêm as licenças e os termos das fontes originais (tabela em *Créditos e fontes de dados*).
- Os modelos são **interpretativos** e dependem da qualidade e da densidade dos dados de entrada; **não substituem** estudo geológico, hidrogeológico ou geotécnico de detalhe, nem devem ser usados como base única para decisões de engenharia, perfuração ou licenciamento.
- Fornecido “como está”, sem garantias de qualquer tipo.

Bibliotecas e ferramentas de terceiros, com suas licenças: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Créditos e fontes de dados

| Fonte | Uso | Termos |
|---|---|---|
| Levantamento de campo do autor | Pontos, estruturas, lineamentos e MDE de drone | CC BY 4.0 (autor) |
| Geoquímica de rocha total — LABLAM/UFSC, com participação do autor e de Caroline Müller | Amostras e classificação Alto/Baixo-Ti; 17 amostras publicadas em Müller (2018), analisadas no Acme Analytical Laboratories (Vancouver) | Citar Müller (2018) junto com este projeto |
| CPRM/SGB — Mapa Geológico de Santa Catarina 1:500.000 (SIG SC) | Geologia, falhas, fraturas e diques | Dados abertos CPRM/SGB — citar a fonte |
| OpenStreetMap | Rios, estradas e localidades | ODbL 1.0 — © OpenStreetMap contributors |
| Esri World Imagery | Imagem de satélite | Termos da Esri. Tiles © Esri — Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community |

## Agradecimentos

A **Caroline Müller**, pelos dados de laboratório do LABLAM/UFSC, produzidos com a participação dela e do autor. Segundo Müller (2018), as saídas de campo, as análises químicas e as lâminas daquele trabalho tiveram apoio financeiro da Repsol.

## Como citar

> JESUS, A. H. de. **Seção 2D livre — Taió**. 2026. Projeto *Taió Plumbing System* — Mestrado em Geologia, UFSC. Disponível em: <https://tplumbingsystem.github.io/TPS_SEC2D/secao_livre.html>.

## Autoria

**Afonso Henrique de Jesus** — Mestrado em Geologia, Universidade Federal de Santa Catarina (UFSC).
Projeto: *Architecture and Geochemical Evolution of the Taió Intrusive Plumbing System* (Taió, SC — Bacia do Paraná).

## Seção 2D livre (nova)

🔗 **Acesso:** <https://tplumbingsystem.github.io/TPS_SEC2D/secao_livre.html>

Você traça até **duas seções** sobre o mapa (A–B e C–D), em linha reta ou com vértices, escolhendo um traçado pronto (horizontal, vertical, diagonais ou os traçados A–D) ou desenhando com o mouse (duplo clique ou Enter conclui, Esc cancela). Os pontos da linha podem ser arrastados. Só 2D.

- A seção é calculada **no navegador**, para qualquer linha: relevo (grade de 50 m), camadas sedimentares (plano de mergulho regional e profundidades do modelo da seção 2D), quaternário, soleiras, fingers e diques (Alto-Ti e Baixo-Ti), estruturas da CPRM, pontos de campo e geoquímica projetados num corredor de 100 m a 1 km.
- Fundo do mapa: satélite, geologia ou hipsometria; exagero vertical automático ou de 1× a 10×; tema escuro ou claro; mesma escala nas duas seções.
- **Exportar figura** (botão ⤓): PNG com a legenda ao lado, em 2× ou 4×.
- Geração: `python gerar_secao_livre.py` (usa `secao_livre_template.html` e os dados de `gerar_secao_interativa.py`).
- A geometria em profundidade é a do modelo esquemático da seção 2D: as camadas abaixo da superfície não são medidas.
- A página anterior (`secao_interativa.html`) foi retirada do repositório (ver o topo).

## Geologia da seção livre: espessura variável, membros e rejeito (dez/2026)

A seção livre deixou de ser "plano paralelo" perfeito. Três mudanças, todas ligáveis/desligáveis na barra:

- **Espessura variável.** Os contatos de cada unidade deixam de ser paralelos. Duas partes, rotuladas na própria tela:
  - *tendência MEDIDA*: regressão da espessura de cada unidade contra E e N nos 11 poços ANP (`pocos_ANP_isolados.xlsx`, aba `Topos_unidades`). Só entra quem tem R² ≥ 0,5: hoje só o **Rio Bonito** (R² 0,82; engrossa ~0,7 m/km para leste e ~0,4 m/km para norte). Irati (R² 0,13) e Palermo (R² 0,07) não têm tendência regional;
  - *variação local HIPOTÉTICA*: soma de 4 ondas suaves (14, 9, 6 e 4 km) com fase própria por unidade, amplitude de 10 % da espessura (6 % no Irati, que no relatório Criciúma é muito constante). Não é dado.
  - Perto da superfície o contato segue o mapa (peso que vai de 0 a 1 entre 0 e 120 m de profundidade), então os afloramentos continuam iguais ao mapa geológico.
- **Membros.** Rio Bonito em Siderópolis (45 %), Paraguaçu (32 %) e Triunfo (23 %), pelas médias do relatório da folha Criciúma (CPRM); Irati em Assistência (55 %, ~30 m) e Taquaral (45 %), de Costa (2015). São linhas pontilhadas internas, sem mudar a cor das unidades. As proporções valem para Criciúma/Bom Retiro; em Taió são **hipótese**.
- **Rejeito das falhas.** Cada falha da CPRM com 2 km ou mais desloca os contatos como um degrau com arrasto de ~150 m. O rejeito é **hipotético** (não existe rejeito medido): vai de 0 a 40 m (padrão 10 m), é máximo no meio da falha, zero nas pontas e cresce com o comprimento (satura em 6 km). O lado abatido segue a direção do traço (bloco à esquerda do vetor desce) e pode ser invertido pelo botão ⇄. Os contatos mapeados batem com o plano médio em ±5 m (p5–p95), então rejeitos acima de ~10 m já contradizem o mapa; por isso o padrão é pequeno. Isso não foi testado especificamente junto às falhas. Fraturas e falhas curtas continuam só como linha.

Fontes: poços ANP (planilha acima), CPRM folha Criciúma SH.22-X-B (Rel_Criciuma.pdf), Costa (2015, TCC UFSC), Milani (1997) como regra qualitativa de forma (cunhas e interdigitações; sem escala).

## Seção regional (`secao_regional.html`)

Duas escalas numa página (`gerar_secao_regional.py`):

- **A, Bacia do Paraná (esquema NW–SE, ~1170 km):** a Figura 7 de Morelatto (2017, ANP/R15), que reproduz Milani e Zalán (1998, modificado de Raffaelli et al., 1996), **digitalizada e simplificada por classe de cor** (contatos entre os grupos e os corpos básicos intercalados da própria figura). Os dados simplificados estão em `dados_regionais/milani_esquema.json`. É esquema: serve para mostrar a arquitetura da bacia, não para medir. A faixa do Taió é **indicativa**: a figura original não a marca.
- **B, poços ANP de Santa Catarina (~260 km, W→E):** topos de unidade e intervalos de corpos intrusivos de 11 poços (`2_Banco_de_Dados/dados_base/pocos_ANP_isolados.xlsx`, só leitura), projetados numa reta de mínimos quadrados. Entre poços a interpolação é linear e abaixo do fundo de cada poço não há controle. O centro do Taió fica a ~67 km da reta. As linhas tracejadas são o plano regional usado no modelo do Taió (topo do Irati e base do Rio Bonito), só para comparar com os poços.

Rejeito de falhas e variações locais do modelo de camadas não entram nesta página.

### Soleiras e embasamento na Seção regional (painel B)

Faixa vermelha de 500 m de embasamento abaixo do piso das unidades (esquema: sem controle abaixo do fundo dos poços). Soleiras: só poços a menos de 15 km da reta participam; cada corpo vai de um poço a outro (mesma encaixante, cotas mais próximas), sobe ou desce na diagonal entre eles e afila a zero 4 km além dos poços; corpos sem par viram lentes centradas no poço. Tudo é recortado pela seção, espessura mínima de 40 m no desenho. **A continuidade entre poços e o buffer de 15 km são hipótese de desenho, não medida.** Serra Geral na cor da CPRM (`#2E8B57`), Itararé em bege.

**Cuia (painel B):** além do primeiro e do último poço (20 km de cada lado) os contatos sobem na diagonal, todos com a mesma inclinação (a que leva o piso do poço extremo à superfície em 20 km), sem extrapolar na horizontal; as unidades mais rasas se encerram antes, como numa cuia. É esquema, sem controle. O embasamento tem 500 m de espessura a oeste e afina para 250 m a leste; a extensão das soleiras além dos poços também é de 20 km.
