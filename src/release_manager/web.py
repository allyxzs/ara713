from .core import demo

def pagina():
    d = demo()
    p = d["plano"]
    vagoes = "".join(
        f'<div class="vagao {r["tipo"]}"><b>v{r["versao"]}</b><span>{r["data"]}</span><span>{r["commits"]} commits</span></div>'
        for r in d["releases"])
    passos = "".join(f"<li>{s}</li>" for s in p["passos"])
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>ARA 713 · Release Manager</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#20261f;color:#eef0e6;font-family:ui-monospace,Menlo,monospace}}
.plataforma{{max-width:1080px;margin:0 auto;padding:28px 22px 44px}}
.placa{{background:#141a14;border:2px solid #c8b45a;padding:18px 24px;text-align:center}}
.placa small{{letter-spacing:.4em;color:#c8b45a}}.placa h1{{margin:6px 0;font-size:42px;letter-spacing:.06em}}
.painel{{display:flex;justify-content:space-between;background:#0d100d;border:1px solid #3c4a3c;padding:10px 16px;margin:16px 0;color:#9fd08a}}
.trilho{{height:14px;background:repeating-linear-gradient(90deg,#6b5636 0 26px,transparent 26px 52px);border-top:4px solid #9aa39a;border-bottom:4px solid #9aa39a;margin:8px 0 26px}}
.trem{{display:flex;gap:10px;overflow-x:auto;padding-bottom:6px}}
.vagao{{min-width:138px;background:#2c3a2c;border:2px solid #141a14;border-radius:10px 10px 4px 4px;padding:14px 12px;display:flex;flex-direction:column;gap:5px;position:relative}}
.vagao::after{{content:"";position:absolute;left:16px;right:16px;bottom:-13px;height:12px;background:radial-gradient(circle at 14px 6px,#111 6px,transparent 7px),radial-gradient(circle at calc(100% - 14px) 6px,#111 6px,transparent 7px)}}
.vagao.major{{background:#5c2e1e}}.vagao.patch{{background:#5c4d1e}}.vagao b{{font-size:22px}}.vagao span{{color:#c9d2c0;font-size:13px}}
.loco{{background:#8c2f1b;border-color:#c8b45a}}
input,select{{background:#141a14;color:#eef0e6;border:1px solid #c8b45a;padding:9px;font-family:inherit}}
button{{background:#c8b45a;color:#141a14;border:0;padding:10px 22px;font-family:inherit;font-weight:bold;cursor:pointer}}
ol li{{margin:7px 0}}pre{{background:#0d100d;padding:16px;white-space:pre-wrap;color:#9fd08a;min-height:90px}}
</style></head><body><main class="plataforma">
<header class="placa"><small>PLATAFORMA LOCAL · 127.0.0.1:7130</small><h1>RELEASE MANAGER</h1>
<div>versionamento, tags e publicação — sem sair da estação</div></header>
<div class="painel"><span>PARTIDA: {p['atual']}</span><span>DESTINO: <b>{p['nova']}</b> ({p['tag']})</span><span>VIA: {p['branch']}</span></div>
<section class="trem"><div class="vagao loco"><b>🚂 {p['nova']}</b><span>próxima release</span><span>{p['tipo']}</span></div>{vagoes}</section>
<div class="trilho"></div>
<h2>Roteiro da viagem</h2><ol>{passos}</ol>
<h2>Montar outro trem</h2>
<label>Atual <input id="atual" value="2.3.1"></label>
<label>Tipo <select id="tipo"><option>major</option><option selected>minor</option><option>patch</option><option>prerelease</option></select></label>
<label>Projeto <input id="projeto" value="notas"></label>
<button id="ir">Apitar e partir</button><pre id="saida">Aguardando o apito…</pre>
</main><script>
document.getElementById('ir').onclick=async()=>{{
 const r=await fetch('/api/plano',{{method:'POST',headers:{{'content-type':'application/json'}},
 body:JSON.stringify({{atual:document.getElementById('atual').value,tipo:document.getElementById('tipo').value,projeto:document.getElementById('projeto').value}})}});
 const d=await r.json();
 document.getElementById('saida').textContent=d.nova?(`${{d.atual}} -> ${{d.nova}} · tag ${{d.tag}} · ${{d.branch}}\n`+d.passos.map((s,i)=>(i+1)+'. '+s).join('\n')):('Erro: '+d.erro);
}};
</script></body></html>"""
