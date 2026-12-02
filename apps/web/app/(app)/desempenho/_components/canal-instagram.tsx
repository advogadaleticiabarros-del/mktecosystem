"use client";

import { useEffect, useRef, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { MES, dm, dmy, fmt, tetoDaEscala, variacao } from "../_lib/formatar";
import type { Melhor, Painel } from "../_lib/tipos";
import { COR, Colunas, Divisao, Faixa, Legenda, Numero, Painel as Cartao, Ranking } from "./graficos";
import { Cabecalho } from "./canais-google";

const COR_FORMATO: Record<string, string> = { Reels: COR.cobre, Carrossel: COR.n1, Imagem: COR.n2 };

export function CanalInstagram({ p, hoje }: { p: Painel; hoje: string }) {
  const ig = p.instagram, k = ig.kpis;
  // um item por dia nos últimos 90 dias; cada dia soma o alcance dos posts daquele dia, por formato
  const fim = new Date(`${hoje}T12:00:00`);
  const dias = Array.from({ length: 90 }, (_, i) => { const d = new Date(fim); d.setDate(d.getDate() - (89 - i)); return d.toISOString().slice(0, 10); });
  const porDia = dias.map((d) => {
    const ps = ig.posts.filter((x) => x.data === d);
    return {
      rotulo: d.slice(8, 10) === "01" ? MES[+d.slice(5, 7) - 1] : "",
      dica: ps.length ? [dm(d), ...ps.map((x) => `${x.formato}: ${fmt(x.alcance)} contas · ${x.legenda}`)].join("\n") : `${dm(d)}: sem post`,
      partes: (["Reels", "Carrossel", "Imagem"] as const).map((f) => [ps.filter((x) => x.formato === f).reduce((s, x) => s + x.alcance, 0), COR_FORMATO[f]] as [number, string]),
    };
  });
  const teto = tetoDaEscala(porDia.map((d) => d.partes.reduce((s, x) => s + x[0], 0)));
  const vol = ig.volume, ultimo = vol.length - 2; // o último mês ainda está começando; o destaque vai no anterior
  const melhorHora = [...ig.horarios].filter((h) => h.posts >= 5).sort((a, b) => b.alcance_tipico - a.alcance_tipico)[0];
  const melhorDia = [...ig.dias].sort((a, b) => b.alcance_tipico - a.alcance_tipico)[0];
  const maxF = (c: "alcance_tipico" | "compartilhamentos" | "salvamentos" | "seguidores_ganhos") => Math.max(...ig.formatos.map((f) => f[c] ?? 0));
  const queda = variacao(ig.alcance_diario[0], ig.alcance_diario[1]);
  const maxIdade = Math.max(0, ...(ig.publico.idade ?? []).map((x) => x.pct));
  return (
    <>
      <Cabecalho id="instagram" nome="Instagram" link="/crescimento" botao="Abrir crescimento"
        resumo={`${fmt(k.seguidores)} seguidores e ${fmt(k.alcance_30d)} contas alcançadas em 30 dias.${vol.length >= 3 && ultimo >= 1 ? ` O alcance por post foi de ${fmt(vol[ultimo - 1].alcance_medio)} em ${vol[ultimo - 1].rotulo} para ${fmt(vol[ultimo].alcance_medio)} em ${vol[ultimo].rotulo}.` : ""}`} />
      <Faixa itens={[
        { rotulo: "Seguidores", valor: k.seguidores, detalhe: `+${fmt(k.novos_seguidores_30d ?? 0)} em 30 dias` },
        { rotulo: "Contas alcançadas", valor: k.alcance_30d, detalhe: queda !== null ? `alcance diário ${queda >= 0 ? "+" : "−"}${fmt(Math.abs(queda))}% vs. 30 dias antes` : "30 dias" },
        { rotulo: "Interagiram", valor: k.contas_engajadas_30d, detalhe: k.alcance_30d ? `${fmt(Math.round(((k.contas_engajadas_30d ?? 0) / k.alcance_30d) * 100))}% de quem viu` : undefined },
        { rotulo: "Compartilhamentos", valor: k.compartilhamentos_30d },
        { rotulo: "Salvamentos", valor: k.salvamentos_30d },
        { rotulo: "Visitas ao perfil", valor: k.visitas_perfil_30d },
        { rotulo: "Cliques no link", valor: k.cliques_site_30d, detalhe: "link da bio" },
      ]} />
      <Cartao titulo="Cada post dos últimos 90 dias" nota={teto ? "altura = contas alcançadas; barras cortadas passam da escala" : "altura = contas alcançadas"}>
        <Colunas altura={200} teto={teto} itens={porDia} />
        <Legenda itens={[["Reels", COR.cobre], ["Carrossel", COR.n1], ["Imagem", COR.n2]]} />
      </Cartao>
      <div className="g2">
        <Cartao titulo="Posts por mês" nota={`${vol.length} meses`}>
          <Colunas altura={140} valores itens={vol.map((x, i) => ({ rotulo: x.rotulo.slice(0, 3), dica: `${x.rotulo}: ${x.posts} posts`, partes: [[x.posts, i === ultimo ? COR.cobre : COR.n2]] }))} />
        </Cartao>
        <Cartao titulo="Alcance médio por post" nota={`${vol.length} meses`}>
          <Colunas altura={140} valores itens={vol.map((x, i) => ({ rotulo: x.rotulo.slice(0, 3), dica: `${x.rotulo}: ${x.alcance_medio} contas por post`, partes: [[x.alcance_medio, i === ultimo ? COR.cobre : COR.n2]] }))} />
        </Cartao>
      </div>
      <div className="g2">
        <Cartao titulo="Formatos" nota="12 meses, valor típico por post">
          <table className="tab">
            <thead><tr><th>Formato</th><th>Posts</th><th>Alcance</th><th>Envios</th><th>Salvos</th><th>Seguidores</th></tr></thead>
            <tbody>{ig.formatos.map((f) => (
              <tr key={f.formato}>
                <td><i className="q" style={{ background: COR_FORMATO[f.formato] ?? COR.n3 }} />{f.formato}</td>
                <td className="n">{fmt(f.posts)}</td>
                {(["alcance_tipico", "compartilhamentos", "salvamentos", "seguidores_ganhos"] as const).map((c) => (
                  <td key={c} className={f[c] && f[c] === maxF(c) ? "n lider" : "n"}>{fmt(f[c] ?? 0)}</td>
                ))}
              </tr>
            ))}</tbody>
          </table>
          <p className="nota">Em cobre, o formato que vai melhor em cada coluna.</p>
        </Cartao>
        <Cartao titulo="Temas" nota="alcance típico por post">
          <Ranking itens={ig.areas.map((a) => [`${a.area} · ${a.posts} posts`, a.alcance_tipico])} unidade=" contas" />
        </Cartao>
      </div>
      <div className="g2">
        <Cartao titulo="Melhor horário" nota={melhorHora ? `${melhorHora.hora}h alcança mais (${melhorHora.alcance_tipico} contas)` : undefined}>
          <Colunas altura={130} cada={2} itens={ig.horarios.map((h) => ({
            rotulo: `${h.hora}h`, dica: `${h.hora}h: ${h.alcance_tipico} contas por post, ${h.posts} posts`,
            partes: [[h.alcance_tipico, h === melhorHora ? COR.cobre : h.posts < 5 ? COR.n3 : COR.n2]] }))} />
          <p className="nota">Barras claras: horários com menos de 5 posts, ainda sem base para comparar.</p>
        </Cartao>
        <Cartao titulo="Melhor dia" nota={melhorDia ? `${melhorDia.dia} alcança mais (${melhorDia.alcance_tipico} contas)` : undefined}>
          <Colunas altura={130} valores itens={ig.dias.map((d) => ({ rotulo: d.dia.slice(0, 3), dica: `${d.dia}: ${d.alcance_tipico} contas por post, ${d.posts} posts`, partes: [[d.alcance_tipico, d === melhorDia ? COR.cobre : COR.n2]] }))} />
        </Cartao>
      </div>
      <div className="g3">
        <Cartao titulo="Quem segue" nota="gênero">
          <Divisao partes={(ig.publico.genero ?? []).map((g, i) => [g.rotulo, g.valor, [COR.cobre, COR.n1, COR.n3][i] ?? COR.n3])} />
        </Cartao>
        <Cartao titulo="Idade">
          <Colunas altura={120} itens={(ig.publico.idade ?? []).map((i) => ({ rotulo: i.rotulo, dica: `${i.rotulo} anos: ${i.pct}%`, partes: [[i.valor, i.pct === maxIdade ? COR.cobre : COR.n2]] }))} />
        </Cartao>
        <Cartao titulo="Cidades">
          <Ranking itens={(ig.publico.cidades ?? []).slice(0, 6).map((c) => [c.rotulo, c.pct])} unidade="%" />
        </Cartao>
      </div>
      <Cartao titulo="Os 5 posts que mais alcançaram" nota="12 meses · clique, arraste ou use as setas">
        <CarrosselPosts posts={ig.melhores} />
      </Cartao>
      {ig.recomendacoes.length > 0 && (
        <Cartao titulo="O que fazer">
          <ul className="recs">{ig.recomendacoes.map((r) => <li key={r}>{r}</li>)}</ul>
        </Cartao>
      )}
    </>
  );
}

/** Carrossel circular: o post da vez no centro, os outros girando em volta; as informações entram a cada troca. */
function CarrosselPosts({ posts }: { posts: Melhor[] }) {
  const [atual, setAtual] = useState(0);
  const [capas, setCapas] = useState<Record<string, string | null>>({});
  const toque = useRef<number | null>(null);
  const n = posts.length;

  useEffect(() => {
    const ids = posts.map((x) => x.id).filter(Boolean).join(",");
    if (!ids) return;
    let vivo = true;
    apiFetch(`/desempenho/capas?ids=${ids}`).then(async (r) => { if (vivo && r.ok) setCapas(await r.json()); }).catch(() => {});
    return () => { vivo = false; };
  }, [posts]);

  if (!n) return <p className="nota">Sem posts com números ainda.</p>;
  const ir = (d: number) => setAtual((i) => (i + d + n) % n);
  const post = posts[atual];

  return (
    <div className="roda" onKeyDown={(e) => { if (e.key === "ArrowRight") ir(1); if (e.key === "ArrowLeft") ir(-1); }}>
      <div className="palco" aria-roledescription="carrossel" aria-label="Posts que mais alcançaram"
        onPointerDown={(e) => { toque.current = e.clientX; }}
        onPointerUp={(e) => { if (toque.current !== null && Math.abs(e.clientX - toque.current) > 40) ir(e.clientX < toque.current ? 1 : -1); toque.current = null; }}>
        {posts.map((x, i) => {
          let off = (i - atual + n) % n;
          if (off > n / 2) off -= n;
          const a = Math.abs(off);
          const capa = x.id ? capas[x.id] : null;
          return (
            <button key={x.id ?? i} type="button" className="carta" aria-current={off === 0} aria-label={`${i + 1}º: ${x.legenda || x.formato}`} tabIndex={off === 0 ? 0 : -1}
              onClick={() => setAtual(i)}
              style={{
                transform: `translateX(${off * 46}%) translateZ(${-a * 140}px) rotateY(${-off * 24}deg) scale(${1 - a * 0.1})`,
                opacity: a > 2 ? 0 : 1 - a * 0.28, zIndex: 10 - a, filter: off === 0 ? "none" : "saturate(.6)",
              }}>
              {capa ? <img src={capa} alt="" loading="lazy" referrerPolicy="no-referrer" draggable={false} /> : (
                <span className="sem-capa">{x.legenda || `${x.formato} sem legenda`}<small>{x.formato}</small></span>
              )}
              <span className="selo">{i + 1}º</span>
            </button>
          );
        })}
      </div>
      <div className="info" key={atual} aria-live="polite">
        <span className="rank">{atual + 1}º lugar em alcance · {post.formato} · {dmy(post.data)}</span>
        <p className="leg">{post.legenda || `${post.formato} sem legenda`}</p>
        <div className="nums">
          <div><b><Numero valor={post.alcance} /></b><span>contas alcançadas</span></div>
          <div><b><Numero valor={post.compartilhamentos} /></b><span>envios</span></div>
          <div><b><Numero valor={post.seguidores_ganhos ?? 0} /></b><span>seguidores ganhos</span></div>
        </div>
        <div className="controles">
          <button type="button" className="seta" aria-label="Post anterior" onClick={() => ir(-1)}><ChevronLeft className="size-4" strokeWidth={1.75} /></button>
          <span className="pontinhos">{posts.map((_, i) => <button key={i} type="button" aria-label={`${i + 1}º`} aria-current={i === atual} onClick={() => setAtual(i)} />)}</span>
          <button type="button" className="seta" aria-label="Próximo post" onClick={() => ir(1)}><ChevronRight className="size-4" strokeWidth={1.75} /></button>
        </div>
        {post.link && <a className="link-ig" href={post.link} target="_blank" rel="noreferrer">Ver no Instagram</a>}
      </div>
    </div>
  );
}
