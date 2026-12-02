"use client";

import { dm, fmt, nomePagina } from "../_lib/formatar";
import type { Painel, Secao, Semana } from "../_lib/tipos";
import { COR, Colunas, Faixa, Legenda, Painel as Cartao, Ranking } from "./graficos";
import { Cabecalho } from "./canais-google";

/** Colunas de publicados (passado) e agendados (futuro), com a marca de hoje. */
function PorSemana({ semanas, altura = 150 }: { semanas: Semana[]; altura?: number }) {
  return (
    <>
      <Colunas altura={altura} cada={3} valores marca={semanas.findIndex((s) => s.atual)} itens={semanas.map((s) => ({
        rotulo: dm(s.inicio), classe: s.atual ? "atual" : undefined,
        dica: `Semana de ${dm(s.inicio)}: ${s.publicados} publicados${s.agendados ? `, ${s.agendados} agendados` : ""}`,
        partes: [[s.publicados, COR.cobre], [s.agendados, COR.n2]] }))} />
      <Legenda itens={[["Publicados", COR.cobre], ["Agendados", COR.n2]]} />
    </>
  );
}

const Agenda = ({ itens }: { itens: [string, string][] }) =>
  itens.length ? <ul className="agenda-l">{itens.map(([d, t]) => <li key={d + t}><span>{dm(d)}</span><span>{t}</span></li>)}</ul> : <p className="nota">Nada agendado.</p>;

export function CanalTeste({ secao }: { secao?: Secao }) {
  const linhas = secao?.listas[0]?.linhas ?? [];
  const meta = Number(/(\d+) visualizações/.exec(secao?.resumo ?? "")?.[1] ?? 0) || null;
  return (
    <>
      <Cabecalho id="teste" nome="Reels de teste" link="/calendario" botao="Abrir calendário"
        resumo={linhas.length ? `${linhas.length} testes. Vão primeiro para quem não segue o perfil${meta ? `; vão para a grade com ${meta} visualizações ou 3 envios + salvamentos` : ""}.` : secao?.resumo ?? "Nenhum Reels de teste ainda."} />
      {linhas.length > 0 && (
        <Cartao titulo="Cada teste contra a meta" nota={meta ? `meta: ${meta} visualizações` : undefined}>
          <ul className="testes">
            {linhas.map((l, i) => {
              const v = typeof l[2] === "number" ? l[2] : 0;
              const situacao = String(l[8]);
              const ok = /Vai bem/.test(situacao), cedo = /cedo|Aguardando|Agendado/.test(situacao);
              const n = (x: string | number) => (typeof x === "number" ? x : 0);
              return (
                <li key={i}>
                  <span className="txt"><b>{String(l[0]).replace(/^Teste · /, "")}</b><span className="muted">{l[1]} · {n(l[4])} envios · {n(l[5])} salvos</span></span>
                  <span className="meta-l">
                    <span className="meta"><i className="anima-barra" style={{ width: `${Math.max(1.5, Math.min(100, meta ? (v / meta) * 100 : 0))}%`, background: ok ? COR.pos : cedo ? COR.n1 : COR.err }} /><s /></span>
                    <span>{fmt(v)}{meta ? ` de ${meta}` : ""} visualizações</span>
                  </span>
                  <span className={`inline-flex h-6 items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 text-xs font-medium ${ok ? "bg-positivo-soft text-positivo" : cedo ? "bg-surface-sunken text-ink-muted" : "bg-erro-soft text-erro"}`}>
                    {situacao.split(":")[0]}
                  </span>
                </li>
              );
            })}
          </ul>
        </Cartao>
      )}
    </>
  );
}

export function CanalLinkedin({ p }: { p: Painel }) {
  const l = p.linkedin;
  if (!l.conectado) return <Cabecalho id="linkedin" nome="LinkedIn" link="/visao-geral" botao="Conectar" resumo="LinkedIn não conectado." />;
  return (
    <>
      <Cabecalho id="linkedin" nome="LinkedIn" link="/linkedin" botao="Abrir LinkedIn"
        resumo={`${l.publicados_30d} posts em 30 dias e ${l.agendados} na fila.${l.vence_em !== null ? ` A conexão vence em ${l.vence_em} dias.` : ""}`} />
      <Faixa itens={[
        { rotulo: "Posts em 30 dias", valor: l.publicados_30d },
        { rotulo: "Agendados", valor: l.agendados },
        { rotulo: "Visitas ao site", valor: l.visitas_90d, detalhe: "vindas do LinkedIn, 90 dias" },
        { rotulo: "Contatos dessas visitas", valor: l.contatos_90d, detalhe: "90 dias" },
        { rotulo: "Conexão vence em", valor: l.vence_em, detalhe: "dias; reconecte antes" },
      ]} />
      <div className="g21">
        <Cartao titulo="Posts por semana" nota="12 semanas para trás, 8 para a frente"><PorSemana semanas={l.semanas} /></Cartao>
        <Cartao titulo="Próximos posts">
          {l.presos.length > 0 && (
            <p className="aviso-l">{l.presos.length === 1 ? `O post de ${dm(l.presos[0][0])} espera` : `${l.presos.length} posts (${l.presos.map((x) => dm(x[0])).join(", ")}) esperam`} o artigo ir ao ar no site.</p>
          )}
          <Agenda itens={l.proximos} />
        </Cartao>
      </div>
    </>
  );
}

