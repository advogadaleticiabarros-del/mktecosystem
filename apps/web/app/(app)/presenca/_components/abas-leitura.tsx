"use client";

import { Check, ExternalLink, EyeOff, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { BarrasHorizontais, LinhaAlcance } from "../../crescimento/_components/graficos";
import { Aviso, AvisoSecao, Etiqueta, Faixa, Kpi, Secao, Tabela } from "./comuns";
import { numero, type Aba, type Painel, type Recomendacao } from "./tipos";

function serieLinha(pontos: { data: string; valor: number }[]) {
  const media = pontos.length ? pontos.reduce((s, p) => s + p.valor, 0) / pontos.length : 0;
  const pico = pontos.length ? pontos.reduce((a, b) => (b.valor > a.valor ? b : a)) : null;
  return { serie: pontos, media, pico };
}

const NOME_SECAO: Record<string, string> = { site: "Site", blog: "Blog", lp: "Landing pages", contato: "Página de contato" };
const linkCls = "font-medium underline decoration-line-strong underline-offset-4 transition-colors hover:decoration-ink";

/* ------------------------------------------------------------------ Resumo */

export function AbaResumo({ painel, irPara, pendentes }: { painel: Painel; irPara: (a: Aba) => void; pendentes: number }) {
  const d = painel.desempenho;
  const ga = painel.analytics;
  const gsc = painel.search_console;
  const av = painel.avaliacoes;
  return (
    <div className="grid gap-6">
      {(pendentes > 0 || (av?.sem_resposta ?? 0) > 0) && (
        <Aviso>
          <span>
            {pendentes > 0 && (
              <>
                <b className="font-semibold">{pendentes} {pendentes === 1 ? "melhoria pendente" : "melhorias pendentes"}</b> no Perfil e no site.{" "}
                <button type="button" className={linkCls} onClick={() => irPara("melhorias")}>Ver melhorias</button>
              </>
            )}
            {pendentes > 0 && (av?.sem_resposta ?? 0) > 0 && " "}
            {(av?.sem_resposta ?? 0) > 0 && (
              <>
                <b className="font-semibold">{av!.sem_resposta} {av!.sem_resposta === 1 ? "avaliação sem resposta" : "avaliações sem resposta"}.</b>{" "}
                <button type="button" className={linkCls} onClick={() => irPara("avaliacoes")}>Responder</button>
              </>
            )}
          </span>
        </Aviso>
      )}

      <Secao titulo="Perfil da Empresa no Google" descricao="Últimos 30 dias, comparados com os 30 anteriores">
        <AvisoSecao erro={painel.erros.desempenho} nome="Desempenho do Perfil" />
        {d && (
          <>
            <Faixa>
              <Kpi rotulo="Aparições na Busca" valor={d.totais_30d.buscas} anterior={d.totais_30d_anterior.buscas} comparacao="30 dias antes" />
              <Kpi rotulo="Aparições no Maps" valor={d.totais_30d.maps} anterior={d.totais_30d_anterior.maps} comparacao="30 dias antes" />
              <Kpi rotulo="Ligações" valor={d.totais_30d.ligacoes} anterior={d.totais_30d_anterior.ligacoes} comparacao="30 dias antes" />
              <Kpi rotulo="Pedidos de rota" valor={d.totais_30d.rotas} anterior={d.totais_30d_anterior.rotas} comparacao="30 dias antes" />
              <Kpi rotulo="Cliques no site" valor={d.totais_30d.cliques_site} anterior={d.totais_30d_anterior.cliques_site} comparacao="30 dias antes" />
              <Kpi rotulo="Conversas" valor={d.totais_30d.conversas} anterior={d.totais_30d_anterior.conversas} comparacao="30 dias antes" />
              {av && <Kpi rotulo="Nota no Google" valor={av.media ? av.media.toLocaleString("pt-BR", { minimumFractionDigits: 1 }) : "—"} sufixo={`em ${av.total} avaliações`} />}
              {av && <Kpi rotulo="Avaliações sem resposta" valor={av.sem_resposta} />}
            </Faixa>
            <div className="grid gap-2">
              <p className="m-0 text-[13px] font-medium text-ink-muted">Aparições por dia na Busca e no Maps, 90 dias</p>
              <LinhaAlcance {...serieLinha(d.serie.map((p) => ({ data: p.data, valor: p.buscas + p.maps })))} unidade="aparições" rotulo="Aparições por dia" />
            </div>
          </>
        )}
      </Secao>

      <div className="grid items-start gap-6 xl:grid-cols-2">
        <Secao titulo="Site" descricao="Visitas no site, blog e landing pages pelo Google Analytics, 30 dias">
          <AvisoSecao erro={painel.erros.analytics} nome="Google Analytics" />
          {ga && (
            <>
              <Faixa colunas={3}>
                <Kpi rotulo="Visitas" valor={ga.totais_30d.sessoes} anterior={ga.totais_30d_anterior.sessoes} comparacao="30 dias antes" />
                <Kpi rotulo="Pessoas" valor={ga.totais_30d.usuarios} anterior={ga.totais_30d_anterior.usuarios} comparacao="30 dias antes" />
                <Kpi rotulo="Conversões" valor={ga.totais_30d.conversoes} anterior={ga.totais_30d_anterior.conversoes} comparacao="30 dias antes" />
              </Faixa>
              <LinhaAlcance {...serieLinha(ga.serie.map((p) => ({ data: p.data, valor: p.sessoes })))} unidade="visitas" rotulo="Visitas por dia" />
            </>
          )}
        </Secao>
        <Secao titulo="Busca orgânica" descricao="Como o site aparece no Google pelo Search Console, 28 dias">
          <AvisoSecao erro={painel.erros.search_console} nome="Search Console" />
          {gsc && (
            <>
              <Faixa colunas={4}>
                <Kpi rotulo="Cliques" valor={gsc.totais_28d.cliques} anterior={gsc.totais_28d_anterior.cliques} comparacao="28 dias antes" />
                <Kpi rotulo="Aparições" valor={gsc.totais_28d.impressoes} anterior={gsc.totais_28d_anterior.impressoes} comparacao="28 dias antes" />
                <Kpi rotulo="Taxa de clique" valor={gsc.totais_28d.ctr.toLocaleString("pt-BR")} sufixo="%" />
                <Kpi rotulo="Posição média" valor={gsc.totais_28d.posicao.toLocaleString("pt-BR")} ajuda="Quanto menor, melhor (1 = topo)" />
              </Faixa>
              <LinhaAlcance {...serieLinha(gsc.serie.map((p) => ({ data: p.data, valor: p.cliques })))} unidade="cliques" rotulo="Cliques por dia" />
            </>
          )}
        </Secao>
      </div>

      {ga && (
        <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1.6fr)_minmax(0,1fr)]">
          <Secao titulo="Contatos pelo site" descricao="Cliques no WhatsApp, para ligar e formulários aceitos pelo CRM, 30 dias. Medição desde 22/10/2026">
            <Faixa>
              <Kpi rotulo="Total de contatos" valor={ga.contatos?.total_30d ?? 0} />
              <Kpi rotulo="WhatsApp" valor={ga.contatos?.por_tipo.whatsapp ?? 0} />
              <Kpi rotulo="Ligações" valor={ga.contatos?.por_tipo.ligacao ?? 0} />
              <Kpi rotulo="Formulários" valor={ga.contatos?.por_tipo.formulario ?? 0} />
            </Faixa>
          </Secao>
          <Secao
            titulo="Visitas vindas de IAs"
            descricao="ChatGPT, Gemini, Perplexity e Copilot, 90 dias"
            acoes={<Button size="sm" variant="outline" onClick={() => irPara("site")}>Ver site e IAs</Button>}
          >
            <b className="font-display text-[28px] font-semibold leading-8 tabular-nums">{numero(ga.ia.total_90d)}</b>
            <p className="m-0 text-sm text-ink-muted">
              {ga.ia.por_fonte.length ? ga.ia.por_fonte.map((f) => `${f.fonte}: ${numero(f.sessoes)}`).join(" · ") : "Nenhuma visita vinda de IA ainda"}
            </p>
          </Secao>
        </div>
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ Melhorias */

const TOM_PRIORIDADE = { alta: "erro", media: "atencao", baixa: undefined } as const;
const NOME_PRIORIDADE = { alta: "Prioridade alta", media: "Prioridade média", baixa: "Prioridade baixa" };
const ABA_DA_ACAO: Record<string, Aba> = { editar_perfil: "perfil", responder_avaliacoes: "avaliacoes", criar_post: "posts", enviar_fotos: "perfil" };
const NOME_AREA: Record<string, string> = { configuracao: "Configuração", perfil: "Perfil", avaliacoes: "Avaliações", conteudo: "Conteúdo", busca: "Busca", site: "Site", ia: "IAs" };

export function AbaMelhorias({
  recomendacoes,
  marcar,
  irPara,
}: {
  recomendacoes: Recomendacao[];
  marcar: (chave: string, status: Recomendacao["status"]) => void;
  irPara: (a: Aba) => void;
}) {
  const ordem = { alta: 0, media: 1, baixa: 2 };
  const pendentes = recomendacoes.filter((r) => r.status === "pendente").sort((a, b) => ordem[a.prioridade] - ordem[b.prioridade]);
  const resolvidas = recomendacoes.filter((r) => r.status !== "pendente");
  return (
    <div className="grid gap-4">
      {!pendentes.length && (
        <div className="rounded-lg border border-dashed border-line-strong px-6 py-8 text-center text-sm text-ink-muted">
          Nenhuma melhoria pendente. O Orbit revisa tudo de novo a cada atualização.
        </div>
      )}
      {pendentes.length > 0 && (
        <ul className="m-0 grid list-none divide-y divide-line rounded-lg border border-line bg-surface-raised p-0 shadow-[var(--shadow-sm)]">
          {pendentes.map((r) => (
            <li key={r.chave} className="grid gap-3 p-4 sm:px-6 sm:py-5">
              <div className="flex flex-wrap items-center gap-2">
                <Etiqueta tom={TOM_PRIORIDADE[r.prioridade]}>{NOME_PRIORIDADE[r.prioridade]}</Etiqueta>
                <span className="text-xs text-ink-muted">{NOME_AREA[r.area] ?? r.area}</span>
              </div>
              <div className="grid gap-1">
                <h3 className="font-display text-[15px] font-semibold leading-[22px]">{r.titulo}</h3>
                <p className="m-0 max-w-[75ch] text-sm leading-5 text-ink-muted">{r.motivo}</p>
              </div>
              {r.itens.length > 0 && (
                <ul className="m-0 grid max-w-[75ch] gap-1 rounded-md bg-surface-sunken px-4 py-3 pl-8 text-sm leading-5">
                  {r.itens.map((i) => <li key={i} className="list-disc break-words">{i}</li>)}
                </ul>
              )}
              <p className="m-0 max-w-[75ch] text-sm leading-5">
                <span className="text-cobre-texto">O que fazer:</span> {r.acao}
              </p>
              <div className="flex flex-wrap gap-2">
                {r.aplicar && <Button size="sm" onClick={() => irPara(ABA_DA_ACAO[r.aplicar!])}>Fazer pelo Orbit</Button>}
                {r.link && (
                  <a href={r.link} target="_blank" rel="noreferrer" className="inline-flex h-8 items-center gap-1.5 rounded-md border border-line-strong bg-surface-raised px-3 text-[13px] font-medium transition-colors hover:bg-surface-sunken [&_svg]:size-4">
                    <ExternalLink /> Abrir
                  </a>
                )}
                <Button size="sm" variant="outline" onClick={() => marcar(r.chave, "feita")}><Check /> Marcar como feita</Button>
                <Button size="sm" variant="ghost" onClick={() => marcar(r.chave, "ignorada")}><EyeOff /> Ignorar</Button>
              </div>
            </li>
          ))}
        </ul>
      )}
      {resolvidas.length > 0 && (
        <details className="rounded-lg border border-line bg-surface-raised px-4 py-3 sm:px-6">
          <summary className="cursor-pointer text-sm font-medium text-ink-muted">Feitas e ignoradas <span className="font-mono text-xs">{resolvidas.length}</span></summary>
          <ul className="m-0 mt-3 grid list-none gap-1 p-0">
            {resolvidas.map((r) => (
              <li key={r.chave} className="flex items-center justify-between gap-3 py-1 text-sm">
                <span className="min-w-0 text-ink-muted">
                  <span className={cn(r.status === "feita" && "line-through")}>{r.titulo}</span>
                  <span className="ml-2 text-xs">{r.status === "feita" ? "feita" : "ignorada"}</span>
                </span>
                <Button size="xs" variant="ghost" onClick={() => marcar(r.chave, "pendente")}><RotateCcw /> Reabrir</Button>
              </li>
            ))}
          </ul>
        </details>
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ Buscas */

export function AbaBuscas({ painel }: { painel: Painel }) {
  const palavras = painel.palavras_chave ?? [];
  const gsc = painel.search_console;
  const perto = (p: number) => p >= 4 && p <= 20;
  return (
    <div className="grid gap-6">
      <Secao titulo="O que as pessoas buscam antes de achar o Perfil" descricao="Termos digitados no Google e no Maps, últimos 6 meses. O Google esconde números abaixo de 15">
        <AvisoSecao erro={painel.erros.palavras_chave} nome="Palavras buscadas" />
        <Tabela
          colunas={[{ rotulo: "Busca" }, { rotulo: "Vezes", alinhar: "direita" }]}
          linhas={palavras.map((p) => [p.termo, p.valor !== null ? numero(p.valor) : `menos de ${p.abaixo_de}`])}
        />
      </Secao>
      <Secao
        titulo="Buscas em que o site aparece"
        descricao="Search Console, 28 dias. As marcadas estão entre a 4ª e a 20ª posição: perto do topo, valem um reforço no conteúdo"
      >
        <AvisoSecao erro={painel.erros.search_console} nome="Search Console" />
        {gsc && (
          <Tabela
            inicial={25}
            colunas={[{ rotulo: "Busca" }, { rotulo: "Aparições", alinhar: "direita" }, { rotulo: "Cliques", alinhar: "direita" }, { rotulo: "Taxa", alinhar: "direita" }, { rotulo: "Posição", alinhar: "direita" }]}
            linhas={[...gsc.consultas].sort((a, b) => b.impressoes - a.impressoes).slice(0, 100).map((c) => [
              <span key="t" className="inline-flex flex-wrap items-center gap-2">
                {c.termo}
                {perto(c.posicao) && <Etiqueta tom="marca">Perto do topo</Etiqueta>}
              </span>,
              numero(c.impressoes), numero(c.cliques), `${c.ctr.toLocaleString("pt-BR")}%`, c.posicao.toLocaleString("pt-BR"),
            ])}
          />
        )}
      </Secao>
      {gsc && (
        <Secao titulo="Páginas do site no Google" descricao="28 dias, das que mais aparecem para as que menos aparecem">
          <Tabela
            inicial={25}
            colunas={[{ rotulo: "Página" }, { rotulo: "Aparições", alinhar: "direita" }, { rotulo: "Cliques", alinhar: "direita" }, { rotulo: "Taxa", alinhar: "direita" }, { rotulo: "Posição", alinhar: "direita" }]}
            linhas={[...gsc.paginas].sort((a, b) => b.impressoes - a.impressoes).map((p) => [
              <a key="p" href={p.pagina} target="_blank" rel="noreferrer" className="break-all underline decoration-line underline-offset-4 hover:decoration-ink">
                {p.pagina.replace(/^https?:\/\/[^/]+/, "") || "/"}
              </a>,
              numero(p.impressoes), numero(p.cliques), `${p.ctr.toLocaleString("pt-BR")}%`, p.posicao.toLocaleString("pt-BR"),
            ])}
          />
        </Secao>
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ Site e IAs */

function Item({ ok, texto }: { ok: boolean; texto: string }) {
  return (
    <li className="grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3 py-2.5 text-sm leading-5">
      <Etiqueta tom={ok ? "positivo" : "erro"}>{ok ? "Ok" : "Falta"}</Etiqueta>
      <span className="break-words pt-0.5">{texto}</span>
    </li>
  );
}

export function AbaSite({ painel }: { painel: Painel }) {
  const ga = painel.analytics;
  const site = painel.site;
  return (
    <div className="grid gap-6">
      <Secao titulo="Pronto para as IAs?" descricao="O que ChatGPT, Gemini, Perplexity e o Google precisam encontrar no site">
        <AvisoSecao erro={painel.erros.site} nome="Checagem do site" />
        {site ? (
          <ul className="m-0 grid list-none divide-y divide-line p-0">
            <Item ok={!site.robos_ia_bloqueados.length} texto={site.robos_ia_bloqueados.length ? `Robôs bloqueados no robots.txt: ${site.robos_ia_bloqueados.join(", ")}` : "Robôs de IA e de busca liberados no robots.txt"} />
            <Item ok={site.llms_txt} texto={site.llms_txt ? "Arquivo llms.txt publicado" : "Falta o arquivo llms.txt"} />
            <Item ok={site.home.schemas.some((s) => ["LegalService", "Attorney", "LocalBusiness"].includes(s))} texto={`Dados estruturados na página inicial: ${site.home.schemas.join(", ") || "nenhum"}`} />
            <Item ok={site.sitemap.ok} texto={site.sitemap.ok ? `Sitemap com ${site.sitemap.paginas} páginas${painel.sitemap_enviado ? ", enviado ao Google hoje" : ""}` : "Sitemap não encontrado"} />
            <Item ok={!site.paginas_sem_analytics.length} texto={site.paginas_sem_analytics.length ? `${site.paginas_sem_analytics.length} de ${site.paginas_html} páginas sem Google Analytics: ${site.paginas_sem_analytics.join(", ")}` : `Todas as ${site.paginas_html} páginas com Google Analytics`} />
            <Item ok={!site.paginas_sem_descricao.length} texto={site.paginas_sem_descricao.length ? `${site.paginas_sem_descricao.length} páginas sem descrição para o Google: ${site.paginas_sem_descricao.join(", ")}` : "Todas as páginas com descrição"} />
          </ul>
        ) : (
          !painel.erros.site && <p className="m-0 text-sm text-ink-muted">A checagem do site roda junto com a atualização do painel.</p>
        )}
      </Secao>
      <AvisoSecao erro={painel.erros.analytics} nome="Google Analytics" />
      {ga && (
        <div className="grid items-start gap-6 xl:grid-cols-2">
          <Secao titulo="Visualizações por parte do site" descricao="30 dias">
            <BarrasHorizontais itens={Object.entries(ga.por_secao).sort((a, b) => b[1] - a[1]).map(([s, v], i) => ({ rotulo: NOME_SECAO[s] ?? s, valor: v, destaque: i === 0 }))} />
          </Secao>
          <Secao titulo="De onde vêm as visitas" descricao="30 dias, origem e meio">
            <BarrasHorizontais itens={ga.origens.slice(0, 10).map((o, i) => ({ rotulo: `${o.origem} / ${o.meio}`, valor: o.sessoes, destaque: i === 0 }))} />
          </Secao>
        </div>
      )}
      {ga && (
        <Secao titulo="Que páginas geram contato" descricao="30 dias. Cliques no WhatsApp, para ligar e formulários aceitos, por página">
          <Tabela
            vazio="Nenhum contato registrado ainda. A medição começou em 22/10/2026."
            colunas={[{ rotulo: "Página" }, { rotulo: "WhatsApp", alinhar: "direita" }, { rotulo: "Ligações", alinhar: "direita" }, { rotulo: "Formulários", alinhar: "direita" }]}
            linhas={(ga.contatos?.por_pagina ?? []).slice(0, 30).map((p) => [
              <span key="c" className="break-all">{p.caminho}</span>, numero(p.whatsapp), numero(p.ligacao), numero(p.formulario),
            ])}
          />
        </Secao>
      )}
      {ga && (
        <Secao titulo="Páginas mais vistas" descricao="30 dias, site, blog e landing pages">
          <Tabela
            inicial={25}
            colunas={[{ rotulo: "Página" }, { rotulo: "Parte" }, { rotulo: "Visualizações", alinhar: "direita" }, { rotulo: "Visitas", alinhar: "direita" }]}
            linhas={ga.paginas.slice(0, 60).map((p) => [
              <span key="c" className="break-all">{p.host.startsWith("contato.") ? `contato · ${p.caminho}` : p.caminho}</span>,
              NOME_SECAO[p.secao] ?? p.secao, numero(p.visualizacoes), numero(p.sessoes),
            ])}
          />
        </Secao>
      )}
    </div>
  );
}
