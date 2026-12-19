"""Roteiro completo: 'Simulei um Planeta por 5,5 Bilhões de Anos' — planeta NORAK.
Cada capítulo: linhas de narração + planos (shots). Um plano começa na linha `from`
e dura até o começo do próximo plano."""

TITULO = "Simulei um Planeta por 5,5 Bilhões de Anos"
BL, TO, AN, MO, ES = (62, 110, 205), (205, 218, 232), (245, 205, 70), (240, 130, 60), (225, 120, 160)
REGRAS = ["VULCÕES", "CONTINENTES", "GELO", "ASTEROIDES", "MUTAÇÕES"]


def score(a, b, c, d, e):
    return {"title": "PLACAR", "rows": [["BLINDADOS", a, BL], ["TORPEDOS", b, TO], ["MOLAS", c, MO], ["ÂNCORAS", d, AN], ["ESPINHOS", e, ES]]}


REEF = {"terrain": "sea", "groups": {"blind": 3, "torp": 14, "anc": 7, "mola": 12, "esp": 5}, "rocks": 6}

CAPITULOS = [
    # ------------------------------------------------------------------ 1
    dict(id="01_bicho_do_fim", titulo="O bicho do fim", mood="wonder", lines=[
        "Daqui a cinco bilhões e meio de anos, nesse planeta, uma criatura de seis patas vai acender o próprio corpo no escuro de uma caverna.",
        "A luz é azul. E o resto do bando vai responder, um por um, acendendo também.",
        "Esse bicho nasceu de uma bolinha de gordura e metal, no fundo de um oceano que ainda nem tinha nome.",
        "No caminho, o mar vai enferrujar, um asteroide vai cair, um vulcão gigante vai escurecer o céu, e o planeta inteiro vai virar uma bola de neve.",
        "E eu não escrevi nada disso. Eu montei as regras, apertei o play, e fiquei só olhando.",
    ], shots=[
        dict(frm=0, scene="top", p=dict(terrain="night", groups={"esp": 9}, glow=1.0, flies=30, rocks=5, size=1.5, scroll=6), sfx=[[0.5, "glow"], [5.5, "glow"]]),
        dict(frm=2, scene="cells", p=dict(mode="vent", n0=3, cap=30, col="yellow", bubbles=50, grow=1.4, chimney=True), sfx=[[1.0, "pop"], [2.2, "pop"], [3.5, "pop"]]),
        dict(frm=3, scene="planet", p=dict(year=[4.4, 5.1], spin=0.35, over={}, ash=[0, 0.8]), sfx=[[3.0, "rumble"]], hud=dict(year=[4.4, 5.1], speed=1000000)),
        dict(frm=4, scene="planet", p=dict(year=[5.3, 5.5], spin=0.2, zoom=[0.8, 0.9]), hud=dict(year=[5.3, 5.5], speed=100000)),
    ]),
    # ------------------------------------------------------------------ 2
    dict(id="02_planeta_norak", titulo="O planeta Norak", mood="space", lines=[
        "Esse é o Norak. Por enquanto, é só uma bola de pedra derretida, girando sozinha no escuro, com um sol laranja lá longe.",
        "Eu criei uma simulação no computador, com cinco regras.",
        "Um: vulcões, que cospem gás e fazem terra nova. Dois: continentes que andam, batem e se separam. Três: eras do gelo. Quatro: asteroides. E cinco: mutações.",
        "Cada ser vivo nasce um pouquinho diferente dos pais. E eu não escolho qual é a diferença. Nunca.",
        "Tem mais uma regra, e é a mais importante: eu não ajudo ninguém.",
        "A única coisa que eu posso fazer é apertar esse botão vermelho, a Roleta da Catástrofe. Só três vezes. E eu não sei o que vai sair.",
        "Uma última coisa sobre o Norak: ele tem duas luas pequenininhas. Isso quer dizer maré fraquinha, quase nada. Guarda essa informação, porque ela muda tudo mais pra frente.",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=[0.0, 0.004], spin=0.18, zoom=[0.7, 0.85]), hud=dict(year=[0.0, 0.004], speed=100)),
        dict(frm=2, scene="planet", p=dict(year=[0.004, 0.01], spin=0.15), hud=dict(year=[0.004, 0.01], rules=[0, 5], speed=1000)),
        dict(frm=5, scene="planet", p=dict(year=[0.01, 0.02], spin=0.12, cx=[0.35, 0.35]), hud=dict(year=0.015, roulette=dict(target=0, uses=3)), sfx=[[3.0, "tick"], [3.4, "tick"]]),
        dict(frm=6, scene="planet", p=dict(year=[0.02, 0.05], spin=0.12, zoom=[0.82, 0.62]), hud=dict(year=[0.02, 0.05], speed=10000)),
    ]),
    # ------------------------------------------------------------------ 3
    dict(id="03_vida_no_fundo", titulo="A vida nasce no fundo", mood="water", lines=[
        "O Norak esfria devagar. O vapor vira chuva, a chuva cai por milhares de anos, e aparece um oceano fundo, cheio de vulcões submersos.",
        "Durante quase um bilhão de anos, não acontece nada. Nada mesmo. Só água, pedra, e o tempo passando.",
        "Até que, no ano seiscentos e oitenta milhões, no fundo do mar, uma chaminé de pedra começa a cuspir água quente, cheia de metal e enxofre.",
        "Ali, a água quente encontra a água fria, e as moléculas de gordura se juntam sozinhas e formam bolinhas. Elas se formam, flutuam e estouram. Durante meio bilhão de anos.",
        "Até que uma bolinha se fecha em volta de uma molécula que faz cópia de si mesma.",
        "Ela cresce, aperta no meio, e vira duas. Uma coisa que come, cresce e faz cópia de si mesma, está viva. Esse é o primeiro ser vivo do Norak.",
        "Eu vou marcar essa célula com um círculo vermelho, e acompanhar os descendentes dela pelos próximos cinco bilhões de anos.",
        "Os filhos nascem com erros de cópia. Quase sempre o erro não muda nada, ou estraga tudo. Mas, às vezes, ajuda. E aí ele passa para frente. Tudo que vem depois nesse vídeo é erro em cima de erro em cima de erro.",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=[0.05, 0.69], spin=0.2, zoom=0.82, ease=True), hud=dict(year=[0.05, 0.69], speed=1000000)),
        dict(frm=2, scene="cells", p=dict(mode="vent", n0=0, cap=0, bubbles=70, mark=False, caus=0.3, chimney=True), hud=dict(year=0.68), sfx=[[1.0, "rumble"]]),
        dict(frm=3, scene="cells", p=dict(mode="vent", n0=0, cap=0, bubbles=120, mark=False, caus=0.3, scroll=22), hud=dict(year=[0.68, 1.1]), sfx=[[2.0, "pop"], [4.0, "pop"], [6.5, "pop"], [8.0, "pop"]]),
        dict(frm=5, scene="cells", p=dict(mode="vent", n0=2, cap=20, col="yellow", grow=1.8, mark=True), hud=dict(year=1.1), sfx=[[3.0, "chime"]]),
        dict(frm=7, scene="cells", p=dict(mode="vent", n0=2, cap=60, col="mix", grow=2.4, mut=0.5, mark=True), hud=dict(year=[1.1, 1.2], species=[1, 12]), sfx=[[6.0, "blip"]]),
    ]),
    # ------------------------------------------------------------------ 4
    dict(id="04_mar_roxo", titulo="O mar fica roxo", mood="water", lines=[
        "Por uns quinhentos milhões de anos, os descendentes vivem coladinhos na chaminé, no escuro, no calor. Até que uma mutação muda tudo.",
        "Uma célula aprende a viver com um pouco de luz. Ela sobe, chega perto da superfície, e usa o enxofre para fabricar comida.",
        "Só que essas células são roxas. Elas se espalham tanto que, vistas do espaço, o mar inteiro do Norak vira roxo.",
        "Mas lá embaixo, outra mutação aparece. Uma célula verde, que usa só luz e água para fazer comida. Muito melhor.",
        "As verdes crescem, tomam o lugar das roxas, e soltam um lixo. Um gás novo. O oxigênio.",
    ], shots=[
        dict(frm=0, scene="cells", p=dict(mode="vent", n0=10, cap=70, col="mix", grow=2.0, mark=True), hud=dict(year=[1.2, 1.5], species=[40, 400])),
        dict(frm=1, scene="cells", p=dict(mode="purple", n0=14, cap=90, col="purple", grow=2.5, mark=True, caus=0.6), hud=dict(year=[1.5, 1.7], species=[400, 900])),
        dict(frm=2, scene="planet", p=dict(year=[1.1, 1.5], spin=0.3, zoom=0.85), hud=dict(year=[1.1, 1.5], speed=1000000, species=[900, 1400])),
        dict(frm=3, scene="cells", p=dict(mode="green", n0=3, cap=100, col="green", grow=3.0, mark=True, bubbles=80, caus=0.7), hud=dict(year=[1.5, 2.0], species=[1400, 2900]), sfx=[[5.0, "chime"]]),
        dict(frm=4, scene="planet", p=dict(year=[1.6, 2.0], spin=0.3), hud=dict(year=[1.6, 2.0], speed=1000000, species=[2900, 3000])),
    ]),
    # ------------------------------------------------------------------ 5
    dict(id="05_planeta_enferruja", titulo="O planeta enferruja", mood="tense", lines=[
        "Oxigênio é veneno para quase tudo que existia no Norak.",
        "Só que o mar estava cheio de ferro dissolvido, vindo dos vulcões. E o ferro pega o oxigênio, e enferruja.",
        "O ferro vira poeira vermelha e afunda, camada por camada. Durante quase um bilhão de anos, o oceano muda de verde para marrom-avermelhado.",
        "Quando o ferro acaba, o oxigênio sobra. Na água e no ar.",
        "As espécies despencam: de quase três mil, para menos de quatrocentas. A vida existia fazia dois bilhões de anos, e quase acabou por causa do próprio lixo.",
        "A marca vermelha sobrevive numa colônia pequena, escondida perto de uma chaminé, onde o oxigênio quase não chegava.",
        "E agora vem a parte chata. Durante os próximos bilhões de anos, só existe vida de uma célula só. Mesmo acelerando no máximo, não acontece quase nada. Então eu vou pular.",
    ], shots=[
        dict(frm=0, scene="cells", p=dict(mode="green", n0=30, cap=100, col="green", bubbles=120, grow=1.0), hud=dict(year=2.0, species=3000), sfx=[[0.3, "sting"]]),
        dict(frm=1, scene="cells", p=dict(mode="rust", n0=30, cap=90, col="mix", bubbles=100, die=0.0, mark=True), hud=dict(year=[2.0, 2.4], species=[3000, 2910])),
        dict(frm=2, scene="planet", p=dict(year=[2.0, 2.6], spin=0.35, zoom=0.84), hud=dict(year=[2.0, 2.6], speed=1000000)),
        dict(frm=3, scene="cells", p=dict(mode="rust", n0=60, cap=120, col="mix", die=0.25, mark=True, grow=0.8), hud=dict(year=[2.6, 2.7], species=[2910, 1500]), sfx=[[1.0, "rumble"]]),
        dict(frm=4, scene="cells", p=dict(mode="rust", n0=40, cap=120, col="mix", die=0.6, mark=True, grow=0.8), hud=dict(year=[2.7, 2.8], species=[1500, 390])),
        dict(frm=5, scene="cells", p=dict(mode="vent", n0=4, cap=14, col="yellow", mark=True, grow=1.2, bubbles=40), hud=dict(year=2.8, species=390)),
        dict(frm=6, scene="planet", p=dict(year=[2.8, 3.0], spin=0.6, ease=True), hud=dict(year=[2.8, 3.0], speed=100000000, species=[390, 420]), sfx=[[3.0, "whoosh"]]),
    ]),
    # ------------------------------------------------------------------ 6
    dict(id="06_primeiros_corpos", titulo="Os primeiros corpos", mood="wonder", lines=[
        "Ano três bilhões. Uma mutação pequena, pequena demais: depois de se dividir, as células não se separam mais.",
        "Uma vira duas, duas viram quatro, quatro viram oito. E as de fora começam a fazer coisas diferentes das de dentro.",
        "Nascem os primeiros corpos. Bolinhas com cílios, nadando juntas.",
        "E a marca vermelha está num bicho esquisito, de seis pontas, que anda devagar com pezinhos moles. Vou chamar esse povo de Espinhos.",
        "Pouco tempo depois, aparece uma mancha escura em outro bicho. Ele não enxerga formas, mas sabe onde está claro.",
        "E isso é o bastante. Porque, com essa mancha, ele consegue ir atrás de comida. E de outros bichos.",
    ], shots=[
        dict(frm=0, scene="cells", p=dict(mode="shallow", n0=5, cap=16, col="green", grow=1.6, mark=True, caus=0.6), hud=dict(year=3.0), sfx=[[3.0, "pop"]]),
        dict(frm=1, scene="cells", p=dict(mode="shallow", n0=3, cap=60, col="mix", grow=3.0, mut=0.4, mark=True, caus=0.6), hud=dict(year=3.0, species=[420, 700])),
        dict(frm=3, scene="top", p=dict(terrain="sea", groups={"esp": 8}, rocks=4, size=1.6, track={"brasa": ("esp", 0)}), hud=dict(year=3.05, tags=[dict(track="brasa", label="MARCA VERMELHA", ring=True)]), sfx=[[1.0, "chime"]]),
        dict(frm=4, scene="top", p=dict(terrain="sea", groups={"esp": 6, "mola": 10}, rocks=4, size=1.4), hud=dict(year=3.08, species=[700, 1200])),
    ]),
    # ------------------------------------------------------------------ 7
    dict(id="07_cinco_grupos", titulo="A corrida dos cinco grupos", mood="wonder", lines=[
        "Vinte milhões de anos depois, acontece a primeira caçada do Norak. E com predador, a evolução acelera.",
        "Em pouco tempo, o fundo do mar vira um recife cheio de vida. E cinco grupos vão importar até o final.",
        "Os Blindados: casca dura, andam no fundo, comendo tudo que não foge.",
        "Os Torpedos: sem casca, compridos, finos, os mais rápidos do mar.",
        "As Âncoras: grudam na pedra e filtram água o dia inteiro, sem sair do lugar.",
        "As Molas: um monte de perninhas e uma mola no rabo. Chegou perto, elas pulam longe.",
        "E os Espinhos, os meus. Lentos, sem casca, e com um gosto tão ruim que quase ninguém repete.",
        "Esse é o placar. Se você tivesse que apostar, qual desses cinco vira o bicho de seis patas do começo do vídeo? Deixa nos comentários.",
    ], shots=[
        dict(frm=0, scene="top", p=dict(terrain="sea", groups={"mola": 4, "esp": 3, "torp": 2}, rocks=4, size=1.5), hud=dict(year=3.1), sfx=[[5.0, "whoosh"]]),
        dict(frm=1, scene="top", p=dict(**REEF), hud=dict(year=[3.1, 3.12], score=score(308, 165, 109, 46, 13)), sfx=[[1.0, "chime"]]),
        dict(frm=2, scene="top", p=dict(terrain="sea", groups={"blind": 5, "mola": 4, "anc": 3}, rocks=5, size=1.6), hud=dict(year=3.12, score=score(308, 165, 109, 46, 13))),
        dict(frm=3, scene="top", p=dict(terrain="sea", groups={"torp": 18, "mola": 6}, rocks=5, size=1.5), hud=dict(year=3.12, score=score(308, 165, 109, 46, 13))),
        dict(frm=4, scene="top", p=dict(terrain="sea", groups={"anc": 10, "blind": 1, "mola": 3}, rocks=5, size=1.6), hud=dict(year=3.12, score=score(308, 165, 109, 46, 13))),
        dict(frm=5, scene="top", p=dict(terrain="sea", groups={"mola": 14, "torp": 3}, rocks=5, size=1.5), hud=dict(year=3.12, score=score(308, 165, 109, 46, 13))),
        dict(frm=6, scene="top", p=dict(terrain="sea", groups={"esp": 7, "blind": 1}, rocks=5, size=1.7), hud=dict(year=3.12, score=score(308, 165, 109, 46, 13))),
        dict(frm=7, scene="top", p=dict(**REEF), hud=dict(year=3.12, score=score(308, 165, 109, 46, 13)), sfx=[[1.0, "blip"]]),
    ]),
    # ------------------------------------------------------------------ 8
    dict(id="08_um_dia_no_recife", titulo="Um dia no recife", mood="water", lines=[
        "Vamos para um recife específico. Esse cascudão é o Capitão Seis, o sexto bicho que eu marquei. Do tamanho de uma tampa de panela. Nada fura a casca dele.",
        "E ali do lado, essa é a Dona Brasa, a Espinho que carrega a marca vermelha.",
        "Velocidade real. De manhã, os Torpedos caçam as Molas. As Molas disparam para todo lado. E o Torpedo quase sempre erra.",
        "O Capitão Seis passa do lado da Dona Brasa e nem olha. Ele provou Espinho uma vez, quando era jovem, e nunca mais quis.",
        "Aí acontece uma coisa que eu não esperava. Lembra das duas luas? Hoje elas se alinham, e a maré, que quase não existe aqui, baixa um pouquinho. Só um pouquinho.",
        "A Dona Brasa fica presa numa poça quente, com quase nenhum oxigênio. Ela sobe na pedra, fica com metade do corpo para fora, e espera seis horas até o mar voltar. A pele dela aguenta o ar.",
    ], shots=[
        dict(frm=0, scene="top", p=dict(terrain="sea", groups={"blind": 2, "esp": 2, "mola": 5, "anc": 4, "torp": 4}, rocks=6, size=1.7, track={"cap": ("blind", 0), "brasa": ("esp", 0)}),
             hud=dict(year=3.2, tags=[dict(track="cap", label="CAPITÃO SEIS", color=[255, 220, 60])])),
        dict(frm=1, scene="top", p=dict(terrain="sea", groups={"blind": 2, "esp": 2, "mola": 5, "anc": 4, "torp": 4}, rocks=6, size=1.7, track={"cap": ("blind", 0), "brasa": ("esp", 0)}),
             hud=dict(year=3.2, tags=[dict(track="brasa", label="DONA BRASA", ring=True, color=[235, 60, 60])]), sfx=[[1.0, "chime"]]),
        dict(frm=2, scene="top", p=dict(terrain="sea", groups={"blind": 2, "esp": 2, "mola": 12, "anc": 4, "torp": 6}, rocks=6, size=1.6, track={"cap": ("blind", 0)}), hud=dict(year=3.2, speed=1),
             sfx=[[2.0, "splash"], [4.0, "splash"], [6.0, "splash"]]),
        dict(frm=3, scene="top", p=dict(terrain="sea", groups={"blind": 1, "esp": 1, "anc": 3, "mola": 4}, rocks=4, size=2.0, track={"cap": ("blind", 0), "brasa": ("esp", 0)}), hud=dict(year=3.2, speed=1, tags=[dict(track="cap", label="CAPITÃO SEIS")])),
        dict(frm=4, scene="top", p=dict(terrain="sea", groups={"esp": 2, "anc": 2}, rocks=3, size=2.0, tide=[0, 1], track={"brasa": ("esp", 0)}), hud=dict(year=3.2, speed=1), sfx=[[3.0, "whoosh"]]),
        dict(frm=5, scene="top", p=dict(terrain="sea", groups={"esp": 1, "anc": 2}, rocks=3, size=2.2, tide=[1, 1], track={"brasa": ("esp", 0)}), hud=dict(year=3.2, speed=1, tags=[dict(track="brasa", label="DONA BRASA", ring=True, color=[235, 60, 60])])),
    ]),
    # ------------------------------------------------------------------ 9
    dict(id="09_corrida_armamentista", titulo="A corrida armamentista", mood="tense", lines=[
        "Agora eu acelero. Os Blindados ganham garras. As Molas aprendem a pular mais longe. Os Torpedos ficam mais rápidos.",
        "E os Espinhos, que não fogem e nem brigam, ficam cada vez mais coloridos. Cada cor é um aviso: eu sou veneno.",
        "Ano três bilhões e oitocentos milhões. Olha o placar.",
        "Quatrocentos Blindados. Duzentos Torpedos. Cento e cinquenta Molas. Oitenta Âncoras. E trinta Espinhos.",
        "Os Espinhos são os últimos. Mas eles ainda estão aqui.",
    ], shots=[
        dict(frm=0, scene="top", p=dict(**REEF, size=1.4, claws=[0, 1]), hud=dict(year=[3.2, 3.5], speed=100000, score=score(308, 165, 109, 46, 13))),
        dict(frm=1, scene="top", p=dict(**REEF, size=1.4, claws=1, toxic=[0, 1]), hud=dict(year=[3.5, 3.8], speed=100000, score=score(360, 190, 140, 70, 22))),
        dict(frm=2, scene="planet", p=dict(year=[3.7, 3.8], spin=0.3), hud=dict(year=[3.7, 3.8], speed=1000000)),
        dict(frm=3, scene="top", p=dict(terrain="sea", groups={"blind": 4, "torp": 10, "anc": 6, "mola": 9, "esp": 5}, rocks=6, size=1.5, claws=1, toxic=1),
             hud=dict(year=3.8, score=score(400, 200, 150, 80, 30)), sfx=[[1.0, "blip"], [2.2, "blip"], [3.4, "blip"], [4.6, "blip"], [5.8, "blip"]]),
        dict(frm=4, scene="top", p=dict(terrain="sea", groups={"esp": 7}, rocks=5, size=1.9, toxic=1), hud=dict(year=3.8, score=score(400, 200, 150, 80, 30))),
    ]),
    # ------------------------------------------------------------------ 10
    dict(id="10_roleta_asteroide", titulo="Roleta 1: asteroide", mood="tense", lines=[
        "Chegou a hora de usar o botão vermelho. Primeira vez.",
        "A roleta gira... gira... e para em: asteroide.",
        "Uma rocha do tamanho de uma cidade vem na direção do Norak. Eu não posso fazer nada. É a regra.",
        "O impacto levanta uma nuvem de poeira que cobre o planeta por anos. O mar esfria. A luz some.",
        "Dos quatrocentos Blindados, sobram trinta. Os Torpedos dependiam das Molas, e passam fome. As Molas dependiam das algas, e também.",
        "E quem sobra? Quem come pouco e fica escondido na lama. Os Espinhos. A Dona Brasa sobrevive.",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=3.85, spin=0.1, cx=[0.35, 0.35]), hud=dict(year=3.85, roulette=dict(target=0, uses=3, press_at=3.0)), sfx=[[3.0, "blip"]]),
        dict(frm=1, scene="planet", p=dict(year=3.85, spin=0.1, cx=[0.35, 0.35]), hud=dict(year=3.85, roulette=dict(target=0, uses=3, press_at=0.2, tick=True)), sfx=[[0.2, "blip"], [0.6, "tick"], [1.0, "tick"], [1.5, "tick"], [2.1, "tick"], [2.8, "tick"], [3.6, "tick"], [4.4, "chime"]]),
        dict(frm=2, scene="planet", p=dict(year=3.85, impact_at=5.0, lon=0.3, lat=0.15, spin=0.0, zoom=0.82, cx=0.5), hud=dict(year=3.85, speed=1), sfx=[[5.0, "boom"]], fx=[["flash", 5.0], ["shake", 5.0, 1.6]]),
        dict(frm=3, scene="planet", p=dict(year=[3.85, 3.9], impact_at=-2.0, lon=0.3, lat=0.15, ash=[0.9, 1.0], spin=0.02), hud=dict(year=[3.85, 3.9], speed=100000), sfx=[[0.5, "rumble"]]),
        dict(frm=4, scene="top", p=dict(terrain="sea", groups={"blind": 1, "torp": 3, "mola": 2, "esp": 7, "anc": 2}, rocks=5, size=1.5, tint=[40, 30, 30, 0.35]), hud=dict(year=3.9, score=score(30, 12, 20, 10, 25), species=[40000, 6000])),
        dict(frm=5, scene="top", p=dict(terrain="sea", groups={"esp": 6}, rocks=5, size=2.0, toxic=1, tint=[40, 30, 30, 0.2], track={"brasa": ("esp", 0)}), hud=dict(year=3.9, tags=[dict(track="brasa", label="DONA BRASA", ring=True, color=[235, 60, 60])])),
    ]),
    # ------------------------------------------------------------------ 11
    dict(id="11_vida_sai_da_agua", titulo="A vida sai da água", mood="wonder", lines=[
        "Passam-se cem milhões de anos. A poeira baixa, e o mar se reabre.",
        "Mas tem um lugar que ninguém tinha ido: a terra. Era pedra pelada, sem comida. Até que as plantas chegam.",
        "Primeiro a costa fica verde. Depois os vales dos rios. Depois quase o continente inteiro.",
        "Os descendentes da Dona Brasa chegam primeiro. Eles ficaram cada vez mais tempo fora da água, até que um deles não voltou mais.",
        "Quarenta milhões de anos depois, os seis braços ficam grossos, e eles andam na lama.",
        "Mas a paz dura pouco. Os Blindados que sobraram vêm atrás. A casca dura que protege também segura a umidade do corpo.",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=[3.9, 4.0], spin=0.25), hud=dict(year=[3.9, 4.0], speed=1000000)),
        dict(frm=1, scene="top", p=dict(terrain="sea", groups={"anc": 3}, rocks=9, size=1.5, tide=1), hud=dict(year=4.0, speed=10000)),
        dict(frm=2, scene="planet", p=dict(year=[4.0, 4.3], spin=0.3, zoom=[0.8, 1.2]), hud=dict(year=[4.0, 4.3], speed=10000000)),
        dict(frm=3, scene="top", p=dict(terrain="grass", groups={"esp": 3}, trees=2, rocks=3, size=1.8), hud=dict(year=4.3, speed=10000), sfx=[[3.0, "splash"]]),
        dict(frm=4, scene="top", p=dict(terrain="grass", groups={"esp": 8}, trees=4, rocks=3, size=1.6, flies=10), hud=dict(year=4.3, speed=10000)),
        dict(frm=5, scene="top", p=dict(terrain="grass", groups={"esp": 6, "blind": 3}, trees=4, rocks=3, size=1.6, claws=1), hud=dict(year=4.3, speed=10000), sfx=[[1.5, "sting"]]),
    ]),
    # ------------------------------------------------------------------ 12
    dict(id="12_primeiras_florestas", titulo="As primeiras florestas", mood="wonder", lines=[
        "Aparecem as primeiras florestas: plantas parecidas com samambaias, de dez metros de altura.",
        "Os Espinhos aprendem a subir nos troncos, onde os Blindados, pesados demais, não alcançam.",
        "Uma noite na floresta, velocidade real. Um Blindado do tamanho de um gato come folhas caídas no chão.",
        "Um galho fino quebra, e uma Espinho cai bem do lado dele. O Blindado cheira, vira de lado, e vai embora. O gosto ruim veio junto com ela, do fundo do mar.",
        "Ela sobe de volta, devagar. E presta atenção no jeito que ela sobe: duas pontas seguram, duas empurram, e as duas de cima ficam livres, procurando o próximo apoio.",
        "Guarda esse detalhe. Duas patas livres vão importar bastante.",
    ], shots=[
        dict(frm=0, scene="top", p=dict(terrain="grass", groups={"esp": 4}, trees=9, rocks=2, size=1.5, flies=10), hud=dict(year=4.35, speed=10000)),
        dict(frm=1, scene="top", p=dict(terrain="grass", groups={"esp": 6, "blind": 3}, trees=10, rocks=2, size=1.5), hud=dict(year=4.4, speed=10000)),
        dict(frm=2, scene="top", p=dict(terrain="night", groups={"blind": 1, "esp": 1}, rocks=5, flies=30, size=2.0, track={"b": ("blind", 0)}), hud=dict(year=4.4, speed=1)),
        dict(frm=3, scene="top", p=dict(terrain="night", groups={"blind": 1, "esp": 1}, rocks=5, flies=30, size=2.2, track={"brasa": ("esp", 0)}), hud=dict(year=4.4, speed=1, tags=[dict(track="brasa", label="DONA BRASA", ring=True, color=[235, 60, 60])]), sfx=[[3.0, "pop"]]),
        dict(frm=4, scene="top", p=dict(terrain="grass", groups={"esp": 3}, trees=12, size=2.4, track={"brasa": ("esp", 0)}), hud=dict(year=4.4, speed=1, tags=[dict(track="brasa", label="DONA BRASA", ring=True, color=[235, 60, 60])])),
        dict(frm=5, scene="top", p=dict(terrain="grass", groups={"esp": 3}, trees=12, size=2.8, speed=0.3), hud=dict(year=4.4, speed=1), sfx=[[0.5, "chime"]]),
    ]),
    # ------------------------------------------------------------------ 13
    dict(id="13_continentes", titulo="Os continentes se juntam", mood="space", lines=[
        "Enquanto isso, lá embaixo, o chão não para. Os continentes andam, uns centímetros por ano.",
        "Em duzentos milhões de anos, todos se juntam num supercontinente gigante.",
        "O problema: no meio de um continente desse tamanho, a chuva não chega.",
        "O centro vira deserto. Quente de dia, congelando de noite. E a vida fica espremida nas bordas.",
        "Quem tem pouca água e pouca comida precisa ser pequeno e esperto. A competição aperta, e a evolução vira uma briga de faca.",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=[4.4, 4.5], spin=0.3, zoom=0.82), hud=dict(year=[4.4, 4.5], speed=10000000)),
        dict(frm=1, scene="planet", p=dict(year=[4.5, 4.7], spin=0.25, zoom=[0.82, 0.9]), hud=dict(year=[4.5, 4.7], speed=10000000), sfx=[[2.0, "rumble"]]),
        dict(frm=2, scene="planet", p=dict(year=[4.7, 4.75], spin=0.2, zoom=1.0), hud=dict(year=[4.7, 4.75], speed=1000000)),
        dict(frm=3, scene="top", p=dict(terrain="desert", groups={"esp": 6, "blind": 2}, rocks=8, size=1.7, scroll=4), hud=dict(year=4.75, speed=10000)),
        dict(frm=4, scene="top", p=dict(terrain="desert", groups={"esp": 9, "blind": 2}, rocks=8, size=1.4, claws=1, toxic=1), hud=dict(year=4.78, speed=10000, species=[9000, 5000])),
    ]),
    # ------------------------------------------------------------------ 14
    dict(id="14_roleta_supervulcao", titulo="Roleta 2: supervulcão", mood="tense", lines=[
        "Segunda vez no botão vermelho. A roleta gira, gira, e para em: supervulcão.",
        "O vulcão abre uma rachadura de quilômetros. Cospe lava, cinza e gás por quase um milhão de anos.",
        "O céu fica cinza. A chuva vira ácida. E depois, com o sol bloqueado, o Norak começa a esfriar.",
        "As florestas morrem. Os desertos congelam. As espécies caem de novo, pela metade.",
        "O planeta que era verde... vira branco.",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=4.8, spin=0.1, cx=[0.35, 0.35]), hud=dict(year=4.8, roulette=dict(target=1, uses=2, press_at=0.5)), sfx=[[0.5, "blip"], [1.2, "tick"], [1.9, "tick"], [2.7, "tick"], [3.6, "tick"], [5.0, "chime"]]),
        dict(frm=1, scene="planet", p=dict(year=[4.8, 4.85], spin=0.1, over=dict(lava=[0.0, 0.35]), ash=[0, 0.6], zoom=[0.82, 1.1]), hud=dict(year=[4.8, 4.85], speed=100000), sfx=[[0.5, "boom"], [1.5, "rumble"]], fx=[["flash", 0.5], ["shake", 0.5, 2.0]]),
        dict(frm=2, scene="planet", p=dict(year=[4.85, 4.95], spin=0.2, ash=[0.6, 1.0]), hud=dict(year=[4.85, 4.95], speed=1000000)),
        dict(frm=3, scene="top", p=dict(terrain="snow", groups={"esp": 6}, rocks=5, size=1.7, flakes=90), hud=dict(year=4.95, speed=10000, species=[5000, 2500])),
        dict(frm=4, scene="planet", p=dict(year=[4.95, 5.02], spin=0.15), hud=dict(year=[4.95, 5.02], speed=1000000), sfx=[[0.3, "sting"]]),
    ]),
    # ------------------------------------------------------------------ 15
    dict(id="15_bola_de_neve", titulo="A bola de neve", mood="space", lines=[
        "Ano cinco bilhões. O Norak vira uma bola de neve. Quase tudo é gelo. A vida só existe em dois lugares: perto dos vulcões, e debaixo da terra.",
        "Os Blindados grandes não aguentam. Os Torpedos ficam presos no mar congelado, e só sobram os que moram perto das chaminés.",
        "Os Espinhos, que nunca precisaram de muito, se escondem em cavernas quentes e aprendem a viver no escuro.",
        "No escuro, olho não serve para nada. Então uma mutação aparece: uma luz no corpo. Fraquinha, azul. Os primeiros bichos que brilham do Norak.",
        "E olha o que acontece: eles brilham, e os outros se aproximam. Brilho vira sinal de comida, de perigo... e de companhia.",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=[5.0, 5.05], spin=0.12, zoom=[0.8, 0.9]), hud=dict(year=[5.0, 5.05], speed=1000000)),
        dict(frm=1, scene="top", p=dict(terrain="snow", groups={"blind": 2, "esp": 3}, rocks=5, size=1.7, flakes=150, scroll=3), hud=dict(year=5.05, speed=10000, species=[2500, 900])),
        dict(frm=2, scene="top", p=dict(terrain="night", groups={"esp": 7}, rocks=6, size=1.8, flies=10), hud=dict(year=5.1, speed=10000)),
        dict(frm=3, scene="top", p=dict(terrain="night", groups={"esp": 5}, rocks=6, size=2.0, glow=0.6, flies=14), hud=dict(year=5.12, speed=1000), sfx=[[3.0, "glow"]]),
        dict(frm=4, scene="top", p=dict(terrain="night", groups={"esp": 9}, rocks=6, size=1.9, glow=1.0, flies=20), hud=dict(year=5.15, speed=1000), sfx=[[0.5, "glow"], [3.0, "glow"]]),
    ]),
    # ------------------------------------------------------------------ 16
    dict(id="16_roleta_raio", titulo="Roleta 3: raio cósmico", mood="tense", lines=[
        "Terceiro e último uso. A roleta gira... e para em: raio cósmico.",
        "Uma estrela explode a milhares de anos-luz daqui, e um jato de radiação atinge o Norak. Em segundos, o lado que está virado para a luz é fritado.",
        "A camada de gás que protege o planeta fica estragada por mil anos. Quem vive na superfície, em campo aberto, morre.",
        "Mas quem estava debaixo da terra, dentro das cavernas, sobrevive. Os brilhantes sobrevivem.",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=5.2, spin=0.1, cx=[0.35, 0.35]), hud=dict(year=5.2, roulette=dict(target=5, uses=1, press_at=0.5)), sfx=[[0.5, "blip"], [1.2, "tick"], [1.9, "tick"], [2.7, "tick"], [3.6, "tick"], [5.0, "chime"]]),
        dict(frm=1, scene="planet", p=dict(year=[5.2, 5.21], spin=0.3, zoom=0.85), hud=dict(year=[5.2, 5.21], speed=100), sfx=[[4.0, "whoosh"], [6.0, "boom"]], fx=[["flash", 6.0], ["shake", 6.0, 1.5]]),
        dict(frm=2, scene="top", p=dict(terrain="grass", groups={"esp": 7, "blind": 3}, trees=7, size=1.6, tint=[255, 255, 255, 0.0]), hud=dict(year=5.21, speed=1000, species=[900, 120]), sfx=[[0.5, "sting"]], fx=[["flash", 0.3]]),
        dict(frm=3, scene="top", p=dict(terrain="night", groups={"esp": 7}, rocks=6, size=2.0, glow=1.0, flies=20), hud=dict(year=5.25, speed=1000), sfx=[[1.0, "glow"]]),
    ]),
    # ------------------------------------------------------------------ 17
    dict(id="17_o_fim", titulo="O bicho do começo", mood="wonder", lines=[
        "Cinco bilhões e quinhentos milhões de anos. O gelo recua. O Norak volta a ficar verde.",
        "Os Espinhos que saíram das cavernas já são outra coisa. Seis patas, duas delas livres, que seguram, apontam, carregam. E o corpo inteiro brilha.",
        "E uma noite, numa caverna, um deles faz uma coisa que ninguém tinha feito nesse planeta. Ele pisca. Três vezes. E espera.",
        "E do fundo da caverna, outro bicho responde. Três piscadas. E mais um. E mais um.",
        "A primeira conversa do Norak.",
        "A bolinha que nasceu numa chaminé, no escuro do mar, cinco bilhões e meio de anos antes, chegou até aqui. Nesse bicho. E eu não escrevi uma linha dessa história.",
        "Se você gostou, se inscreve, porque o próximo planeta é ainda mais estranho. E me conta nos comentários: em qual grupo você apostou? Eu aposto que a maioria ia de Torpedo, né?",
    ], shots=[
        dict(frm=0, scene="planet", p=dict(year=[5.3, 5.5], spin=0.25, zoom=[0.8, 0.95]), hud=dict(year=[5.3, 5.5], speed=1000000)),
        dict(frm=1, scene="top", p=dict(terrain="night", groups={"esp": 8}, rocks=6, size=2.0, glow=1.0, flies=24, claws=0), hud=dict(year=5.5, speed=1)),
        dict(frm=2, scene="top", p=dict(terrain="night", groups={"esp": 2}, rocks=4, size=3.2, glow=1.0, flies=20, speed=0.3), hud=dict(year=5.5, speed=1), sfx=[[7.0, "glow"], [8.0, "glow"], [9.0, "glow"]]),
        dict(frm=3, scene="top", p=dict(terrain="night", groups={"esp": 10}, rocks=6, size=2.0, glow=1.0, flies=26), hud=dict(year=5.5, speed=1), sfx=[[0.5, "glow"], [1.5, "glow"], [2.5, "glow"], [3.2, "glow"]]),
        dict(frm=4, scene="planet", p=dict(year=5.5, spin=0.12, zoom=[0.8, 0.7]), hud=dict(year=5.5), sfx=[[0.3, "chime"]]),
        dict(frm=5, scene="cells", p=dict(mode="vent", n0=2, cap=2, col="yellow", bubbles=60, mark=True), hud=dict(year=0.68)),
        dict(frm=6, scene="planet", p=dict(year=5.5, spin=0.15, zoom=[0.7, 0.62]), hud=dict(year=5.5)),
        dict(frm="tail", scene="card", p=dict(lines=[["NORAK", 120, [255, 226, 110]], ["5,5 BILHÕES DE ANOS", 64, [240, 240, 240]], ["PRÓXIMO PLANETA EM BREVE", 40, [170, 160, 90]]])),
    ], tail=5.0),
]


def by_id(cid):
    for c in CAPITULOS:
        if c["id"] == cid or c["id"].startswith(cid):
            return c
    raise KeyError(cid)
