"use client";

import { useState } from "react";
import { comparacao, fmt, variacao } from "../_lib/formatar";
import type { Painel, Par, Ponto } from "../_lib/tipos";
import { Numero, SerieDiaria, Variacao } from "./graficos";

/** Os cinco números do mês. O primeiro (visitas no site) é o maior. */
export function Placar({ p }: { p: Painel }) {
  const c = p.site.contatos;
  const ig = p.instagram.kpis;
  const itens: { rotulo: string; valor: number | null | undefined; par?: Par; detalhe: string; texto?: string; lider?: boolean }[] = [
    { rotulo: "Visitas no site", valor: p.site.visitas[0], par: p.site.visitas, detalhe: `${fmt(p.site.pessoas[0])} pessoas diferentes`, lider: true },
    { rotulo: "Cliques do Google", valor: p.busca.cliques[0], par: p.busca.cliques, detalhe: "28 dias", texto: "vs. 28 dias antes" },
    { rotulo: "Aparições no Google", valor: p.busca.aparicoes[0], par: p.busca.aparicoes, texto: "vs. 28 dias antes",
      detalhe: `posição média ${fmt(p.busca.posicao[0], 1)}${p.busca.posicao[1] ? ` (era ${fmt(p.busca.posicao[1], 1)})` : ""}` },
    { rotulo: "Contatos pelo site", valor: c.total,
      detalhe: `WhatsApp ${c.por_tipo.whatsapp ?? 0} · formulário ${c.por_tipo.formulario ?? 0} · ligação ${c.por_tipo.ligacao ?? 0}` },
    { rotulo: "Contas alcançadas no Instagram", valor: ig.alcance_30d,
      detalhe: `${fmt(ig.seguidores)} seguidores, +${fmt(ig.novos_seguidores_30d ?? 0)} no mês` },
  ];
  return (
    <section className="cartao placar entra" aria-label="Números do mês">
      {itens.map((k) => (
        <div key={k.rotulo} className={k.lider ? "kpi lider" : "kpi"}>
          <span className="rot">{k.rotulo}</span>
          <b><Numero valor={k.valor} /></b>
          {k.par && <Variacao par={k.par} texto={k.texto} />}
          <span className="det">{k.detalhe}</span>
        </div>
      ))}
    </section>
  );
}

type Metrica = { nome: string; serie: Ponto[]; unidade: string; frase: React.ReactNode };

function metricas(p: Painel): Record<string, Metrica> {
  const [igAtual, igAntes] = p.instagram.alcance_diario;
  const queda = variacao(igAtual, igAntes);
  return {
    visitas: { nome: "Visitas no site", serie: p.series.visitas, unidade: "visitas",
      frase: <>O site teve <em>{fmt(p.site.visitas[0])} visitas</em> em 30 dias{p.site.visitas[1] ? `, ${comparacao(p.site.visitas[0], p.site.visitas[1], "do mês anterior")}` : ""}.</> },
    cliques: { nome: "Cliques do Google", serie: p.series.cliques, unidade: "cliques",
      frase: <>A busca do Google trouxe <em>{fmt(p.busca.cliques[0])} cliques</em> em 28 dias{p.busca.cliques[1] ? `, ${comparacao(p.busca.cliques[0], p.busca.cliques[1])}` : ""}.</> },
    aparicoes: { nome: "Aparições no Google", serie: p.series.aparicoes, unidade: "aparições",
      frase: <>O site apareceu <em>{fmt(p.busca.aparicoes[0])} vezes</em> no Google em 28 dias{p.busca.aparicoes[1] ? `, ${comparacao(p.busca.aparicoes[0], p.busca.aparicoes[1])}` : ""}.</> },
    alcance: { nome: "Alcance no Instagram", serie: p.series.alcance, unidade: "contas",
      frase: <>O Instagram alcançou <em>{fmt(p.instagram.kpis.alcance_30d)} contas</em> em 30 dias.{queda !== null ? ` O alcance diário somado ${queda < 0 ? "caiu" : "subiu"} ${fmt(Math.abs(queda))}% sobre os 30 dias anteriores.` : ""}</> },
    perfil: { nome: "Perfil no Google", serie: p.series.perfil, unidade: "visualizações",
      frase: <>O Perfil da Empresa foi visto <em>{fmt(p.perfil.visualizacoes[0])} vezes</em> e gerou {fmt(p.perfil.rotas[0])} pedidos de rota no Maps.</> },
  };
}

/** Gráfico principal: 90 dias de uma métrica escolhida nos botões, com a frase que explica. */
export function Ultimos90({ p }: { p: Painel }) {
  const [chave, setChave] = useState("visitas");
  const todas = metricas(p);
  const m = todas[chave];
  return (
    <section className="cartao painel entra" style={{ animationDelay: "80ms" }}>
      <div className="painel-cab">
        <h3>Últimos 90 dias</h3>
        <div className="metricas" role="group" aria-label="Métrica do gráfico">
          {Object.entries(todas).map(([k, x]) => (
            <button key={k} type="button" aria-pressed={k === chave} onClick={() => setChave(k)}>{x.nome}</button>
          ))}
        </div>
      </div>
      <p className="frase">{m.frase}</p>
      <SerieDiaria serie={m.serie} unidade={m.unidade} altura={260} />
      <div className="legenda-g"><span><i />Cada dia</span><span><i className="l" />Média de 7 dias</span><span><i className="p" />Mês anterior (para comparar)</span></div>
    </section>
  );
}
