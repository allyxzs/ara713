import json
import sys

from . import __version__, core
from .server import PORTA_PADRAO, servir

AJUDA = f"""ARA 713 · Release Manager — a plataforma de lançamento das suas versões
Uso:
  ara713 demo                          trem de demonstração (offline, fixo)
  ara713 bump <X.Y.Z> <major|minor|patch|prerelease>
  ara713 comparar <A> <B>              precedência semver (-1/0/1)
  ara713 validar-tag <vX.Y.Z>          sim/não
  ara713 plano --atual X.Y.Z --tipo minor [--projeto nome]
  ara713 cadencia <releases.json>      intervalos e mediana entre releases
  ara713 grafico [arquivo]             SVG de commits por release
  ara713 serve [porta]                 plataforma em http://127.0.0.1:{PORTA_PADRAO}/
  ara713 --version | --help"""


def _opcao(args, nome, padrao):
    return args[args.index(nome) + 1] if nome in args and args.index(nome) + 1 < len(args) else padrao


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    cmd = args[0] if args else "--help"
    try:
        if cmd == "demo":
            sys.stdout.write(core.demo_texto())
        elif cmd in ("--version", "version"):
            print(f"ara713 {__version__}")
        elif cmd in ("--help", "help"):
            print(AJUDA)
        elif cmd == "bump":
            print(core.bump(args[1], args[2]))
        elif cmd == "comparar":
            print(core.comparar(args[1], args[2]))
        elif cmd == "validar-tag":
            print("sim" if core.validar_tag(args[1]) else "não")
        elif cmd == "plano":
            p = core.plano(_opcao(args, "--atual", "0.1.0"), _opcao(args, "--tipo", "minor"),
                           _opcao(args, "--projeto", "projeto"))
            print(f"{p['atual']} -> {p['nova']} · tag {p['tag']} · branch {p['branch']}")
            for i, passo in enumerate(p["passos"], 1):
                print(f"  {i}. {passo}")
        elif cmd == "cadencia":
            with open(args[1], encoding="utf-8") as f:
                dados = json.load(f)
            print(json.dumps(core.cadencia(dados["releases"]), ensure_ascii=False, indent=2))
        elif cmd == "grafico":
            svg = core.grafico_svg()
            if len(args) > 1:
                with open(args[1], "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif cmd == "serve":
            servir(int(args[1]) if len(args) > 1 else PORTA_PADRAO)
        else:
            print(f"comando desconhecido: {cmd}\n{AJUDA}", file=sys.stderr)
            return 2
    except (ValueError, IndexError, KeyError, OSError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
