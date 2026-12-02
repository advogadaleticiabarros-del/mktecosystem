"use client";

import { dm, dmy, fmt, mesesEntre, nomeOrigem, nomePagina, variacao } from "../_lib/formatar";
import type { Painel } from "../_lib/tipos";
import { COR, Colunas, Divisao, Faixa, Legenda, LinhaPosicao, Numero, Painel as Cartao, Ranking } from "./graficos";

export function CanalSite({ p }: { p: Painel }) {
  const s = p.site;
  const o = (n: string) => s.origens.find((x) => x[0] === n)?.[1] ?? 0;
  const google = o("google / organic"), direto = o("(direct) / (none)"), bing = o("bing / organic");
  const sec = { blog: s.por_secao.blog ?? 0, site: s.por_secao.site ?? 0, lp: s.por_secao.lp ?? 0 };
  const totSec = sec.blog + sec.site + sec.lp || 1;
  const pctBlog = Math.round((sec.blog / totSec) * 100);
  const v = variacao(s.visitas[0], s.visitas[1]);
  return (
    <>
      <Cabecalho id="site" nome="Site" link="/presenca" botao="Abrir Google e site"
        resumo={`${fmt(s.visitas[0])} visitas em 30 dias${v !== null ? `, ${fmt(Math.abs(v))}% ${v >= 0 ? "a mais" : "a menos"} que antes` : ""}. O blog recebe ${pctBlog}% delas.`} />
      <Faixa itens={[
        { rotulo: "Visitas", valor: s.visitas[0], par: s.visitas, detalhe: "sessões em 30 dias" },
        { rotulo: "Pessoas", valor: s.pessoas[0], par: s.pessoas, detalhe: "pessoas diferentes" },
        { rotulo: "Contatos pelo site", valor: s.contatos.total,
          detalhe: `WhatsApp ${s.contatos.por_tipo.whatsapp ?? 0} · formulário ${s.contatos.por_tipo.formulario ?? 0} · ligação ${s.contatos.por_tipo.ligacao ?? 0}` },
        { rotulo: "Visitas por contato", valor: s.contatos.total ? Math.round(s.visitas[0] / s.contatos.total) : null, detalhe: "quantas visitas para cada contato" },
        { rotulo: "Vindas de IAs", valor: s.ia.total_90d, detalhe: "ChatGPT, Gemini e outras, 90 dias" },
      ]} />
      <div className="g2">
        <Cartao titulo="De onde vêm as visitas" nota="30 dias">
          <Divisao partes={[["Google, busca", google, COR.cobre], ["Direto", direto, COR.n1], ["Bing, busca", bing, COR.n2],
            ["Outros", Math.max(0, s.visitas[0] - google - direto - bing), COR.n3]]} />
          <Ranking itens={s.origens.map(([n, x]) => [nomeOrigem(n), x])} />
        </Cartao>
        <Cartao titulo="Onde as visitas caem" nota="30 dias">
          <Divisao partes={[["Blog", sec.blog, COR.cobre], ["Páginas do site", sec.site, COR.n1], ["Páginas de campanha", sec.lp, COR.n2]]} />
          <Ranking itens={s.paginas.slice(0, 8).map(([c, x]) => [nomePagina(c), x])} />
        </Cartao>
      </div>
      <div className="g2">
        <Cartao titulo="Páginas que geraram contato" nota="cada ponto é um contato">
          {s.contatos.por_pagina.length ? (
            <ul className="pontos">
              {s.contatos.por_pagina.map((pg) => (
                <li key={pg.caminho}>
                  <span>{nomePagina(pg.caminho)}</span>
                  <span className="pp" aria-label={`${pg.whatsapp} por WhatsApp, ${pg.formulario} por formulário, ${pg.ligacao} por ligação`}>
                    {Array.from({ length: pg.whatsapp }, (_, i) => <i key={`w${i}`} style={{ background: COR.cobre }} />)}
                    {Array.from({ length: pg.formulario }, (_, i) => <i key={`f${i}`} style={{ background: COR.n1 }} />)}
                    {Array.from({ length: pg.ligacao }, (_, i) => <i key={`l${i}`} style={{ background: COR.n2 }} />)}
                  </span>
                </li>
              ))}
            </ul>
          ) : <p className="nota">Nenhum contato pelo site em 30 dias.</p>}
          <Legenda itens={[["WhatsApp", COR.cobre], ["Formulário", COR.n1], ["Ligação", COR.n2]]} />
        </Cartao>
        <Cartao titulo="Visitas vindas de IAs" nota="90 dias">
          <Ranking itens={s.ia.por_fonte} />
          <p className="nota">Quando alguém pergunta a uma IA e ela cita o site. Ainda é pouco, mas mostra que os artigos estão sendo lidos por elas.</p>
        </Cartao>
      </div>
    </>
  );
}

