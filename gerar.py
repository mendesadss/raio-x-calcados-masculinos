#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera uma pagina HTML por loja a partir de dados-brutos.json + trafego-similarweb.json.

Rodar:  python gerar.py
Motivo de existir: garante que TODAS as lojas recebam a mesma estrutura completa
dos 12 blocos, em vez de eu escrever pagina por pagina e esquecer campos.
"""
import json, os, re, sys, html

BASE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')

D = json.load(open(os.path.join(BASE, 'dados-brutos.json'), encoding='utf-8'))
try:
    TR = json.load(open(os.path.join(BASE, 'trafego-similarweb.json'), encoding='utf-8'))
except Exception:
    TR = {}

META = D['meta']
IRP = META['benchmark_irp']
BM = META['benchmark_midia']
GBPUSD = META['cambio_usado']['gbp_usd']
TICKET_SETOR_USD = IRP['aov_gbp'] * GBPUSD          # ~114.7
PISO_TICKET = 0.75 * TICKET_SETOR_USD               # ~86.0

# ---------------------------------------------------------------- editorial
# Dados que NAO estao no JSON: leitura, o que copiar, angulos. Ficam aqui.
ED = {
 'beckett-simonon': {
   'ordem': 1,
   'angulos': [
     ('Preco ancorado e repetido a exaustao', 'Cinco dos sete criativos ativos sao variacao de preco: "Only $149 a Pair", "Flash Sale: Now $149 (reg. $219)". O anuncio nao vende couro, vende a diferenca entre 219 e 149.'),
     ('Bundle como elevador de AOV', '"2 pares por $359" e "2 sneakers por $229". O bundle nao e enfeite: e o que faz o AOV bater o CPA (ver a matematica da oferta abaixo).'),
     ('Made to order como justificativa moral do preco', 'A loja explica que produz sob encomenda "para focar em material e acabamento mantendo o preco justo". Isso transforma prazo de entrega longo, que seria objecao, em prova de qualidade.'),
     ('Escassez sem numero', '"Limited time offer" e "Promo ends soon" sem contador e sem data. Urgencia barata, sem custo de implementacao.'),
   ],
   'copiar': [
     'A estrutura de sete criativos. Nao e falta de recurso: e foco. Sete angulos rodando com duplicacao de 7x em publicos diferentes bate qualquer producao de 100 pecas mal direcionadas.',
     'A dupla ancora + bundle. Preco cheio $219 visivel no site, oferta $149 no anuncio, bundle de 2 pares a $359 (que e $179 por par, acima do promocional de $149). O bundle parece desconto e na verdade sobe o ticket.',
     'O "made to order" como narrativa. Voce nao tem fabrica, mas tem o mesmo argumento disponivel: producao sob encomenda, sem estoque, sem intermediario.',
     'Garantia dupla: 30 dias de dinheiro de volta MAIS 1 ano contra defeito. A segunda custa quase nada em couro e derruba a objecao de durabilidade, que e a maior nesse ticket.',
   ],
   'leitura': 'Esta e a loja para modelar. Nao pelo tamanho, mas pela simplicidade: 87% do catalogo e calcado masculino de couro, o ticket de catalogo e $224, e a operacao inteira roda com sete criativos. A sobrevivencia de 97,6% diz que eles pararam de testar e passaram a explorar o que ja funciona. Isso e exatamente o estagio que voce quer alcancar, e o caminho ate ele esta todo visivel na Ad Library.',
 },
 'oswin-hyde': {
   'ordem': 2,
   'angulos': [
     ('Desconto percentual como headline', '"Up To 65% Off With Code: EXTRA15". O desconto e o anuncio inteiro.'),
     ('Catalogo dinamico por modelo', 'Metade dos ativos sao feed de produto com nome e tamanho ("Winston Tan - Size: 11"). Producao criativa quase zero.'),
     ('Marca sem esforco de marca', '"Made to be worn, not just admired." e "Pack One Pair. Wear Them Everywhere." sao as unicas pecas com conceito. Sao tambem as mais antigas ainda ativas.'),
   ],
   'copiar': [
     'O ticket. Mediana de GBP 89 e o ponto mais proximo da Fiorinni (R$ 389, ~GBP 55) em toda a amostra. Prova que o UK sustenta esse produto sem precisar do posicionamento premium de $219 da Beckett.',
     'A ancora dupla: preco de lista GBP 120-130 riscado, venda a GBP 69-89, e ainda um cupom de 15% por cima. Tres camadas de desconto sobre o mesmo produto.',
     'A operacao de 3,4 criativos unicos por semana. E o piso realista de producao para quem esta comecando.',
   ],
   'leitura': 'O valor da Oswin Hyde nao esta no que ela faz bem, esta no que ela deixa de fazer. Ela nao tem bundle, nao tem urgencia, nao tem order bump e nao tem upsell. Com ticket de GBP 89 e CPA de setor, ela esta operando com a margem mais apertada possivel. Se voce entrar nesse mercado com a mesma estrutura de catalogo dela MAIS a escada de oferta da Beckett, voce tem uma vantagem estrutural sobre a loja que hoje ja opera no seu ticket-alvo.',
 },
 'thursday': {
   'ordem': 3,
   'angulos': [
     ('Preco honesto contra grife', '"Highest Quality x Honest Prices" repetido em varios criativos. O inimigo declarado e a margem da marca de luxo.'),
     ('Prova social em volume', '"125.000+ 5-Star Reviews" como headline (ver a divergencia registrada abaixo).'),
     ('Produto como personagem', 'Cada modelo tem nome proprio e criativo dedicado: The Captain, The President, The StormKing, The Quest. 21 criativos unicos por semana, quase todos de produto.'),
   ],
   'copiar': [
     'A nomeacao de modelo. The Captain, The President, The Duke. Cria repertorio e permite anuncio por modelo em vez de anuncio por categoria. A Fiorinni ja faz isso (Oslo, Verona, Milano) e e o ativo mais transferivel da referencia brasileira.',
     'A extensao de catalogo. 52% do que a Thursday vende nao e calcado: e jaqueta, camisa, meia e produto de cuidado do couro. Isso e escada de oferta pos-compra pronta, com margem alta e frete barato.',
   ],
   'leitura': 'A Thursday nao e alvo, e teto. 2,7M de visitas por mes e 1.456 anuncios ativos sao resultado de 11 anos de marca, e o fosso e exatamente esse. O que ela entrega para este projeto e uma prova e um alerta. A prova: o mercado US paga $199 em bota masculina de couro com bounce de 46% e sessao de 2min38. O alerta: nesse ticket, quem ja esta la tem reconhecimento de nome, e voce vai competir no leilao contra o budget dela.',
 },
 'aurelien': {
   'ordem': 4,
   'angulos': [
     ('Produto unico repetido', '"Aurelien Driving Shoes" e "Discover our Yacht Loafers". Poucos modelos, muito volume de veiculacao.'),
   ],
   'copiar': [
     'A concentracao em um tipo de produto (driving shoe e yacht loafer) em vez de catalogo amplo. Menos SKU, mais frequencia.',
   ],
   'leitura': 'Numero que salta: 8.339 anuncios no historico e so 539 ativos. Sobrevivencia de 6,5%. Isso e metodo de queima em volume, e exige uma equipe de producao criativa que nenhuma operacao entrante tem. O contraste com a Beckett e a licao mais util desta pesquisa: 212 anuncios no historico com 97,6% ativos versus 8.339 com 6,5% ativos. As duas vendem calcado masculino de couro. Uma achou o vencedor, a outra ainda procura, e gastou 40 vezes mais criativo para isso.',
 },
 'girotti': {
   'ordem': 5,
   'angulos': [('Personalizacao total', 'Configurador de cor, couro, sola e monograma na PDP.')],
   'copiar': ['A ideia de personalizacao como diferencial de ticket, ainda que a execucao (fabrica propria) nao seja replicavel.'],
   'leitura': 'Modelo de negocio diferente. O valor da Girotti esta na fabrica e no configurador, nao no marketing. Nao da para modelar com catalogo de fornecedor. Fica como prova de que personalizacao sustenta ticket alto e 383 anuncios ativos nesse nicho.',
 },
 'scarosso': {
   'ordem': 6,
   'angulos': [('Italianidade como marca', 'Nome, nomenclatura de modelo e estetica 100% italianos.')],
   'copiar': ['A nomenclatura italiana de modelo, que e exatamente o que a Fiorinni ja faz (Verona, Monza, Palermo, Siena). Confirma que o codigo funciona tambem em ingles.'],
   'leitura': 'Marca italiana de 15 anos operando no EUR com 55 ativos e 7,2% de sobrevivencia. Serve de referencia estetica e de nomenclatura, nao de metodo de aquisicao. Confirma que o vocabulario de cidade italiana usado pela Fiorinni tem lastro no mercado europeu.',
 },
 'divinch': {
   'ordem': 7,
   'angulos': [('Couro exotico', 'Crocodilo, python e lagarto como diferencial. "Not Your Ordinary Dress Shoe".')],
   'copiar': ['Nada por enquanto. Operacao nova demais para ter validado qualquer coisa.'],
   'leitura': 'Historico igual ao ativo (36 e 36) significa que a operacao comecou agora e ainda nao descartou um unico criativo. E cedo demais para julgar. O angulo de couro exotico e territorio adjacente ao da Fiorinni, com ticket maior. Vale revisitar em 60 dias: se os 36 continuarem no ar, o angulo validou com dinheiro proprio.',
 },
 'carrucci': {
   'ordem': 8,
   'angulos': [('Designer dress shoes', '"Buy Men\'s Designer Dress Shoes Online", wholecut, patina e chelsea com lug sole.')],
   'copiar': ['Nada. Nao ha evidencia de escala.'],
   'leitura': '19 anuncios ativos, abaixo do corte de 25 do gate. Historico igual ao ativo. O catalogo bate com a categoria certa, mas nao ha operacao com orcamento relevante para modelar.',
 },
 'goodwin-smith': {
   'ordem': 9,
   'angulos': [('Loafer feminino', 'Os tres criativos ativos legiveis promovem a linha MARGOT, que e feminina.')],
   'copiar': ['Nada. Avatar errado e catalogo nao confiavel.'],
   'leitura': 'Reprovou em dois criterios. Primeiro, 19 ativos, abaixo do corte de 25. Segundo, e mais importante, os criativos ativos que consegui ler vendem loafer FEMININO, o que tira a loja do avatar deste projeto. Alem disso o products.json expos ticket de GBP 275 a 695 com 26 entradas corrompidas, entao nao usei o ticket dela em nenhuma comparacao.',
 },
 'stepthetop': {
   'ordem': 10,
   'angulos': [('Dor e conforto, nao estilo', '"Comfort For Long Days On Your Feet", "Zero Bending, Zero Lacing", "Podiatrist-Grade".')],
   'copiar': ['Nada para este projeto. Outro nicho.'],
   'leitura': 'Esta loja entrou na amostra pela palavra-chave "mens leather loafers" e por pouco nao contaminou a analise. O catalogo real e calcado ortopedico de $45 a $52, vendido para quem tem dor no pe, nao para quem quer parecer bem vestido. Comprador diferente, mecanismo de compra diferente (dor fisica em vez de status) e ticket tres a cinco vezes menor. Fica registrada como caso de contaminacao, e nao entrou em nenhuma media, comparacao ou recomendacao.',
 },
}

# -------------------------------------------------- classificacao (skill v2)
# Tres selos por loja: MODELO (dropshipping/marca), VEREDITO, NIVEL (scorecard).
# Regra da skill: MARCA nao replicavel tem teto OBSERVAR. Scorecard so roda em
# loja DROPSHIPPING. Nivel e etiqueta de "pra quem serve", nao nota de corte.
# 'veredito' aqui SOBRESCREVE o do JSON quando a regra de modelo exige (Beckett).
CLS = {
 'beckett-simonon': {
   'modelo': 'MARCA', 'veredito': 'OBSERVAR',
   'sinais': [
     'Dominio de 13,7 anos com Wayback longo e consistente: autoridade construida no tempo, nao replicavel em 90 dias.',
     'Modelo made-to-order com producao propria terceirizada (nao e produto de AliExpress rebrandeado).',
     'Stack de marca madura: Okendo, Attentive, Gorgias, Triple Whale, Klaviyo. Quem assina isso tem operacao de porte.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Nao roda scorecard: e MARCA, nao molde de dropshipping. O valor dela para voce e o METODO (ancoragem + bundle + 7 criativos focados), nao a operacao. Copie o angulo e a oferta; a marca de 13 anos nao se copia.',
 },
 'thursday': {
   'modelo': 'MARCA', 'veredito': 'OBSERVAR',
   'sinais': [
     'Dominio de 11,7 anos, 2,7M visitas/mes, 125 mil reviews: marca estabelecida, fosso de reputacao.',
     'Stack de retencao pesado (Yotpo, Rebuy, Postscript, Attentive): operacao madura de CRM e upsell.',
     'Catalogo so 48% calcado: o resto e vestuario e acessorio, escada de marca construida no tempo.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Teto, nao alvo. Marca de 11 anos com 2,7M visitas. Serve de prova de que o mercado US paga ticket alto em couro masculino, e de fonte de metodo (produto-personagem, extensao de catalogo). Nao e replicavel.',
 },
 'oswin-hyde': {
   'modelo': 'DROPSHIPPING', 'veredito': 'MODELAR',
   'sinais': [
     'Stack enxuto e tipico de operacao replicavel: Judge.me, Klaviyo, Triple Whale, Klarna. Sem ferramenta de marca cara.',
     'Operacao incompleta (sem bundle, order bump, upsell nem urgencia): estrutura de quem ainda esta montando, nao de marca consolidada.',
     'Ticket GBP 89 na faixa de dropshipping de couro, catalogo sourceavel, Shopify padrao.',
   ],
   'nivel': 'MEDIO',
   'scorecard': [
     ('Sourcing simples', 1, 'Calcado de couro e sourceavel, mas grade de tamanho/largura/cor e catalogo medio pesam contra o 2.'),
     ('Ticket fecha sem escada', 1, 'GBP 89 (~US$ 119) bate o AOV necessario no limite, sem folga. A propria loja opera raspando.'),
     ('Criativo simples de produzir', 2, 'Roda feed dinamico de produto + estatico, ~3,4 unicos/semana. Producao barata.'),
     ('Mecanismo com urgencia', 0, 'Status e compra adiavel: nao tem urgencia natural. O eixo mais fraco do nicho inteiro.'),
     ('Investimento de entrada baixo', 1, 'Ticket medio permite testar, mas CPA apparel e o produto premium pedem bolso.'),
     ('Sem dependencia de marca', 1, 'Vende no preco/versatilidade, mas o nicho premium ainda cobra percepcao de qualidade.'),
   ],
   'nota_nivel': 'Soma 6 de 12 = MEDIO. E a operacao mais replicavel e mais bativel da amostra (nao tem fosso), mas o nicho pede operador que ja rodou dropshipping: mecanismo de status vende devagar e o couro premium depende de percepcao de qualidade.',
 },
 'aurelien': {
   'modelo': 'MARCA', 'veredito': 'OBSERVAR',
   'sinais': [
     'Plataforma custom (nao Shopify) e queima industrial de criativo (8.339 no historico): infraestrutura e equipe de producao que iniciante nao tem.',
     'Marca DTC europeia de estilo de vida (driving shoes, yacht loafers), nao catalogo rebrandeado.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Nao e molde: plataforma custom e 8.339 criativos no historico exigem equipe. Serve de contraste com a Beckett (metodo enxuto vs queima industrial), nao de operacao a copiar.',
 },
 'girotti': {
   'modelo': 'MARCA', 'veredito': 'OBSERVAR',
   'sinais': [
     'Fabrica propria com configurador sob medida (cor, couro, sola, monograma): produto proprietario, nao sourceavel.',
     'Plataforma custom (nginx). O valor esta na fabrica e no configurador, nao no marketing.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Nao replicavel com catalogo de fornecedor: o negocio e a fabrica e o configurador. Prova que personalizacao sustenta ticket alto (383 ativos), mas nao e molde de dropshipping.',
 },
 'scarosso': {
   'modelo': 'MARCA', 'veredito': 'OBSERVAR',
   'sinais': [
     'Marca italiana de 15,6 anos: autoridade e estetica construidas no tempo.',
     'Plataforma custom (nginx), operacao EUR estabelecida.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Referencia estetica e de nomenclatura (nome de cidade italiana), nao de metodo de aquisicao. Confirma que o vocabulario italiano da Fiorinni tem lastro no mercado europeu.',
 },
 'divinch': {
   'modelo': 'DROPSHIPPING', 'veredito': 'OBSERVAR',
   'sinais': [
     'Operacao nova (36 ativos, historico igual ao ativo, 100% sobrevivencia): comecou agora e ainda nao descartou nada.',
     'Trafego 100% pago, angulo de couro exotico rebrandeado: perfil de dropshipping em fase de teste.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Nivel nao pontuado: catalogo e ticket nao obtidos (plataforma nao verificada), entao o scorecard sairia chutado. E dropshipping jovem em teste; revisitar em 60 dias. Se os 36 continuarem no ar, o angulo validou com dinheiro proprio.',
 },
 'carrucci': {
   'modelo': 'DROPSHIPPING', 'veredito': 'IGNORAR',
   'sinais': [
     'Perfil de dropshipping (US, trafego pago), mas 19 ativos abaixo do corte de 25 do gate.',
     'Historico igual ao ativo: nunca escalou nem otimizou.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Nivel nao pontuado: reprovou no gate de eliminacao (menos de 25 ativos, sem escala). Nao e oportunidade validada, entao o scorecard nao se aplica.',
 },
 'goodwin-smith': {
   'modelo': 'MARCA', 'veredito': 'IGNORAR',
   'sinais': [
     'Dominio de 13,1 anos: marca estabelecida, nao dropshipping.',
     'Criativos ativos vendem a linha MARGOT (loafer FEMININO): fora do avatar deste projeto.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Fora do avatar (loafer feminino) e abaixo do corte (19 ativos). Ticket do catalogo veio corrompido (26 entradas invalidas), entao nao entrou em nenhuma comparacao.',
 },
 'stepthetop': {
   'modelo': None, 'veredito': 'FORA DO ESCOPO',
   'sinais': [
     'Catalogo real e calcado ORTOPEDICO/conforto (US$ 45-52), nao calcado de couro de estilo. Comprador de dor, nao de status.',
   ],
   'nivel': None, 'scorecard': None,
   'nota_nivel': 'Nao classificada: entrou por contaminacao do matching da Ad Library e nao pertence a categoria. Registrada como caso de ruido, fora de toda media e recomendacao.',
 },
}

# Anatomia do vencedor (bloco 6b): decodifica, nao descreve.
ANAT = {
 'beckett-simonon': {
   'big_idea': 'Sapato de couro feito a mao pelo preco de um sapato de shopping. O anuncio nao vende couro, vende a diferenca entre US$ 219 e US$ 149.',
   'mecanismo': 'Made-to-order: a loja produz sob encomenda "para focar em material e acabamento mantendo o preco justo". Transforma o prazo de entrega longo, que seria objecao, em prova de qualidade e justificativa moral do preco baixo.',
   'hook': 'Abre pelo numero. A primeira coisa do criativo e o preco ancorado ("Only $149 a Pair", "Flash Sale: Now $149 (reg. $219)"). Cinco dos sete ativos sao variacao de preco.',
   'presell': 'Sem advertorial. Vai direto da Ad Library para a colecao/PDP com a oferta ja ancorada. O presell e o proprio bundle na pagina ("2 pares por $359", que da $179/par, acima do promocional de $149).',
   'objecao': 'Durabilidade no ticket alto. Quebrada com garantia dupla (30 dias de dinheiro de volta MAIS 1 ano contra defeito) e a narrativa de couro full-grain sob encomenda.',
 },
 'oswin-hyde': {
   'big_idea': 'Sapato de couro versatil que serve pra tudo, pelo menor preco com desconto empilhado. "Made to be worn, not just admired. Pack one pair, wear them everywhere."',
   'mecanismo': 'Nenhum mecanismo de produto. O motor e desconto percentual triplo: preco de lista riscado (GBP 120-130) -> venda (GBP 69-89) -> cupom de 15% por cima. Tres camadas sobre o mesmo produto.',
   'hook': 'Abre por desconto percentual ("Up To 65% Off With Code: EXTRA15") ou por feed dinamico de produto (nome + tamanho). Producao criativa quase zero.',
   'presell': 'Nenhum. Feed dinamico -> PDP direto, sem advertorial. E exatamente a metade da operacao que ela nao construiu.',
   'objecao': 'Nao endereca objecao explicita. Aposta no preco baixo como remocao de friccao, sem garantia forte nem prova social destacada.',
 },
 'thursday': {
   'big_idea': 'Qualidade de grife sem a margem de grife. "Highest Quality x Honest Prices": o inimigo declarado e o markup da marca de luxo.',
   'mecanismo': 'Preco honesto contra grife + produto-personagem. Cada modelo vira personagem com nome proprio (The Captain, The President, The StormKing), o que permite anuncio por modelo em vez de por categoria.',
   'hook': 'Prova social em volume ("125.000+ 5-Star Reviews") ou o modelo-personagem em cena. 21 criativos unicos/semana, quase todos de produto.',
   'presell': 'Marca madura: o presell e a propria reputacao acumulada e o volume de review. Nao precisa de advertorial porque o nome ja carrega a promessa.',
   'objecao': 'Confianca e qualidade no ticket medio. Quebrada com volume de review e com a nomeacao de modelo, que cria repertorio e familiaridade.',
 },
 'aurelien': {
   'big_idea': 'Driving shoe e yacht loafer europeu como item de estilo de vida aspiracional.',
   'mecanismo': 'Produto unico repetido em volume industrial: poucos modelos, muitissima veiculacao. O mecanismo e frequencia, nao diferenciacao de produto.',
   'hook': 'Produto em contexto aspiracional (direcao, iate).',
   'presell': 'Nao mapeado: plataforma custom sem sitemap de advertorial acessivel nesta coleta.',
   'objecao': 'Nao mapeada nesta coleta.',
 },
 'girotti': {
   'big_idea': 'Seu sapato do seu jeito: configurador de cor, couro, sola e monograma na PDP.',
   'mecanismo': 'Personalizacao total como diferencial de ticket. Depende de fabrica propria, entao o mecanismo nao e replicavel com catalogo de fornecedor.',
   'hook': 'O configurador / o produto personalizado como protagonista.',
   'presell': 'A propria PDP-configurador faz o papel de presell.',
   'objecao': 'Nao mapeada. Modelo de negocio nao replicavel.',
 },
 'scarosso': {
   'big_idea': 'Sapato italiano de verdade: nome, nomenclatura de modelo e estetica 100% italianos.',
   'mecanismo': 'Italianidade como marca. O mesmo codigo (cidade italiana como nome de modelo) que a Fiorinni ja usa.',
   'hook': 'Estetica e origem italiana.',
   'presell': 'Marca estabelecida; sem advertorial mapeado.',
   'objecao': 'Nao mapeada.',
 },
 'divinch': {
   'big_idea': '"Not Your Ordinary Dress Shoe": couro exotico (crocodilo, python, lagarto) como diferencial de status.',
   'mecanismo': 'Couro exotico como o "porque comprar aqui". Territorio adjacente ao da Fiorinni, com ticket maior.',
   'hook': 'O produto diferenciado (textura exotica) em destaque.',
   'presell': 'Nao mapeado: operacao nova, plataforma nao verificada.',
   'objecao': 'Nao mapeada. Cedo demais para julgar.',
 },
 'carrucci': {
   'big_idea': '"Buy Mens Designer Dress Shoes Online": wholecut, patina e chelsea com lug sole.',
   'mecanismo': 'Nao evidente. Sem escala e sem sinal de vencedor validado.',
   'hook': 'Produto de sapataria de vestir em catalogo.',
   'presell': 'Nao mapeado.',
   'objecao': 'Nao mapeada.',
 },
 'goodwin-smith': {
   'na': 'Anatomia nao aplicavel: os criativos ativos legiveis promovem a linha MARGOT (feminina), fora do avatar deste projeto. Decodificar o vencedor dela seria decodificar outro avatar.',
 },
 'stepthetop': {
   'na': 'Anatomia nao aplicavel: loja FORA DO ESCOPO (calcado ortopedico/conforto). O mecanismo de compra e dor fisica, nao status. Nao pertence a este nicho.',
 },
}

# ---------------------------------------------------------------- helpers
def esc(s):
    return html.escape(str(s)) if s is not None else ''

def num_visitas(v):
    if not v: return None
    m = re.match(r'([\d.,]+)\s*([KMB])?', str(v).strip())
    if not m: return None
    x = float(m.group(1).replace(',', ''))
    return x * {'K':1e3,'M':1e6,'B':1e9}.get(m.group(2) or '', 1)

def fmt(n, p=0):
    if n is None: return 'n/d'
    return f'{n:,.{p}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

def ajuste_bounce(b):
    if not b: return 1.00, 'sem dado de bounce, usei o setor sem ajuste'
    v = float(str(b).replace('%',''))
    if v < 45:   return 1.25, f'bounce de {b} (abaixo de 45%), audiencia mais qualificada que a media do setor'
    if v <= 60:  return 1.00, f'bounce de {b} (entre 45% e 60%), na media do setor'
    return 0.70, f'bounce de {b} (acima de 60%), trafego mais frio que a media'

def moeda_usd(v, mo):
    if v is None: return None
    return v * (GBPUSD if mo == 'GBP' else (META['cambio_usado']['eur_usd'] if mo == 'EUR' else 1))

# ---------------------------------------------------------------- nav
LOJAS = sorted(D['lojas'].items(), key=lambda kv: ED.get(kv[0], {}).get('ordem', 99))

def nav(atual):
    o = ['<div class="nav"><div class="wrap">',
         '<a class="home" href="index.html">RAIO-X</a>',
         f'<a href="index.html"{" class=\'on\'" if atual=="index" else ""}>Painel</a>',
         f'<a href="mercados.html"{" class=\'on\'" if atual=="mercados" else ""}>Mercados</a>',
         f'<a href="estrategia.html"{" class=\'on\'" if atual=="estrategia" else ""}>Estratégia</a>',
         f'<a href="plano-de-acao.html"{" class=\'on\'" if atual=="plano" else ""}>Plano de ação</a>']
    for slug, L in LOJAS:
        cls = " class='on'" if atual == slug else ''
        o.append(f'<a href="loja-{slug}.html"{cls}>{esc(L["nome"])}</a>')
    o.append('</div></div>')
    return ''.join(o)

VERD_CLS = {'MODELAR':'p-a','OBSERVAR':'p-b','IGNORAR':'p-n','AUTOPSIA':'p-c','FORA DO ESCOPO':'p-c'}

# ---------------------------------------------------------------- financeiro
def financeiro(slug, L):
    """Devolve (html, dict) com o modelo de faturamento e investimento."""
    dom = L.get('dominio')
    t = TR.get(dom) if dom and dom != 'NAO VERIFICADO' else None
    vis = num_visitas(t.get('visitas')) if t else None
    cat = L.get('catalogo') or {}
    med = cat.get('ticket_mediana_calcado')
    med_usd = moeda_usd(med, cat.get('moeda', 'USD')) if med else None
    ressalva_cat = cat.get('RESSALVA')

    if ressalva_cat:  # ticket nao confiavel: nao calcula
        return ('<div class="note danger"><b>Modelo financeiro nao calculado.</b> '
                'O ticket do catalogo desta loja foi marcado como nao confiavel (ver bloco de catalogo), '
                'e todo o modelo depende dele. Calcular aqui produziria um numero com aparencia de fato '
                'e origem podre.</div>'), None

    if not vis or not med_usd:
        faltas = []
        if not vis: faltas.append('visitas mensais (SimilarWeb)')
        if not med_usd: faltas.append('ticket mediano do catalogo')
        return ('<div class="note danger"><b>Modelo financeiro nao calculado.</b> Falta: '
                + ', '.join(faltas) + '. Sem esses dois numeros medidos, qualquer faturamento aqui '
                'seria invencao. Ver o bloco "Dados nao obtidos" no fim da pagina.</div>'), None

    aj, aj_txt = ajuste_bounce(t.get('bounce'))
    conv = IRP['conversao_pct'] / 100 * aj
    ticket = max(med_usd, PISO_TICKET)
    origem_ticket = ('mediana do catalogo (acima do piso de 75% do ticket do setor)'
                     if med_usd >= PISO_TICKET else
                     f'piso de 75% do ticket do setor (US$ {PISO_TICKET:,.0f}), porque a mediana do catalogo '
                     f'(US$ {med_usd:,.0f}) ficou abaixo dele')
    pedidos = vis * conv
    receita = pedidos * ticket
    inv_cpa = receita * IRP['cpa_pct_receita'] / 100
    cliques = vis * 0.70
    inv_cpc = cliques * BM['apparel_cpc_usd']
    roas_cpc = receita / inv_cpc if inv_cpc else None
    diverg = abs(inv_cpa - inv_cpc) / max(inv_cpa, inv_cpc)

    h = f'''
<div class="grid g4">
  <div class="stat"><div class="v">{esc(t.get('visitas'))}</div><div class="l">Visitas / mes</div><div class="d">MEDIDO: SimilarWeb</div></div>
  <div class="stat"><div class="v">{conv*100:.2f}%</div><div class="l">Conversao usada</div><div class="d">APLICADO: {IRP['conversao_pct']}% do setor x {aj:.2f}</div></div>
  <div class="stat"><div class="v">US$ {fmt(ticket)}</div><div class="l">Ticket usado</div><div class="d">{esc(origem_ticket[:46])}</div></div>
  <div class="stat"><div class="v">US$ {fmt(receita/1000)}k</div><div class="l">Faturamento / mes</div><div class="d">ESTIMADO</div></div>
</div>

<h3>De onde sai cada numero</h3>
<div class="tblwrap"><table>
<tr><th>Componente</th><th>Valor</th><th>Natureza</th><th>Origem</th></tr>
<tr><td>Visitas mensais</td><td class="num">{esc(t.get('visitas'))}</td><td><span class="pill p-a">MEDIDO</span></td><td>SimilarWeb, navegador real</td></tr>
<tr><td>Ticket do catalogo (mediana calcado)</td><td class="num">US$ {fmt(med_usd)}</td><td><span class="pill p-a">MEDIDO</span></td><td>products.json da propria loja</td></tr>
<tr><td>Conversao do setor</td><td class="num">{IRP['conversao_pct']}%</td><td><span class="pill p-b">APLICADO</span></td><td>IRP Commerce {esc(IRP['mes'])}, {esc(IRP['setor'])}</td></tr>
<tr><td>Ajuste por engajamento</td><td class="num">{aj:.2f}x</td><td><span class="pill p-b">APLICADO</span></td><td>{esc(aj_txt)}</td></tr>
<tr><td>Ticket final usado</td><td class="num">US$ {fmt(ticket)}</td><td><span class="pill p-b">REGRA</span></td><td>{esc(origem_ticket)}</td></tr>
<tr><td>Pedidos estimados / mes</td><td class="num">{fmt(pedidos)}</td><td><span class="pill p-c">ESTIMADO</span></td><td>visitas x conversao</td></tr>
<tr><td><b>Faturamento estimado / mes</b></td><td class="num"><b>US$ {fmt(receita)}</b></td><td><span class="pill p-c">ESTIMADO</span></td><td>pedidos x ticket</td></tr>
</table></div>

<h3>Investimento em midia pelas duas vias</h3>
<div class="tblwrap"><table>
<tr><th>Via</th><th>Conta</th><th>Resultado / mes</th></tr>
<tr><td>1. CPA como % da receita <i>(preferida)</i></td><td>US$ {fmt(receita)} x {IRP['cpa_pct_receita']}%</td><td class="num">US$ {fmt(inv_cpa)}</td></tr>
<tr><td>2. Cliques x CPC do setor <i>(conferencia)</i></td><td>{esc(t.get('visitas'))} x 70% x US$ {BM['apparel_cpc_usd']}</td><td class="num">US$ {fmt(inv_cpc)}</td></tr>
<tr><td>Divergencia entre as duas</td><td>n/d</td><td class="num">{diverg*100:.0f}%</td></tr>
</table></div>
<div class="note {'danger' if diverg > 0.45 else 'info'}">
{'<b>As duas vias divergem mais de 45%.</b> Isso quer dizer que a premissa de "70% do trafego vem de midia paga" nao vale para esta loja: ela provavelmente tem uma fatia grande de trafego direto e organico, o que e coerente com marca estabelecida. Use a via 1.' if diverg > 0.45 else '<b>As duas vias convergem.</b> A premissa de 70% de trafego pago se sustenta para esta loja, o que reforca a estimativa.'}
</div>
<div class="note"><b>Sobre ROAS.</b> Nao mostro ROAS derivado da via 1: se o gasto e definido como {IRP['cpa_pct_receita']}% da receita, o ROAS resultante e sempre {100/IRP['cpa_pct_receita']:.1f}x por construcao, igual em toda loja. Isso e tautologia, nao achado. O unico ROAS que informa algo aqui e o da via 2: <b>{roas_cpc:.1f}x</b>, e ele varia porque depende de trafego e ticket reais desta loja.</div>
'''
    return h, {'visitas': vis, 'receita': receita, 'inv': inv_cpa, 'ticket': ticket, 'conv': conv}

# ---------------------------------------------------------------- blocos
def bloco_midia(L):
    m = L.get('midia') or {}
    def cel(v, suf=''):
        return f'{fmt(v,1) if isinstance(v,float) else fmt(v)}{suf}' if v is not None else '<span style="color:var(--bad)">nao obtido</span>'
    cad_nota = ''
    if not m.get('janela_valida'):
        cad_nota = (f'<div class="note danger"><b>Cadencia nao obtida.</b> '
                    f'{esc(m.get("lacuna_cadencia") or "A terceira chamada da Ad Library (page_ids + ACTIVE + limit=50) nao foi executada para esta pagina.")} '
                    f'Impacto: nao sei quantos criativos NOVOS por semana esta loja produz, so o volume acumulado. '
                    f'As colunas de ritmo abaixo ficam vazias de proposito, em vez de estimadas.</div>')
    return f'''
<div class="grid g4">
  <div class="stat"><div class="v">{fmt(m.get('ativos'))}</div><div class="l">Anúncios ativos</div><div class="d">contagem real por page_id</div></div>
  <div class="stat"><div class="v">{fmt(m.get('historico'))}</div><div class="l">Histórico total</div><div class="d">ad_active_status=ALL</div></div>
  <div class="stat"><div class="v">{(str(m.get('sobrevivencia_pct'))+'%') if m.get('sobrevivencia_pct') is not None else 'n/d'}</div><div class="l">Sobrevivência</div><div class="d">ativos / histórico</div></div>
  <div class="stat"><div class="v">{cel(m.get('duplicacao'),'x')}</div><div class="l">Duplicação</div><div class="d">anúncios / criativos únicos</div></div>
</div>
<h3>Ritmo de teste de criativo</h3>
<div class="tblwrap"><table>
<tr><th>Métrica</th><th>Valor</th></tr>
<tr><td>Anúncios por dia</td><td class="num">{cel(m.get('ads_por_dia'))}</td></tr>
<tr><td>Anúncios por semana</td><td class="num">{cel(m.get('ads_por_semana'))}</td></tr>
<tr><td>Anúncios por mês</td><td class="num">{cel(m.get('ads_por_mes'))}</td></tr>
<tr><td>Criativos únicos por semana</td><td class="num">{cel(m.get('unicos_por_semana'))}</td></tr>
<tr><td>Fator de duplicação</td><td class="num">{cel(m.get('duplicacao'),'x')}</td></tr>
<tr><td>Janela da amostra</td><td class="num">{cel(m.get('janela_amostra_dias'),' dias')}</td></tr>
<tr><td>Moedas ativas (mercados)</td><td>{esc(', '.join(m.get('moedas') or [])) or 'n/d'}</td></tr>
</table></div>
{cad_nota}
{('<h3>Headlines ativas</h3><div class="chips">' + ''.join(f'<span>{esc(x)}</span>' for x in m['headlines_ativas']) + '</div>') if m.get('headlines_ativas') else ''}
'''

def bloco_catalogo(L):
    c = L.get('catalogo') or {}
    if c.get('lacuna'):
        return f'<div class="note danger"><b>Catalogo nao obtido.</b> {esc(c["lacuna"])}<br>Impacto: sem ticket medido, o modelo financeiro desta loja nao pode ser calculado, e ela nao entra em nenhuma comparacao de preco.</div>'
    if c.get('amostra_produto_campeao'):
        linhas = ''.join(f'<tr><td>{esc(p["titulo"])}</td><td class="num">US$ {p["preco"]}</td></tr>' for p in c['amostra_produto_campeao'])
        return f'<div class="tblwrap"><table><tr><th>Produto (amostra do catalogo real)</th><th>Preco</th></tr>{linhas}</table></div>'
    mo = c.get('moeda', 'USD')
    sim = {'USD':'US$','GBP':'GBP','EUR':'EUR'}.get(mo, mo)
    tipos = ''.join(f'<tr><td>{esc(k)}</td><td class="num">{v}</td></tr>' for k, v in (c.get('tipos') or {}).items())
    ress = f'<div class="note danger"><b>Ticket nao confiavel.</b> {esc(c["RESSALVA"])}</div>' if c.get('RESSALVA') else ''
    return f'''
<div class="grid g4">
  <div class="stat"><div class="v">{fmt(c.get('produtos_validos'))}</div><div class="l">Produtos validos</div><div class="d">apos filtrar SKU e preco irrisorio</div></div>
  <div class="stat"><div class="v">{fmt(c.get('produtos_calcado'))}</div><div class="l">Sao calcado</div><div class="d">{c.get('pct_calcado','n/d')}% do catalogo</div></div>
  <div class="stat"><div class="v">{sim} {fmt(c.get('ticket_mediana_calcado'))}</div><div class="l">Ticket mediano (calcado)</div><div class="d">MEDIDO: products.json</div></div>
  <div class="stat"><div class="v">{sim} {fmt(c.get('ticket_min'))} a {fmt(c.get('ticket_max'))}</div><div class="l">Faixa</div><div class="d">min e max do catalogo</div></div>
</div>
{ress}
<div class="grid g2" style="margin-top:16px">
  <div class="card"><h3 style="margin-top:0">Composicao por tipo</h3><div class="tblwrap"><table><tr><th>Tipo</th><th>Qtd</th></tr>{tipos}</table></div></div>
  <div class="card"><h3 style="margin-top:0">Idade do catalogo</h3><dl class="kv">
    <dt>Primeiro produto publicado</dt><dd>{esc(c.get('primeiro_produto') or 'n/d')}</dd>
    <dt>Ultimo produto publicado</dt><dd>{esc(c.get('ultimo_produto') or 'n/d')}</dd>
  </dl></div>
</div>
'''

def bloco_oferta(L):
    o = L.get('oferta') or {}
    if not o or o.get('lacuna'):
        return f'<div class="note danger"><b>Oferta nao coletada.</b> {esc(o.get("lacuna","Nao foi possivel acessar a home nem o catalogo estruturado desta loja."))}</div>'
    linhas = ''.join(f'<dt>{esc(k.replace("_"," ").title())}</dt><dd>{esc(v) if not isinstance(v,list) else esc(" · ".join(v))}</dd>' for k, v in o.items())
    return f'<dl class="kv">{linhas}</dl>'

def bloco_trafego(L):
    dom = L.get('dominio')
    t = TR.get(dom) if dom and dom != 'NAO VERIFICADO' else None
    if not t or t.get('status') != 'OK':
        return ('<div class="note danger"><b>Trafego nao obtido.</b> Tentativas: SimilarWeb via navegador real '
                '(headless desligado, contexto novo, User-Agent rotativo). Motivo: dominio nao verificado ou '
                'bloqueio por rate limit apos as tentativas previstas. Impacto: sem visitas medidas nao ha '
                'modelo de faturamento para esta loja.</div>')
    ps = ''.join(f'<tr><td>{esc(p["pais"])}</td><td class="num">{esc(p["pct"])}</td></tr>' for p in (t.get('paises') or []))
    return f'''
<div class="grid g4">
  <div class="stat"><div class="v">{esc(t.get('visitas'))}</div><div class="l">Visitas / mes</div></div>
  <div class="stat"><div class="v">#{esc(t.get('rankGlobal') or 'n/d')}</div><div class="l">Rank global</div></div>
  <div class="stat"><div class="v">#{esc(t.get('rankCategoria') or 'n/d')}</div><div class="l">Rank na categoria</div></div>
  <div class="stat"><div class="v">{esc(t.get('bounce') or 'n/d')}</div><div class="l">Bounce rate</div></div>
</div>
<div class="grid g2" style="margin-top:16px">
  <div class="card"><h3 style="margin-top:0">Engajamento</h3><dl class="kv">
    <dt>Paginas por visita</dt><dd>{esc(t.get('pagesPerVisit') or 'n/d')}</dd>
    <dt>Duracao da sessao</dt><dd>{esc(t.get('duracao') or 'n/d')}</dd>
    <dt>Faixa etaria dominante</dt><dd>{esc(t.get('faixaEtaria') or 'n/d')}</dd>
    <dt>Publico masculino</dt><dd>{esc(t.get('pctMasculino') or 'n/d')}</dd>
  </dl></div>
  <div class="card"><h3 style="margin-top:0">Origem do trafego por pais</h3><div class="tblwrap"><table><tr><th>Pais</th><th>%</th></tr>{ps or '<tr><td colspan=2>n/d</td></tr>'}</table></div></div>
</div>
'''

def bloco_prints(slug, L):
    out = []
    for suf, lab in [('home','Home'), ('pdp','PDP do best seller'), ('carrinho','Carrinho com item')]:
        p = f'prints/{slug}-{suf}.jpg'
        if os.path.exists(os.path.join(BASE, p)):
            out.append(f'<div class="shot"><div class="cap"><b>{lab}</b></div><div class="frame"><img src="{p}" alt="{lab} {esc(L["nome"])}"></div></div>')
    dom = L.get('dominio')
    swp = f'prints/sw-{dom.replace(".","_")}.jpg' if dom and dom != 'NAO VERIFICADO' else None
    if swp and os.path.exists(os.path.join(BASE, swp)):
        out.append(f'<div class="shot"><div class="cap"><b>SimilarWeb</b> (evidencia do trafego)</div><div class="frame"><img src="{swp}" alt="SimilarWeb"></div></div>')
    if L.get('captura_bloqueada'):
        nota_bloq = f'<div class="note danger"><b>Print de home/PDP/carrinho nao capturado.</b> {esc(L["captura_bloqueada"])}</div>'
        return (f'<div class="shots">{"".join(out)}</div>{nota_bloq}') if out else nota_bloq
    if not out:
        return '<div class="note danger"><b>Nenhum print capturado para esta loja.</b> Motivo: o dominio nao foi verificado, entao capturar seria fotografar o site errado.</div>'
    faltando = [l for s, l in [('pdp','PDP'),('carrinho','carrinho')] if not os.path.exists(os.path.join(BASE, f'prints/{slug}-{s}.jpg'))]
    nota = f'<div class="note"><b>Faltou:</b> print de {", ".join(faltando)}. O script nao identificou handle de produto nesta loja (nao expoe colecao de best sellers nem products.json).</div>' if faltando else ''
    return f'<div class="shots">{"".join(out)}</div>{nota}'

def bloco_lacunas(slug, L):
    it = []
    m = L.get('midia') or {}
    if not m.get('janela_valida'):
        it.append(('Cadencia de criativo (anuncios/dia, unicos/semana, duplicacao)',
                   'Terceira chamada da Ad Library por page_id com limit=50',
                   m.get('lacuna_cadencia') or 'Nao executada nesta rodada; priorizei as lojas com veredito MODELAR.',
                   'Nao sei o ritmo de producao criativa desta loja, apenas o volume acumulado.'))
    c = L.get('catalogo') or {}
    if c.get('lacuna'):
        it.append(('Catalogo e ticket',
                   '/products.json, /collections/all/products.json, checagem de header de plataforma',
                   c['lacuna'],
                   'Sem ticket medido nao ha modelo financeiro, e a loja nao entra em comparacao de preco.'))
    dom = L.get('dominio')
    if not TR.get(dom) or (TR.get(dom) or {}).get('status') != 'OK':
        it.append(('Trafego (visitas, bounce, rank)',
                   'SimilarWeb com navegador real, contexto novo por dominio, UA rotativo',
                   'Dominio nao verificado ou bloqueio por rate limit.',
                   'Sem visitas medidas, faturamento nao pode ser estimado.'))
    r = L.get('reviews') or {}
    if r.get('contagem_verificada') is None:
        it.append(('Contagem verificada de reviews',
                   'API do Judge.me, aggregateRating do JSON-LD da PDP, widget da loja',
                   esc(r.get('obs') or 'App nao expoe contagem publica; a API exige token do lojista.'),
                   'Nao derivei volume de pedidos por review. ' + ('A alegacao de home existe mas e marketing, nao dado.' if r.get('alegacao_home') else '')))
    if L.get('ERRO_DE_METODO_CORRIGIDO'):
        it.append(('Dominio real da loja',
                   'Inferencia pelo nome da marca (metodo errado, ja corrigido)',
                   L['ERRO_DE_METODO_CORRIGIDO'],
                   'Plataforma, idade e trafego desta loja ficam desconhecidos. So os dados de midia paga, que vem do page_id, sobrevivem.'))
    if not it:
        return '<div class="note good"><b>Sem lacunas relevantes.</b> Todos os 12 blocos foram coletados para esta loja.</div>'
    linhas = ''.join(f'<tr><td><b>{esc(a)}</b></td><td>{esc(b)}</td><td>{esc(c_)}</td><td>{esc(d)}</td></tr>' for a, b, c_, d in it)
    return f'<div class="tblwrap"><table><tr><th>Dado nao obtido</th><th>Metodos tentados</th><th>Motivo do bloqueio</th><th>Impacto na analise</th></tr>{linhas}</table></div>'

# ---------------------------------------------------------- selos (skill v2)
MODELO_CLS = {'DROPSHIPPING': 'p-a', 'MARCA': 'p-b'}
NIVEL_CLS = {'INICIANTE': 'p-a', 'MEDIO': 'p-b', 'AVANCADO': 'p-c'}
NIVEL_LABEL = {'INICIANTE': 'NIVEL INICIANTE', 'MEDIO': 'NIVEL MEDIO', 'AVANCADO': 'NIVEL AVANCADO'}

def selos(slug, L):
    """Os tres selos do header: modelo, veredito e (se dropshipping) nivel."""
    cl = CLS.get(slug, {})
    v = cl.get('veredito') or L['veredito']
    out = []
    if cl.get('modelo'):
        out.append(f'<span class="pill {MODELO_CLS.get(cl["modelo"],"p-n")}">{esc(cl["modelo"])}</span>')
    out.append(f'<span class="pill {VERD_CLS.get(v,"p-n")}">{esc(v)}</span>')
    if cl.get('nivel'):
        out.append(f'<span class="pill {NIVEL_CLS.get(cl["nivel"],"p-n")}">{esc(NIVEL_LABEL.get(cl["nivel"],cl["nivel"]))}</span>')
    return ''.join(out)

def bloco_anatomia(slug):
    a = ANAT.get(slug, {})
    if a.get('na'):
        return f'<div class="note"><b>Anatomia nao aplicavel.</b> {esc(a["na"])}</div>'
    linhas = [('Big idea / angulo', a.get('big_idea')),
              ('Mecanismo unico', a.get('mecanismo')),
              ('Formato de hook', a.get('hook')),
              ('Estrutura do presell', a.get('presell')),
              ('Objecao principal', a.get('objecao'))]
    rows = ''.join(f'<tr><td style="white-space:nowrap;vertical-align:top"><b>{esc(k)}</b></td><td>{esc(val)}</td></tr>'
                   for k, val in linhas if val)
    return f'<div class="tblwrap"><table>{rows}</table></div>'

def bloco_veredito(slug, L):
    """Bloco final: os tres selos + sinais de modelo + scorecard + leitura."""
    cl = CLS.get(slug, {})
    v = cl.get('veredito') or L['veredito']
    ed = ED.get(slug, {})
    sinais = cl.get('sinais') or []
    sin = ('<h3 style="margin-top:18px">Sinais que sustentam a classificacao</h3>'
           '<ul style="color:var(--dim);font-size:14px;padding-left:20px;max-width:840px">'
           + ''.join(f'<li style="margin-bottom:6px">{esc(s)}</li>' for s in sinais) + '</ul>') if sinais else ''
    sc = cl.get('scorecard')
    sc_html = ''
    if sc:
        total = sum(p for _, p, _ in sc)
        rows = ''.join(f'<tr><td>{esc(eixo)}</td><td class="num">{p}/2</td><td style="color:var(--dim)">{esc(nota)}</td></tr>'
                       for eixo, p, nota in sc)
        sc_html = (f'<h3 style="margin-top:18px">Scorecard de nivel de execucao '
                   f'<span style="color:var(--dim2);font-weight:400">soma {total} de 12</span></h3>'
                   f'<div class="tblwrap"><table><tr><th>Eixo</th><th>Pts</th><th>Leitura</th></tr>{rows}</table></div>')
    nota_nivel = cl.get('nota_nivel')
    nota_html = f'<div class="note" style="margin-top:14px"><b>Pra quem serve:</b> {esc(nota_nivel)}</div>' if nota_nivel else ''
    return f'''<div class="card"><div style="margin-bottom:14px">{selos(slug, L)}</div>
<p style="font-size:16px;line-height:1.7">{esc(L.get('por_que',''))}</p>
<p style="font-size:15px;line-height:1.7;color:var(--dim);margin-top:14px">{esc(ed.get('leitura',''))}</p>
{sin}{sc_html}{nota_html}</div>'''

# ---------------------------------------------------------------- pagina
def pagina(slug, L):
    ed = ED.get(slug, {})
    v = CLS.get(slug, {}).get('veredito') or L['veredito']
    fin_html, fin = financeiro(slug, L)
    c = L.get('catalogo') or {}
    camp = c.get('campeao')
    mo = c.get('moeda', 'USD'); sim = {'USD':'US$','GBP':'GBP','EUR':'EUR'}.get(mo, mo)

    hero = ''
    if camp:
        off = ''
        if camp.get('ancora'):
            pct = round((1 - camp['preco']/camp['ancora'])*100)
            off = f'<span class="de">{sim} {camp["ancora"]}</span> <span class="off">-{pct}%</span>'
        hero = f'''<div class="hero-prod"><div class="r"><h3>{esc(camp['titulo'])}</h3>
        <div class="preco">{sim} {camp['preco']} {off}</div>
        <p style="color:var(--dim);font-size:14px;margin-top:8px">Produto campeao identificado pelo cruzamento entre os titulos dos anuncios ativos e os titulos do catalogo.</p></div></div>'''

    angulos = ''.join(f'<div class="op"><h3>{esc(a)}</h3><div class="r">{esc(b)}</div></div>' for a, b in ed.get('angulos', []))
    copiar = ''.join(f'<li style="margin-bottom:10px">{esc(x)}</li>' for x in ed.get('copiar', []))
    stack = ''.join(f'<span>{esc(x)}</span>' for x in (L.get('stack') or []))
    caro = [x for x in (L.get('stack') or []) if x in ('Triple Whale','Vitals','Rebuy','Okendo','Gorgias','Attentive','Postscript')]

    rev = L.get('reviews') or {}
    rev_html = ''
    if rev.get('DISCREPANCIA'):
        rev_html = f'<div class="note danger"><b>Divergencia de prova social.</b> {esc(rev["DISCREPANCIA"])}</div>'
    elif rev.get('alegacao_home'):
        rev_html = (f'<div class="note"><b>Alegacao de home: {fmt(rev["alegacao_home"])} reviews.</b> '
                    f'Nao verificada por API, entao e alegacao de marketing e nao dado. '
                    f'Nao derivei nenhum numero de pedidos a partir dela.</div>')
    else:
        rev_html = f'<div class="note"><b>Contagem de reviews nao obtida.</b> {esc(rev.get("obs") or "App de review nao expoe contagem publica.")}</div>'

    idade = ''
    if L.get('wayback_primeira_captura'):
        idade = f'{esc(L["wayback_primeira_captura"])}' + (f' ({L["idade_dominio_anos"]} anos)' if L.get('idade_dominio_anos') else '')
    else:
        idade = 'sem captura no Wayback'

    # Links do topo: (1) site da loja, (2) biblioteca de anuncios ABERTA (country=ALL, active_status=all)
    _links = []
    dom = L.get('dominio')
    if dom and dom != 'NAO VERIFICADO':
        _links.append(f'<a class="adlib store" href="https://{esc(dom)}" target="_blank" rel="noopener">'
                      f'&#128279; Visitar a loja &middot; {esc(dom)} &rarr;</a>')
    else:
        _links.append('<span class="adlib store off">&#128279; Site da loja nao verificado</span>')
    if L.get('page_id'):
        _adurl = ('https://www.facebook.com/ads/library/?active_status=all&amp;ad_type=all'
                  f'&amp;country=ALL&amp;view_all_page_id={esc(L["page_id"])}')
        _links.append(f'<a class="adlib" href="{_adurl}" target="_blank" rel="noopener">'
                      f'&#128218; Biblioteca de anuncios do Meta (aberta, todos os paises) &rarr;</a>')
    else:
        _links.append('<span class="adlib off">&#128218; Biblioteca de anuncios indisponivel (page_id nao obtido)</span>')
    adlib_btn = '<div class="toplinks">' + ''.join(_links) + '</div>'

    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(L['nome'])}: Raio-X Calcados Masculinos</title>
<link rel="stylesheet" href="estilo.css"></head><body>
{nav(slug)}
<header><div class="wrap">
<span class="tag">Loja {ed.get('ordem','?')} de {len(LOJAS)}</span>
<h1>{esc(L['nome'])}</h1>
<p class="sub">{esc(ed.get('leitura','')[:240])}</p>
<div class="meta">
  <span>{('<a href="https://'+esc(dom)+'" target="_blank" rel="noopener">'+esc(dom)+'</a>') if (dom and dom!='NAO VERIFICADO') else esc(dom)}</span>
  <span>Base: {esc(L.get('pais_base'))}</span>
  <span>{esc(L.get('plataforma'))}</span>
  <span>Dominio desde: {idade}</span>
</div>
<div class="selos" style="margin-top:12px">{selos(slug, L)}</div>
{adlib_btn}
</div></header>

<section><div class="wrap"><h2><span class="n">01</span>Produto campeao e catalogo</h2>
<p class="lead">O que a loja realmente vende, medido no catalogo dela, nao no que ela diz na home.</p>
{hero}{bloco_catalogo(L)}</div></section>

<section><div class="wrap"><h2><span class="n">02</span>Midia paga</h2>
<p class="lead">Contagem real por page_id na Ad Library da Meta. Ativos e historico vem de chamadas separadas; o ritmo vem de uma terceira.</p>
{bloco_midia(L)}</div></section>

<section><div class="wrap"><h2><span class="n">03</span>Angulos que ela usa</h2>
<p class="lead">Lidos nas headlines dos anuncios ativos.</p>
{angulos or '<div class="note">Nenhum angulo distinto identificado alem do catalogo dinamico.</div>'}</div></section>

<section><div class="wrap"><h2><span class="n">04</span>Oferta</h2>
<p class="lead">Preco, ancoragem, bundle, garantia e urgencia, lidos na home e no catalogo.</p>
{bloco_oferta(L)}</div></section>

<section><div class="wrap"><h2><span class="n">05</span>Anatomia do vencedor</h2>
<p class="lead">O ativo mais copiavel: nao o que a loja vende, mas <b>por que o criativo dela ganha</b>. Decodificado a partir das headlines dos anuncios ativos, da oferta e do funil.</p>
{bloco_anatomia(slug)}</div></section>

<section><div class="wrap"><h2><span class="n">06</span>Trafego</h2>
<p class="lead">SimilarWeb via navegador real. E o unico numero de visitas absolutas que da para obter sem assinatura.</p>
{bloco_trafego(L)}</div></section>

<section><div class="wrap"><h2><span class="n">07</span>Faturamento e investimento estimados</h2>
<p class="lead">Tudo aqui e derivado. A tabela separa o que foi medido do que foi aplicado como benchmark, para voce ver de onde vem cada numero.</p>
{fin_html}</div></section>

<section><div class="wrap"><h2><span class="n">08</span>Prova social</h2>
{rev_html}</div></section>

<section><div class="wrap"><h2><span class="n">09</span>Tech stack</h2>
<p class="lead">Extraido do HTML da home. Ferramenta cara instalada e marcador confiavel de porte.</p>
<div class="chips">{stack or '<span>nenhuma identificada</span>'}</div>
{f'<div class="note info" style="margin-top:14px"><b>Marcador de porte:</b> {esc(", ".join(caro))}. Sao ferramentas pagas e caras. Quem assina isso tem volume para justificar.</div>' if caro else ''}
</div></section>

<section><div class="wrap"><h2><span class="n">10</span>Visual e funil</h2>
{bloco_prints(slug, L)}</div></section>

<section><div class="wrap"><h2><span class="n">11</span>O que copiar</h2>
<ul style="color:var(--dim);font-size:15px;padding-left:20px;max-width:820px">{copiar or '<li>Nada. Ver o veredito.</li>'}</ul></div></section>

<section><div class="wrap"><h2><span class="n">12</span>Dados nao obtidos</h2>
<p class="lead">Registrado de proposito. Uma lacuna declarada protege a sua decisao; uma lacuna escondida a envenena.</p>
{bloco_lacunas(slug, L)}</div></section>

<section style="border:none"><div class="wrap"><h2><span class="n">13</span>Veredito: modelo, mercado e nivel</h2>
<p class="lead">Os tres selos da skill. O <b>modelo</b> diz se e replicavel (dropshipping) ou nao (marca); o <b>veredito</b> diz o que fazer; o <b>nivel</b> diz pra qual operador serve.</p>
{bloco_veredito(slug, L)}</div></section>

<footer style="padding:40px 0;color:var(--dim2);font-size:13px"><div class="wrap">
Raio-X de calcados masculinos · coleta de 20/07/2026 · benchmark IRP Commerce {esc(IRP['mes'])}
</div></footer>
</body></html>'''

# ---------------------------------------------------------------- run
if __name__ == '__main__':
    n = 0
    for slug, L in LOJAS:
        with open(os.path.join(BASE, f'loja-{slug}.html'), 'w', encoding='utf-8') as f:
            f.write(pagina(slug, L))
        n += 1
        _cl = CLS.get(slug, {})
        _v = _cl.get('veredito') or L['veredito']
        _extra = f' / {_cl["modelo"]}' if _cl.get('modelo') else ''
        _extra += f' / {_cl["nivel"]}' if _cl.get('nivel') else ''
        print(f'  OK  loja-{slug}.html   [{_v}{_extra}]')
    print(f'\n{n} paginas de loja geradas.')
