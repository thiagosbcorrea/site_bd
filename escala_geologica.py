import re
import unicodedata


def normalizar(texto):
    """Devolve o texto em minúsculas e sem acentos, para comparar."""
    texto = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in texto if not unicodedata.combining(c)).lower().strip()


# Cores no padrão da Comissão Internacional de Estratigrafia (ICS)
COR_EON = {"Fanerozoico": "#9AD9DD", "Pré-Cambriano": "#F74370"}
COR_ERA = {"Cenozoico": "#F2F91D", "Mesozoico": "#67C5CA", "Paleozoico": "#99C08D"}


def _periodo(eon, era, nome, cor, idade_ma, duracao, termos):
    return {
        "eon": eon,
        "era": era,
        "periodo": nome,
        "cor": cor,
        "idade_ma": idade_ma,   # intervalo em milhões de anos
        "duracao": duracao,     # só usada para dar altura proporcional à linha
        "termos": termos,       # palavras que identificam o período no banco
    }


# Do mais recente (topo) ao mais antigo (base)
ESCALA = [
    _periodo("Fanerozoico", "Cenozoico", "Quaternário", "#F9F97F", "0 – 2,6", 2.6,
             ["quaternario", "holoceno", "pleistoceno"]),
    _periodo("Fanerozoico", "Cenozoico", "Neógeno", "#FFE619", "2,6 – 23", 20,
             ["neogeno", "plioceno", "mioceno"]),
    _periodo("Fanerozoico", "Cenozoico", "Paleógeno", "#FD9A52", "23 – 66", 43,
             ["paleogeno", "oligoceno", "eoceno", "paleoceno"]),
    _periodo("Fanerozoico", "Mesozoico", "Cretáceo", "#7FC64E", "66 – 145", 79,
             ["cretaceo", "berriasiano", "valanginiano", "hauteriviano",
              "barremiano", "aptiano", "albiano", "cenomaniano", "turoniano",
              "coniaciano", "santoniano", "campaniano", "maastrichtiano"]),
    _periodo("Fanerozoico", "Mesozoico", "Jurássico", "#34B2C9", "145 – 201", 56,
             ["jurassico", "hettangiano", "sinemuriano", "pliensbaquiano",
              "toarciano", "aaleniano", "bajociano", "batoniano", "caloviano",
              "oxfordiano", "kimeridgiano", "titoniano"]),
    _periodo("Fanerozoico", "Mesozoico", "Triássico", "#812B92", "201 – 252", 50,
             ["triassico", "induano", "olenekiano", "anisiano", "ladiniano",
              "carniano", "noriano", "retiano"]),
    _periodo("Fanerozoico", "Paleozoico", "Permiano", "#F04028", "252 – 299", 47,
             ["permiano", "cisuraliano", "guadalupiano", "lopingiano"]),
    _periodo("Fanerozoico", "Paleozoico", "Carbonífero", "#67A599", "299 – 359", 60,
             ["carbonifero", "mississippiano", "pensilvaniano"]),
    _periodo("Fanerozoico", "Paleozoico", "Devoniano", "#CB8C37", "359 – 419", 60,
             ["devoniano"]),
    _periodo("Fanerozoico", "Paleozoico", "Siluriano", "#B3E1B6", "419 – 444", 25,
             ["siluriano"]),
    _periodo("Fanerozoico", "Paleozoico", "Ordoviciano", "#009270", "444 – 485", 41,
             ["ordoviciano"]),
    _periodo("Fanerozoico", "Paleozoico", "Cambriano", "#7FA056", "485 – 539", 54,
             ["cambriano"]),
    _periodo("Pré-Cambriano", None, "Proterozoico, Arqueano e Hadeano", "#F74370", "mais de 539", 40,
             ["precambriano", "proterozoico", "neoproterozoico", "mesoproterozoico",
              "paleoproterozoico", "arqueano", "hadeano", "ediacarano"]),
]


def cor_texto(cor):
    """Texto branco sobre cores escuras e escuro sobre cores claras."""
    r, g, b = (int(cor[i:i + 2], 16) for i in (1, 3, 5))
    return "#ffffff" if 0.299 * r + 0.587 * g + 0.114 * b < 140 else "#222222"


def _agrupar(linhas, chave):
    """Calcula o rowspan: a primeira linha de cada grupo recebe o tamanho
    do grupo e as demais recebem 0."""
    i = 0
    while i < len(linhas):
        j = i + 1
        while j < len(linhas) and linhas[j][chave] == linhas[i][chave]:
            j += 1
        linhas[i][chave + "_span"] = j - i
        for k in range(i + 1, j):
            linhas[k][chave + "_span"] = 0
        i = j


def montar_escala(resultados):
    """Encaixa cada linha da consulta (unidade + idade geológica) no período
    correspondente da escala. Devolve (linhas_da_tabela, sem_periodo, resumo)."""
    grupos = {p["periodo"]: [] for p in ESCALA}
    sem_periodo = []

    for r in resultados:
        texto = normalizar(r["idade_geologica"])
        texto = re.sub(r"pre[\s-]*cambriano", "precambriano", texto)

        for p in ESCALA:
            if any(re.search(rf"\b{termo}\b", texto) for termo in p["termos"]):
                grupos[p["periodo"]].append(r)
                break
        else:
            sem_periodo.append(r)

    totais = {
        nome: sum(item["total_fosseis"] for item in itens)
        for nome, itens in grupos.items()
    }
    maximo = max(totais.values()) or 1

    linhas = []
    for p in ESCALA:
        nome = p["periodo"]
        cor_era = COR_ERA.get(p["era"])
        linhas.append({
            **p,
            "itens": grupos[nome],
            "total": totais[nome],
            "largura": round(100 * totais[nome] / maximo),
            "altura": round(56 + p["duracao"] * 0.7),
            "cor_eon": COR_EON[p["eon"]],
            "cor_era": cor_era,
            "texto": cor_texto(p["cor"]),
            "texto_eon": cor_texto(COR_EON[p["eon"]]),
            "texto_era": cor_texto(cor_era) if cor_era else None,
        })

    _agrupar(linhas, "eon")
    _agrupar(linhas, "era")

    com_fosseis = [linha for linha in linhas if linha["total"]]
    resumo = {
        "total": sum(r["total_fosseis"] for r in resultados),
        "periodos": len(com_fosseis),
        "maior": max(com_fosseis, key=lambda l: l["total"])["periodo"] if com_fosseis else None,
    }

    return linhas, sem_periodo, resumo