export function CanalBusca({ p }: { p: Painel }) {
  const b = p.busca;
  const maxF = Math.max(1, ...b.faixas.map((f) => f.buscas));
  return (
    <>
      <Cabecalho id="busca" nome="Busca no Google" link="/presenca#buscas" botao="Abrir buscas"
        resumo={`${fmt(b.cliques[0])} cliques e ${fmt(b.aparicoes[0])} aparições em 28 dias.${b.posicao[1] ? ` A posição média foi de ${fmt(b.posicao[1], 1)}º para ${fmt(b.posicao[0], 1)}º.` : ""}`} />
      <Faixa itens={[
        { rotulo: "Cliques", valor: b.cliques[0], par: b.cliques, texto: "vs. 28 dias antes" },
        { rotulo: "Aparições", valor: b.aparicoes[0], par: b.aparicoes, texto: "vs. 28 dias antes" },
        { rotulo: "Taxa de clique", valor: b.ctr[0], par: b.ctr, casas: 2, suf: "%", texto: "vs. 28 dias antes", detalhe: "de cada 100 aparições" },
        { rotulo: "Posição média", valor: b.posicao[0], par: b.posicao, casas: 1, suf: "º", menorMelhor: true, texto: "vs. 28 dias antes", detalhe: "quanto menor, mais no topo" },
      ]} />
      <div className="g2">
        <Cartao titulo="Posição média no Google" nota="média de 7 dias, quanto mais alto melhor">
          <LinhaPosicao serie={p.series.posicao} />
        </Cartao>
        <Cartao titulo="Em que posição o site aparece" nota={`${fmt(b.buscas_identificadas)} buscas identificadas`}>
          <ul className="faixas">
            {b.faixas.map((f, k) => (
              <li key={f.rotulo} title={`${f.rotulo}: ${fmt(f.buscas)} buscas, ${fmt(f.aparicoes)} aparições, ${fmt(f.cliques)} cliques`}>
                <span className="r1"><span>{f.rotulo}</span><span>{fmt(f.buscas)} buscas · {fmt(f.aparicoes)} aparições</span></span>
                <span className="trilho grosso"><i className={k < 2 ? "anima-barra lider" : "anima-barra"} style={{ width: `${(f.buscas / maxF) * 100}%`, animationDelay: `${200 + k * 80}ms` }} /></span>
              </li>
            ))}
          </ul>
          <p className="nota">O Google mostra o termo de só parte das buscas, por privacidade: estas {fmt(b.buscas_identificadas)} somam {fmt(b.aparicoes_identificadas)} das {fmt(b.aparicoes[0])} aparições.</p>
        </Cartao>
      </div>
      <div className="g2">
        <Cartao titulo="Oportunidades" nota="aparecem muito, quase ninguém clica">
          {b.oportunidades.length ? (
            <>
              <p className="nota">Estão na primeira página, mas sem cliques. Um título mais parecido com a pergunta costuma resolver.</p>
              <table className="tab">
                <thead><tr><th>Busca</th><th>Aparições</th><th>Posição</th></tr></thead>
                <tbody>{b.oportunidades.map((q) => (
                  <tr key={q.termo}><td>{q.termo}</td><td className="n">{fmt(q.impressoes)}</td><td className="n"><span className="pos">{fmt(q.posicao, 1)}º</span></td></tr>
                ))}</tbody>
              </table>
            </>
          ) : <p className="nota">Nenhuma busca com muitas aparições e poucos cliques agora.</p>}
        </Cartao>
        <Cartao titulo="Páginas que o Google mais mostra" nota="28 dias">
          <table className="tab">
            <thead><tr><th>Página</th><th>Cliques</th><th>Aparições</th><th>Posição</th></tr></thead>
            <tbody>{b.paginas.map((pg, k) => (
              <tr key={pg.pagina}>
                <td>{nomePagina(pg.pagina)}<span className="trilho fino"><i className={k === 0 ? "anima-barra lider" : "anima-barra"} style={{ width: `${(pg.cliques / Math.max(1, b.paginas[0].cliques)) * 100}%` }} /></span></td>
                <td className="n">{fmt(pg.cliques)}</td><td className="n">{fmt(pg.aparicoes)}</td><td className="n"><span className="pos">{fmt(pg.posicao, 1)}º</span></td>
              </tr>
            ))}</tbody>
          </table>
        </Cartao>
      </div>
      <Cartao titulo="Buscas que trouxeram cliques" nota="28 dias">
        <table className="tab">
          <thead><tr><th>Busca</th><th>Cliques</th><th>Aparições</th><th>Taxa</th><th>Posição</th></tr></thead>
          <tbody>{b.mais_cliques.map((q) => (
            <tr key={q.termo}><td>{q.termo}</td><td className="n">{fmt(q.cliques)}</td><td className="n">{fmt(q.impressoes)}</td>
              <td className="n">{fmt(q.ctr, 1)}%</td><td className="n"><span className="pos">{fmt(q.posicao, 1)}º</span></td></tr>
          ))}</tbody>
        </table>
      </Cartao>
    </>
  );
}

