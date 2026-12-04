"use client";

import { useMemo, useState } from "react";
import { ArrowDown, ArrowUp, Search } from "lucide-react";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { classificador, mudancas, oportunidades, porFaixa, porTema, posicaoMedia, semClique, type Busca, type ClienteBuscas } from "../_lib/buscas";
import { Aviso, AvisoSecao, Etiqueta, Faixa, Kpi, Secao, Tabela } from "./comuns";
import { numero, type Painel } from "./tipos";

const pct = (v: number) => `${v.toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;
const pos = (v: number) => v.toLocaleString("pt-BR", { maximumFractionDigits: 1 });

/** Barra horizontal fina (lista com barras: o caderno usa isso para partes de um todo). */
function Barra({ valor, maximo, destaque }: { valor: number; maximo: number; destaque?: boolean }) {
  return (
    <span className="block h-2 w-full overflow-hidden rounded-full bg-surface-sunken">
      <span className={cn("block h-full rounded-full", destaque ? "bg-cobre" : "bg-line-strong")} style={{ width: `${maximo ? Math.max((valor / maximo) * 100, 1.5) : 0}%` }} />
    </span>
  );
}

function ListaBuscas({ itens, extra, vazio, temaDa }: { itens: Busca[]; extra: (b: Busca) => React.ReactNode; vazio: string; temaDa: (termo: string) => string }) {
  if (!itens.length) return <p className="m-0 text-sm text-ink-muted">{vazio}</p>;
  return (
    <ul className="m-0 grid list-none divide-y divide-line p-0">
      {itens.map((b) => (
        <li key={b.termo} className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3 py-2.5 text-sm leading-5">
          <span className="min-w-0 break-words">
            {b.termo}
            <span className="block text-xs text-ink-muted">{temaDa(b.termo)}</span>
          </span>
          <span className="text-right font-mono text-[13px] tabular-nums">{extra(b)}</span>
        </li>
      ))}
    </ul>
  );
}

export function AbaBuscas({ painel, cliente }: { painel: Painel; cliente: ClienteBuscas | null }) {
  const gsc = painel.search_console;
  // Temas e região deste cliente (nome, ramo, serviços e cidade do Perfil dele), nunca os de outro.
  const { temaDa, ehLocal, regiao } = useMemo(() => classificador(cliente, painel.perfil), [cliente, painel.perfil]);
  const palavras = painel.palavras_chave ?? [];
  const [tema, setTema] = useState<string | null>(null);
  const [filtro, setFiltro] = useState("");

  const dados = useMemo(() => {
    if (!gsc) return null;
    const buscas = gsc.consultas;
    const impListadas = buscas.reduce((s, b) => s + b.impressoes, 0);
    const cliListados = buscas.reduce((s, b) => s + b.cliques, 0);
    const faixas = porFaixa(buscas);
    const temas = porTema(buscas, temaDa);
    const locais = buscas.filter((b) => ehLocal(b.termo));
    return {
      buscas,
      impListadas,
      cliListados,
      cobertura: gsc.totais_28d.impressoes ? (impListadas / gsc.totais_28d.impressoes) * 100 : 0,
      faixas,
      naPrimeira: impListadas ? ((faixas[0].impressoes + faixas[1].impressoes) / impListadas) * 100 : 0,
      temas,
      oportunidades: oportunidades(buscas),
      semClique: semClique(buscas),
      mudancas: gsc.consultas_anteriores ? mudancas(buscas, gsc.consultas_anteriores) : null,
      locais: { buscas: locais.length, impressoes: locais.reduce((s, b) => s + b.impressoes, 0) },
      posicao: posicaoMedia(buscas),
    };
  }, [gsc, temaDa, ehLocal]);

  if (!gsc || !dados) {
    return <AvisoSecao erro={painel.erros.search_console} nome="Search Console" />;
  }

  const maxTema = Math.max(...dados.temas.map((t) => t.impressoes), 1);
  const maxFaixa = Math.max(...dados.faixas.map((f) => f.impressoes), 1);
  const ganhoTotal = dados.oportunidades.reduce((s, o) => s + o.ganho, 0);
  const tabela = dados.buscas
    .filter((b) => !tema || temaDa(b.termo) === tema)
    .filter((b) => !filtro.trim() || b.termo.toLowerCase().includes(filtro.trim().toLowerCase()))
    .sort((a, b) => b.impressoes - a.impressoes);

  return (
    <div className="grid gap-6">
      <AvisoSecao erro={painel.erros.search_console} nome="Search Console" />

      <Faixa colunas={4}>
        <Kpi rotulo="Cliques no site" valor={gsc.totais_28d.cliques} anterior={gsc.totais_28d_anterior.cliques} comparacao="28 dias antes" />
        <Kpi rotulo="Aparições no Google" valor={gsc.totais_28d.impressoes} anterior={gsc.totais_28d_anterior.impressoes} comparacao="28 dias antes" />
        <Kpi rotulo="Posição média do site" valor={pos(gsc.totais_28d.posicao)} ajuda="Quanto menor, melhor (1 = topo)" />
        <Kpi rotulo="Buscas na 1ª página" valor={pct(dados.naPrimeira)} ajuda="Das aparições das buscas listadas, quantas tinham o site entre os 10 primeiros" />
      </Faixa>
      <p className="-mt-3 m-0 text-[13px] leading-5 text-ink-muted">
        Search Console, últimos 28 dias. O Google listou {numero(dados.buscas.length)} buscas diferentes, que somam {numero(dados.impListadas)} das {numero(gsc.totais_28d.impressoes)} aparições do site ({pct(dados.cobertura)}): o Google
        não mostra as buscas feitas por poucas pessoas. {regiao && <>{numero(dados.locais.buscas)} buscas citam a região ({regiao}).</>}
      </p>

      {dados.oportunidades.length > 0 && (
        <Aviso>
          <span>
            <b className="font-semibold">
              {dados.oportunidades.length} buscas estão perto do topo e podem render cerca de {numero(ganhoTotal)} cliques a mais por mês
            </b>{" "}
            se subirem para o 3º lugar. A maior: “{dados.oportunidades[0].termo}”.
          </span>
        </Aviso>
      )}

      <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)]">
        <Secao titulo="Temas que trazem o site" descricao="Aparições por assunto; toque num tema para ver as buscas dele na tabela">
          <ul className="m-0 grid list-none gap-1 p-0">
            {dados.temas.map((t, i) => (
              <li key={t.tema}>
                <button
                  type="button"
                  onClick={() => setTema(tema === t.tema ? null : t.tema)}
                  aria-pressed={tema === t.tema}
                  className={cn(
                    "grid w-full grid-cols-[minmax(0,10rem)_minmax(0,1fr)_auto] items-center gap-3 rounded-md px-2 py-2 text-left text-sm transition-colors sm:grid-cols-[minmax(0,13rem)_minmax(0,1fr)_7.5rem]",
                    tema === t.tema ? "bg-surface-sunken" : "hover:bg-surface-sunken/60",
                  )}
                >
                  <span className="min-w-0 truncate" title={t.tema}>{t.tema}</span>
                  <Barra valor={t.impressoes} maximo={maxTema} destaque={i === 0} />
                  <span className="text-right font-mono text-[13px] tabular-nums">
                    {numero(t.impressoes)}
                    <span className="block text-[11px] text-ink-muted">{t.buscas} buscas · {pos(t.posicao)}º</span>
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </Secao>

        <Secao titulo="Em que posição o site aparece" descricao="Aparições e cliques por faixa de posição">
          <ul className="m-0 grid list-none gap-3 p-0">
            {dados.faixas.map((f) => (
              <li key={f.id} className="grid gap-1.5 text-sm">
                <span className="flex items-baseline justify-between gap-3">
                  <span>{f.rotulo}</span>
                  <span className="font-mono text-[13px] tabular-nums">{numero(f.impressoes)}</span>
                </span>
                <Barra valor={f.impressoes} maximo={maxFaixa} destaque={f.id === "pagina1"} />
                <span className="text-xs text-ink-muted">
                  {f.buscas} buscas · {numero(f.cliques)} {f.cliques === 1 ? "clique" : "cliques"}
                  {f.impressoes ? ` · taxa de clique ${pct((f.cliques / f.impressoes) * 100)}` : ""}
                </span>
              </li>
            ))}
          </ul>
          <p className="m-0 text-[13px] leading-5 text-ink-muted">
            A faixa em cobre é a que mais rende com pouco esforço: o site já está na 1ª página e só precisa subir algumas posições.
          </p>
        </Secao>
      </div>

      <div className="grid items-start gap-6 xl:grid-cols-2">
        <Secao titulo="Perto do topo" descricao="Da 4ª à 20ª posição. Cliques a mais por mês se chegar ao 3º lugar, pela taxa média de clique de cada posição (estimativa)">
          <ListaBuscas temaDa={temaDa}
            itens={dados.oportunidades}
            vazio="Nenhuma busca entre a 4ª e a 20ª posição com aparições suficientes."
            extra={(b) => {
              const o = dados.oportunidades.find((x) => x.termo === b.termo)!;
              return (
                <>
                  <span className="text-positivo">+{numero(o.ganho)}</span>
                  <span className="block text-[11px] text-ink-muted">hoje {pos(b.posicao)}º</span>
                </>
              );
            }}
          />
        </Secao>
        <Secao titulo="Aparece e ninguém clica" descricao="Na 1ª página, com 10 ou mais aparições e nenhum clique. Vale rever o título e a descrição da página que aparece">
          <ListaBuscas temaDa={temaDa}
            itens={dados.semClique}
            vazio="Toda busca da 1ª página com 10 ou mais aparições teve clique."
            extra={(b) => (
              <>
                {numero(b.impressoes)}
                <span className="block text-[11px] text-ink-muted">{pos(b.posicao)}º lugar</span>
              </>
            )}
          />
        </Secao>
      </div>

      <Secao titulo="O que mudou" descricao="Comparado com os 28 dias anteriores; conta quem subiu ou caiu 3 posições ou mais">
        {!dados.mudancas ? (
          <p className="m-0 text-sm text-ink-muted">A comparação aparece depois da próxima atualização do painel (botão Atualizar agora, ou sozinho de madrugada).</p>
        ) : (
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="grid content-start gap-2">
              <h3 className="flex items-center gap-1.5 text-[13px] font-medium text-positivo"><ArrowUp className="size-4" /> Subiram</h3>
              <ListaBuscas temaDa={temaDa} itens={dados.mudancas.subiram} vazio="Nenhuma subiu 3 posições ou mais." extra={(b) => {
                const x = dados.mudancas!.subiram.find((s) => s.termo === b.termo)!;
                return <>{pos(x.antes)}º → {pos(b.posicao)}º</>;
              }} />
            </div>
            <div className="grid content-start gap-2">
              <h3 className="flex items-center gap-1.5 text-[13px] font-medium text-erro"><ArrowDown className="size-4" /> Caíram</h3>
              <ListaBuscas temaDa={temaDa} itens={dados.mudancas.cairam} vazio="Nenhuma caiu 3 posições ou mais." extra={(b) => {
                const x = dados.mudancas!.cairam.find((s) => s.termo === b.termo)!;
                return <>{pos(x.antes)}º → {pos(b.posicao)}º</>;
              }} />
            </div>
            <div className="grid content-start gap-2">
              <h3 className="text-[13px] font-medium">Novas · {numero(dados.mudancas.totalNovas)}</h3>
              <ListaBuscas temaDa={temaDa} itens={dados.mudancas.novas} vazio="Nenhuma busca nova com 5 ou mais aparições." extra={(b) => <>{numero(b.impressoes)}<span className="block text-[11px] text-ink-muted">{pos(b.posicao)}º</span></>} />
            </div>
          </div>
        )}
      </Secao>

      <Secao titulo="Todas as buscas" descricao={tema ? `Só o tema ${tema}. Toque no tema de novo, lá em cima, para ver todas` : "Das que mais aparecem para as que menos aparecem"}>
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative w-full sm:w-72">
            <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-ink-muted" strokeWidth={1.5} />
            <Input aria-label="Procurar busca" placeholder="Procurar" value={filtro} onChange={(e) => setFiltro(e.target.value)} className="pl-9" />
          </div>
          {tema && <button type="button" onClick={() => setTema(null)}><Etiqueta tom="marca">{tema} · tirar filtro</Etiqueta></button>}
          <span className="text-[13px] text-ink-muted">{numero(tabela.length)} buscas</span>
        </div>
        <Tabela
          inicial={25}
          vazio="Nenhuma busca com esse filtro."
          colunas={[{ rotulo: "Busca" }, { rotulo: "Aparições", alinhar: "direita" }, { rotulo: "Cliques", alinhar: "direita" }, { rotulo: "Taxa", alinhar: "direita" }, { rotulo: "Posição", alinhar: "direita" }]}
          linhas={tabela.map((c) => [
            <span key="t" className="inline-flex flex-wrap items-center gap-2">
              {c.termo}
              {c.posicao > 3 && c.posicao <= 20 && <Etiqueta tom="marca">Perto do topo</Etiqueta>}
            </span>,
            numero(c.impressoes), numero(c.cliques), `${c.ctr.toLocaleString("pt-BR")}%`, pos(c.posicao),
          ])}
        />
      </Secao>

      <div className="grid items-start gap-6 xl:grid-cols-2">
        <Secao titulo="Buscas que encontram o Perfil" descricao="Google e Maps, últimos 6 meses. O Google esconde números abaixo de 15">
          <AvisoSecao erro={painel.erros.palavras_chave} nome="Palavras buscadas" />
          <Tabela
            colunas={[{ rotulo: "Busca" }, { rotulo: "Vezes", alinhar: "direita" }]}
            linhas={palavras.map((p) => [p.termo, p.valor !== null ? numero(p.valor) : `menos de ${p.abaixo_de}`])}
          />
        </Secao>
        <Secao titulo="Páginas do site no Google" descricao="28 dias, das que mais aparecem para as que menos aparecem">
          <Tabela
            inicial={10}
            colunas={[{ rotulo: "Página" }, { rotulo: "Aparições", alinhar: "direita" }, { rotulo: "Cliques", alinhar: "direita" }, { rotulo: "Posição", alinhar: "direita" }]}
            linhas={[...gsc.paginas].sort((a, b) => b.impressoes - a.impressoes).map((p) => [
              <a key="p" href={p.pagina} target="_blank" rel="noreferrer" className="break-all underline decoration-line underline-offset-4 hover:decoration-ink">
                {p.pagina.replace(/^https?:\/\/[^/]+/, "") || "/"}
              </a>,
              numero(p.impressoes), numero(p.cliques), pos(p.posicao),
            ])}
          />
        </Secao>
      </div>
    </div>
  );
}
