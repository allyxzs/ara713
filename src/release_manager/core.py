"""Núcleo do ARA 713: semver de verdade, plano de release e cadência."""
import hashlib
import json
import re
from dataclasses import dataclass
from datetime import date
from statistics import median

_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$")


@dataclass(frozen=True)
class Versao:
    maior: int
    menor: int
    correcao: int
    pre: tuple = ()
    build: str = ""

    def __str__(self):
        s = f"{self.maior}.{self.menor}.{self.correcao}"
        if self.pre:
            s += "-" + ".".join(str(p) for p in self.pre)
        if self.build:
            s += "+" + self.build
        return s

    @property
    def tag(self):
        return "v" + str(self).split("+")[0]


def analisar_versao(texto):
    m = _RE.match(str(texto).strip())
    if not m:
        raise ValueError(f"versão inválida: {texto!r} (esperado X.Y.Z[-pre][+build])")
    maior, menor, correcao = (int(m.group(i)) for i in (1, 2, 3))
    for parte in (m.group(1), m.group(2), m.group(3)):
        if len(parte) > 1 and parte.startswith("0"):
            raise ValueError(f"zero à esquerda não é semver: {texto!r}")
    pre = ()
    if m.group(4):
        pre = tuple(int(p) if p.isdigit() else p for p in m.group(4).split("."))
        if any(p == "" for p in m.group(4).split(".")):
            raise ValueError(f"pré-lançamento inválido: {texto!r}")
    return Versao(maior, menor, correcao, pre, m.group(5) or "")


def _chave_pre(pre):
    # Regra semver: sem pré > com pré; numérico < alfanumérico; menos campos < mais.
    if not pre:
        return (1,)
    return (0, tuple((0, p, "") if isinstance(p, int) else (1, 0, p) for p in pre))


def comparar(a, b):
    """-1, 0 ou 1 pela precedência semver (build ignorado)."""
    va, vb = analisar_versao(a), analisar_versao(b)
    ka = (va.maior, va.menor, va.correcao, _chave_pre(va.pre))
    kb = (vb.maior, vb.menor, vb.correcao, _chave_pre(vb.pre))
    return (ka > kb) - (ka < kb)


def bump(versao, tipo):
    v = analisar_versao(versao)
    if tipo == "major":
        return Versao(v.maior + 1, 0, 0)
    if tipo == "minor":
        return Versao(v.maior, v.menor + 1, 0)
    if tipo == "patch":
        return Versao(v.maior, v.menor, v.correcao + 1)
    if tipo == "prerelease":
        if v.pre:
            pre = list(v.pre)
            for i in range(len(pre) - 1, -1, -1):
                if isinstance(pre[i], int):
                    pre[i] += 1
                    break
            else:
                pre.append(1)
            return Versao(v.maior, v.menor, v.correcao, tuple(pre))
        return Versao(v.maior, v.menor, v.correcao + 1, ("rc", 1))
    raise ValueError(f"tipo de bump inválido: {tipo!r} (major/minor/patch/prerelease)")


def validar_tag(tag):
    """Tag de release aceita: vX.Y.Z[-pre] exata, sem build."""
    if not str(tag).startswith("v"):
        return False
    try:
        v = analisar_versao(tag)
    except ValueError:
        return False
    return not v.build and str(tag) == v.tag


def plano(atual, tipo, projeto="projeto"):
    nova = bump(atual, tipo)
    passos = [
        f"congelar branch release/{nova.maior}.{nova.menor}.x a partir da main",
        "rodar suíte completa e demo determinística",
        f"atualizar CHANGELOG.md com a seção [{nova}]",
        f"criar tag anotada {nova.tag} (nunca mover tag publicada)",
        f"gerar artefatos {projeto}-{nova}.tar.gz e {projeto}-{nova}.zip",
        "publicar checksums SHA-256 junto dos artefatos",
        "anunciar release e abrir próximo ciclo de desenvolvimento",
    ]
    return {"atual": str(analisar_versao(atual)), "nova": str(nova), "tag": nova.tag,
            "tipo": tipo, "branch": f"release/{nova.maior}.{nova.menor}.x", "passos": passos}


