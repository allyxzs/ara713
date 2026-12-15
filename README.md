# ARA 713 · Release Manager

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo ARA 713">

**A plataforma de lançamento das suas versões: semver, tags e plano de publicação, vagão por vagão.**

Ferramenta local e privada da família ARA (Engenharia & Qualidade). Nada sai da sua máquina: só a stdlib do Python 3.12, sem dependências.

## O que faz

- Semver de verdade: parse estrito (sem zero à esquerda), precedência completa de pré-lançamentos (`1.0.0-alpha < 1.0.0-alpha.1 < … < 1.0.0`), build ignorado na comparação.
- Bumps `major`/`minor`/`patch`/`prerelease` (`2.3.1 → 2.3.2-rc.1 → 2.3.2-rc.2`).
- Validação de tag `vX.Y.Z` e plano de release em 7 passos (branch, testes, changelog, tag, artefatos, checksums SHA-256, anúncio).
- Cadência de releases: intervalos e mediana a partir do histórico.
- Interface web em forma de plataforma ferroviária, com vagões etiquetados por versão.

## Demonstração (valores conferidos)

Projeto `notas`: **2.3.1 → 2.4.0** (minor), tag **v2.4.0**, branch **release/2.4.x**. Histórico de **6 releases, 224 commits**, intervalos `[21, 19, 14, 21, 14]` dias, **cadência mediana de 19 dias**:

```bash
./bin/ara713 demo
./bin/ara713 bump 2.3.1 minor                 # 2.4.0
./bin/ara713 comparar 1.0.0-rc.1 1.0.0        # -1
./bin/ara713 validar-tag v2.4.0               # sim
./bin/ara713 plano --atual 2.3.1 --tipo minor --projeto notas
./bin/ara713 cadencia exemplo/releases.json
```

![print](assets/print.png)

![grafico](assets/grafico.svg)

## Como rodar

```bash
./bin/ara713 demo
./bin/ara713 grafico assets/grafico.svg
./bin/ara713 serve          # http://127.0.0.1:7130/
make test                   # python3 -m unittest discover -s tests -v
```

## API JSON (só 127.0.0.1:7130)

- `GET /api/health` — `{ok, agente, porta}`
- `GET /api/demo` — plano, cadência e histórico da demo
- `POST /api/plano` — `{atual, tipo, projeto}` → plano completo

## Privacidade

Tudo roda localmente; o servidor escuta apenas em `127.0.0.1:7130`. Publicar de verdade continua sendo decisão sua — aqui só o plano.

## Licença

MIT © 2026 allyxzs — ver [LICENSE](LICENSE).