export function CanalPerfil({ p, hoje }: { p: Painel; hoje: string }) {
  const g = p.perfil, av = g.avaliacoes;
  const totAv = Object.values(av.notas).reduce((s, x) => s + x, 0) || 1;
  const v = variacao(g.visualizacoes[0], g.visualizacoes[1]);
  return (
    <>
      <Cabecalho id="perfil" nome="Perfil no Google" link="/presenca#perfil" botao="Abrir perfil"
        resumo={`${fmt(g.visualizacoes[0])} visualizações em 30 dias${v !== null ? ` (${v > 0 ? "+" : ""}${fmt(v)}%)` : ""} e ${fmt(g.rotas[0])} pedidos de rota.${av.media ? ` A nota segue ${fmt(av.media, 1)}.` : ""}`} />
      <Faixa itens={[
        { rotulo: "Visualizações", valor: g.visualizacoes[0], par: g.visualizacoes, detalhe: "na Busca e no Maps" },
        { rotulo: "Pedidos de rota", valor: g.rotas[0], par: g.rotas },
        { rotulo: "Ligações", valor: g.ligacoes[0], par: g.ligacoes },
        { rotulo: "Nota", valor: av.media, casas: 1, detalhe: `${av.total} avaliações, ${av.respondidas === av.total ? "todas respondidas" : `${av.total - av.respondidas} sem resposta`}` },
        { rotulo: "Posts no perfil", valor: g.posts.ultimos_30d, detalhe: `em 30 dias · ${g.posts.total} no total` },
      ]} />
      <div className="g21">
        <Cartao titulo="Visualizações por semana" nota={`${g.semanas.length} semanas`}>
          <Colunas altura={170} cada={2} valores itens={g.semanas.map((s) => ({
            rotulo: dm(s.inicio), dica: `Semana de ${dm(s.inicio)}: ${s.busca} na Busca, ${s.maps} no Maps, ${s.rotas} rotas`,
            partes: [[s.busca, COR.cobre], [s.maps, COR.n2]] }))} />
          <Legenda itens={[["Na Busca", COR.cobre], ["No Maps", COR.n2]]} />
        </Cartao>
        <Cartao titulo="Avaliações">
          <div className="nota-grande"><b><Numero valor={av.media} casas={1} /></b><span className="estrelas" aria-hidden>★★★★★</span><span className="muted">{av.total} avaliações</span></div>
          <ul className="estrelas-l">
            {["5", "4", "3", "2", "1"].map((e) => (
              <li key={e}><span>{e}★</span><span className="trilho"><i className={e === "5" ? "anima-barra lider" : "anima-barra"} style={{ width: `${((av.notas[e] ?? 0) / totAv) * 100}%` }} /></span><span>{av.notas[e] ?? 0}</span></li>
            ))}
          </ul>
          {av.ultima_em && mesesEntre(av.ultima_em, hoje) >= 3 && (
            <p className="aviso-l">A última avaliação chegou em {dmy(av.ultima_em)}, há {mesesEntre(av.ultima_em, hoje)} meses. Pedir a clientes satisfeitos mantém o perfil vivo.</p>
          )}
        </Cartao>
      </div>
      <div className="g2">
        <Cartao titulo="Posts no perfil por semana" nota={g.posts.ultimo_em ? `último em ${dm(g.posts.ultimo_em)}` : undefined}>
          <Colunas altura={110} cada={3} valores itens={g.posts.semanas.map((s) => ({ rotulo: dm(s.inicio), dica: `Semana de ${dm(s.inicio)}: ${s.publicados} posts`, partes: [[s.publicados, COR.cobre]] }))} />
        </Cartao>
        <Cartao titulo="Fotos do perfil">
          <div className="nota-grande"><b><Numero valor={g.midia.total} /></b><span className="muted">fotos · {g.midia.videos} vídeos</span></div>
          {g.midia.ultima_em && mesesEntre(g.midia.ultima_em, hoje) >= 2 && (
            <p className="aviso-l">A última foto entrou em {dmy(g.midia.ultima_em)}, há {mesesEntre(g.midia.ultima_em, hoje)} meses. Perfis com fotos recentes aparecem mais no Maps.</p>
          )}
        </Cartao>
      </div>
    </>
  );
}

export function Cabecalho({ id, nome, resumo, link, botao }: { id: string; nome: string; resumo: string; link: string; botao: string }) {
  return (
    <header className="canal-cab">
      <div><h3 id={`t-${id}`}>{nome}</h3><p>{resumo}</p></div>
      <a href={link} className="inline-flex h-8 items-center rounded-md border border-line-strong bg-surface-raised px-3 text-[13px] font-medium text-ink transition-colors hover:bg-surface-sunken">{botao}</a>
    </header>
  );
}