def checksum(conteudo):
    if isinstance(conteudo, str):
        conteudo = conteudo.encode("utf-8")
    return hashlib.sha256(conteudo).hexdigest()


def cadencia(releases):
    """Intervalos (dias) entre releases e mediana, a partir de datas ISO."""
    datas = sorted(date.fromisoformat(r["data"]) for r in releases)
    intervalos = [(b - a).days for a, b in zip(datas, datas[1:])]
    return {"releases": len(releases), "intervalos_dias": intervalos,
            "mediana_dias": median(intervalos) if intervalos else 0,
            "commits_total": sum(int(r.get("commits", 0)) for r in releases)}


DEMO_RELEASES = [
    {"versao": "2.3.1", "data": "2026-12-08", "commits": 14, "tipo": "patch"},
    {"versao": "2.3.0", "data": "2026-11-24", "commits": 38, "tipo": "minor"},
    {"versao": "2.2.0", "data": "2026-11-03", "commits": 41, "tipo": "minor"},
    {"versao": "2.1.1", "data": "2026-10-20", "commits": 9, "tipo": "patch"},
    {"versao": "2.1.0", "data": "2026-10-01", "commits": 35, "tipo": "minor"},
    {"versao": "2.0.0", "data": "2026-09-10", "commits": 87, "tipo": "major"},
]


def demo():
    p = plano("2.3.1", "minor", "notas")
    return {"projeto": "notas", "plano": p, "cadencia": cadencia(DEMO_RELEASES),
            "releases": DEMO_RELEASES,
            "exemplo_checksum": checksum("notas-2.4.0")[:16]}


def demo_texto():
    d = demo()
    p, c = d["plano"], d["cadencia"]
    linhas = ["ARA 713 · Release Manager — trem de demonstração na plataforma",
              f"Projeto: {d['projeto']} · atual {p['atual']} -> nova {p['nova']} ({p['tipo']})",
              f"Tag: {p['tag']} · branch: {p['branch']}",
              f"Histórico: {c['releases']} releases, {c['commits_total']} commits, "
              f"cadência mediana de {c['mediana_dias']} dias (intervalos {c['intervalos_dias']})",
              "Plano de partida:"]
    linhas += [f"  {i}. {passo}" for i, passo in enumerate(p["passos"], 1)]
    return "\n".join(linhas) + "\n"


def grafico_svg():
    rel = list(reversed(DEMO_RELEASES))
    maximo = max(r["commits"] for r in rel)
    cores = {"major": "#8c2f1b", "minor": "#1f5c4d", "patch": "#b8860b"}
    barras = []
    for i, r in enumerate(rel):
        y, w = 92 + i * 46, round(r["commits"] / maximo * 430)
        barras.append(
            f'<text x="36" y="{y + 21}" font-family="monospace" font-size="17" fill="#1c2420">v{r["versao"]} · {r["data"]}</text>'
            f'<rect x="270" y="{y}" width="{w}" height="27" fill="{cores[r["tipo"]]}"/>'
            f'<text x="{282 + w}" y="{y + 21}" font-family="monospace" font-size="17" fill="#1c2420">{r["commits"]} commits</text>')
    c = cadencia(DEMO_RELEASES)
    altura = 120 + len(rel) * 46
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="820" height="%d" viewBox="0 0 820 %d">\n'
            '<rect width="820" height="%d" fill="#eef0e6"/>\n'
            '<text x="36" y="46" font-family="monospace" font-size="29" font-weight="bold" fill="#1c2420">ARA 713 — vagões por release</text>\n'
            '<text x="36" y="72" font-family="monospace" font-size="16" fill="#4c5a50">6 releases · %d commits · cadência mediana %s dias · próxima v2.4.0</text>\n'
            '%s\n</svg>\n') % (altura, altura, altura, c["commits_total"], c["mediana_dias"], "\n".join(barras))