export function CanalTiktok({ p }: { p: Painel }) {
  const t = p.tiktok;
  if (!t.conectado) return <Cabecalho id="tiktok" nome="TikTok" link="/visao-geral" botao="Conectar" resumo="TikTok não conectado." />;
  const etapas: [string, number][] = [["Para gravar", t.para_gravar], ["Para editar", t.para_editar], ["Na fila", t.na_fila], ["Nos rascunhos", t.nos_rascunhos], ["Publicados", t.publicados]];
  const maxE = Math.max(1, ...etapas.map((e) => e[1]));
  const maisVelho = t.parados[0]?.[1];
  return (
    <>
      <Cabecalho id="tiktok" nome="TikTok" link="/tiktok" botao="Abrir TikTok"
        resumo={`${t.nos_rascunhos} vídeos esperam você publicar pelo app${maisVelho ? `, o mais antigo há ${maisVelho} dias` : ""}. ${t.na_fila} estão na fila.`} />
      <Faixa itens={[
        { rotulo: "Publicados", valor: t.publicados },
        { rotulo: "Nos rascunhos", valor: t.nos_rascunhos, detalhe: "esperando você no app" },
        { rotulo: "Na fila", valor: t.na_fila, detalhe: "saem sozinhos no horário" },
        { rotulo: "Em produção", valor: t.para_gravar + t.para_editar, detalhe: `${t.para_gravar} para gravar · ${t.para_editar} para editar` },
      ]} />
      <div className="g2">
        <Cartao titulo="Do roteiro ao ar">
          <ol className="fluxo">
            {etapas.map(([nome, v], k) => (
              <li key={nome} className={k === 3 ? "destaque" : undefined}>
                <span>{nome}</span>
                <span className="trilho grosso"><i className={k === 3 ? "anima-barra lider" : "anima-barra"} style={{ width: `${Math.max(1.5, (v / maxE) * 100)}%`, animationDelay: `${200 + k * 80}ms` }} /></span>
                <b>{fmt(v)}</b>
              </li>
            ))}
          </ol>
        </Cartao>
        <Cartao titulo="Fila nas próximas semanas">
          <Colunas altura={140} cada={2} valores itens={t.fila_semanas.map((s) => ({ rotulo: dm(s.inicio), dica: `Semana de ${dm(s.inicio)}: ${s.agendados} vídeos`, partes: [[s.agendados, COR.n1]] }))} />
        </Cartao>
      </div>
      {t.parados.length > 0 && (
        <Cartao titulo="Rascunhos parados" nota="dias desde que chegaram no app">
          <ul className="parados">
            {t.parados.map(([titulo, d], i) => (
              <li key={i}>
                <span title={titulo}>{titulo}</span>
                <span className="trilho"><i className="anima-barra" style={{ width: `${(d / Math.max(1, maisVelho ?? 1)) * 100}%`, background: d > 14 ? COR.ate : COR.n1 }} /></span>
                <span>{d} {d === 1 ? "dia" : "dias"}</span>
              </li>
            ))}
          </ul>
        </Cartao>
      )}
    </>
  );
}

export function CanalBlog({ p }: { p: Painel }) {
  const b = p.blog, sec = p.site.por_secao;
  const tot = (sec.blog ?? 0) + (sec.site ?? 0) + (sec.lp ?? 0) || 1;
  const pct = Math.round(((sec.blog ?? 0) / tot) * 100);
  const lido = b.mais_lidos[0];
  return (
    <>
      <Cabecalho id="blog" nome="Blog" link="/calendario" botao="Abrir calendário"
        resumo={`${b.publicados_30d} artigos em 30 dias e ${b.agendados} agendados. O blog traz ${pct}% das visitas do site.`} />
      <Faixa itens={[
        { rotulo: "Artigos em 30 dias", valor: b.publicados_30d },
        { rotulo: "Agendados", valor: b.agendados },
        { rotulo: "Visitas no blog", valor: sec.blog ?? 0, detalhe: `${pct}% das visitas do site, 30 dias` },
        { rotulo: "No mais lido", valor: lido?.[1] ?? null, detalhe: lido ? nomePagina(lido[0]) : undefined },
      ]} />
      <div className="g21">
        <Cartao titulo="Artigos por semana" nota="12 semanas para trás, 8 para a frente"><PorSemana semanas={b.semanas} /></Cartao>
        <Cartao titulo="Próximos artigos"><Agenda itens={b.proximos} /></Cartao>
      </div>
      <Cartao titulo="Mais lidos" nota="30 dias">
        <Ranking itens={b.mais_lidos.map(([c, v]) => [nomePagina(c), v])} unidade=" visualizações" />
      </Cartao>
    </>
  );
}
