"use client";

import { useEffect, useState } from "react";
import { CalendarClock, ExternalLink, Globe, MapPin, Navigation, Phone, Plus, Send, Star, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { uploadMidia } from "@/lib/midia";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { AvisoSecao, Campo, Etiqueta, Secao, TextoComOab, classeSelect } from "./comuns";
import { EnviarArquivo, Mensagem, bloqueia, useAcao } from "./abas-gestao";
import type { Painel, ProblemaOab, Servico } from "./tipos";

const WHATSAPP = "https://wa.me/5527995151402";

/* Atributos do Google que fazem sentido mostrar, em português. Só entram os ligados. */
const ATRIBUTOS: Record<string, string> = {
  offers_online_appointments: "Atendimento online",
  has_onsite_services: "Atendimento no local",
  welcomes_lgbtq: "Acolhe LGBTQIA+",
  is_transgender_safespace: "Espaço seguro para pessoas trans",
  is_owned_by_women: "Empresa de mulher",
  has_parking_street_free: "Estacionamento gratuito na rua",
  has_wheelchair_accessible_entrance: "Entrada acessível",
  requires_appointments: "Atende só com hora marcada",
};
const LINKS: Record<string, string> = { url_whatsapp: "WhatsApp", url_instagram: "Instagram", url_linkedin: "LinkedIn", url_facebook: "Facebook", url_youtube: "YouTube" };

/* Os serviços padrão vêm do Google em inglês. */
const SERVICO_PADRAO: Record<string, string> = {
  "will writing": "Testamentos",
  "civil rights litigation": "Ações de direitos civis",
  "workers compensation litigation": "Acidente de trabalho",
  "disability benefits litigation": "Benefícios por incapacidade",
  "eviction litigation": "Despejo",
  "traffic ticket litigation": "Multas de trânsito",
  "landlord and tenant litigation": "Locação: inquilino e proprietário",
  "divorce": "Divórcio",
  "family law": "Direito de família",
};

const CATEGORIA_FOTO: Record<string, string> = {
  COVER: "Capa",
  PROFILE: "Foto do perfil",
  LOGO: "Logo",
  EXTERIOR: "Fachada",
  INTERIOR: "Interior",
  AT_WORK: "No trabalho",
  TEAMS: "Equipe",
  ADDITIONAL: "Outras",
};

const DIAS = ["Domingo", "Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado"];

/** "Rio de Janeiro, RJ, Brasil" → "Rio de Janeiro, RJ"; tira CEP e o "Brasil" sozinho. */
function limparArea(lista: string[]): string[] {
  const limpos = lista
    .map((a) => a.replace(/,\s*\d{5}-\d{3}/g, "").replace(/,\s*Brasil$/i, "").trim())
    .filter((a) => a && a.toLowerCase() !== "brasil");
  return [...new Set(limpos)];
}

/** Situação agora, como o Google mostra: "Aberto · fecha às 21:30" ou "Fechado · abre amanhã às 08:00". */
function situacaoAgora(horarios: { dia: string; abre: string; fecha: string }[], agora: Date) {
  const hoje = DIAS[agora.getDay()];
  const min = agora.getHours() * 60 + agora.getMinutes();
  const paraMin = (h: string) => Number(h.slice(0, 2)) * 60 + Number(h.slice(3, 5));
  const deHoje = horarios.find((h) => h.dia === hoje);
  if (deHoje && min >= paraMin(deHoje.abre) && min < paraMin(deHoje.fecha)) return { aberto: true, texto: `fecha às ${deHoje.fecha}` };
  if (deHoje && min < paraMin(deHoje.abre)) return { aberto: false, texto: `abre hoje às ${deHoje.abre}` };
  for (let i = 1; i <= 7; i++) {
    const dia = DIAS[(agora.getDay() + i) % 7];
    const h = horarios.find((x) => x.dia === dia);
    if (h) return { aberto: false, texto: `abre ${i === 1 ? "amanhã" : dia.toLowerCase()} às ${h.abre}` };
  }
  return { aberto: false, texto: "sem horário cadastrado" };
}

/** Prévia de como o Perfil aparece na busca do Google, com o que está sendo editado. */
function PreviaGoogle({
  painel,
  descricao,
  site,
  agendar,
  agora,
}: {
  painel: Painel;
  descricao: string;
  site: string;
  agendar: string;
  agora: Date;
}) {
  const perfil = painel.perfil!;
  const av = painel.avaliacoes;
  const sit = situacaoAgora(perfil.horarios, agora);
  const fotos = painel.midia?.recentes ?? [];
  const botoes: { rotulo: string; icone: typeof Globe; href?: string }[] = [
    { rotulo: "Site", icone: Globe, href: site || undefined },
    { rotulo: "Rotas", icone: Navigation, href: perfil.maps_uri ?? undefined },
    { rotulo: "Ligar", icone: Phone, href: perfil.telefone ? `tel:${perfil.telefone.replace(/\D/g, "")}` : undefined },
    ...(agendar ? [{ rotulo: "Agendar", icone: CalendarClock, href: agendar }] : []),
  ];
  return (
    <div className="grid gap-3">
      <div className="flex items-baseline justify-between gap-2">
        <h2 className="font-sans text-[17px] font-medium leading-6">Como aparece no Google</h2>
        <span className="text-xs text-ink-muted">muda enquanto você edita</span>
      </div>
      <div className="overflow-hidden rounded-xl border border-line bg-white text-[#202124] shadow-[var(--shadow-md)] dark:bg-[#202124] dark:text-[#e8eaed]">
        {fotos.length > 0 && (
          <div className="flex h-32 gap-0.5 overflow-hidden bg-[#dadce0] dark:bg-[#3c4043]">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={fotos[0].url} alt="" className="h-32 w-2/3 object-cover" />
            <div className="flex w-1/3 flex-col gap-0.5">
              {fotos.slice(1, 3).map((f) => (
                // eslint-disable-next-line @next/next/no-img-element
                <img key={f.name} src={f.url} alt="" className="h-[63px] w-full object-cover" />
              ))}
            </div>
          </div>
        )}
        <div className="grid gap-2 p-4 font-[Arial,Helvetica,sans-serif]">
          <b className="text-[20px] font-normal leading-[26px]">{perfil.titulo}</b>
          {av?.media && (
            <span className="flex items-center gap-1 text-sm">
              {av.media.toLocaleString("pt-BR", { minimumFractionDigits: 1 })}
              <span className="flex text-[#fbbc04]">
                {Array.from({ length: 5 }).map((_, i) => <Star key={i} className="size-3.5 fill-current" strokeWidth={0} />)}
              </span>
              <span className="text-[#1a0dab] dark:text-[#8ab4f8]">{av.total} avaliações no Google</span>
            </span>
          )}
          <span className="text-sm text-[#70757a] dark:text-[#9aa0a6]">{perfil.categoria_principal} em {perfil.cidade}</span>
          <div className="flex flex-wrap gap-2 py-1">
            {botoes.map(({ rotulo, icone: Icone }) => (
              <span key={rotulo} className="inline-flex h-8 items-center gap-1.5 rounded-full border border-[#dadce0] px-3 text-[13px] text-[#1a73e8] dark:border-[#5f6368] dark:text-[#8ab4f8]">
                <Icone className="size-4" strokeWidth={1.75} /> {rotulo}
              </span>
            ))}
          </div>
          <p className="m-0 line-clamp-3 text-sm leading-5">{descricao || "Sem descrição"}</p>
          <dl className="m-0 grid gap-1.5 border-t border-[#ebebeb] pt-3 text-sm leading-5 dark:border-[#3c4043]">
            <div className="flex gap-1"><dt className="font-bold">Endereço:</dt><dd className="m-0">{perfil.endereco}</dd></div>
            <div className="flex gap-1">
              <dt className="font-bold">Horário:</dt>
              <dd className="m-0"><span className={sit.aberto ? "text-[#188038]" : "text-[#d93025]"}>{sit.aberto ? "Aberto" : "Fechado"}</span> · {sit.texto}</dd>
            </div>
            <div className="flex gap-1"><dt className="font-bold">Telefone:</dt><dd className="m-0">{perfil.telefone}</dd></div>
          </dl>
        </div>
      </div>
      <p className="m-0 text-xs leading-4 text-ink-muted">Simulação com os dados deste painel. O Google pode mostrar em outra ordem ou cortar textos.</p>
    </div>
  );
}

export function AbaPerfil({ painel, recarregar }: { painel: Painel; recarregar: () => Promise<void> }) {
  const perfil = painel.perfil;
  const [descricao, setDescricao] = useState(perfil?.descricao ?? "");
  const [oabDescricao, setOabDescricao] = useState<ProblemaOab[]>([]);
  const [site, setSite] = useState(perfil?.site ?? "");
  const [servicos, setServicos] = useState<Servico[]>(perfil?.servicos ?? []);
  const [agendar, setAgendar] = useState(painel.botoes?.find((b) => b.tipo === "APPOINTMENT")?.url ?? WHATSAPP);
  const [categoriaFoto, setCategoriaFoto] = useState("ADDITIONAL");
  const [agora] = useState(() => new Date());
  const acao = useAcao();

  useEffect(() => {
    setDescricao(perfil?.descricao ?? "");
    setSite(perfil?.site ?? "");
    setServicos(perfil?.servicos ?? []);
  }, [perfil]);

  if (!perfil) return <AvisoSecao erro={painel.erros.perfil} nome="Perfil" />;

  const salvarPerfil = (corpo: object, sucesso: string) =>
    acao.rodar("perfil", () => apiFetch("/presenca/perfil", { method: "PATCH", body: JSON.stringify(corpo) }), sucesso, recarregar);

  // O site do próprio cliente: o domínio do painel ou, sem ele, o site que já está no Perfil.
  const raiz = painel.dominio ? `https://${painel.dominio}` : site.split("?")[0].replace(/\/$/, "");
  const utm = `${raiz}/?utm_source=google&utm_medium=organic&utm_campaign=perfil-empresa`;
  const temRastreio = site.includes("utm_source=google");

  async function enviarFoto(arquivo: File) {
    await acao.rodar(
      "foto",
      async () => {
        const { url } = await uploadMidia(arquivo);
        return apiFetch("/presenca/fotos", { method: "POST", body: JSON.stringify({ url, categoria: categoriaFoto }) });
      },
      "Foto enviada ao Google. Ela aparece no Perfil depois que o Google processa, em alguns minutos.",
      recarregar,
    );
  }

  const atributos = Object.entries(painel.atributos ?? {}).filter(([k, v]) => v === true && ATRIBUTOS[k]).map(([k]) => ATRIBUTOS[k]);
  const links = Object.entries(painel.atributos ?? {})
    .filter(([k, v]) => LINKS[k] && Array.isArray(v) && v.length)
    .map(([k, v]) => ({ rotulo: LINKS[k], url: (v as string[])[0] }));
  const areas = limparArea(perfil.area_atendimento);
  const hoje = DIAS[agora.getDay()];
  const semDescricao = servicos.filter((s) => s.nome.trim() && !s.descricao.trim()).length;
  const fotosPorTipo = Object.entries(painel.midia?.por_categoria ?? {});
  const linkCls = "inline-flex items-center gap-1 text-[13px] font-medium underline decoration-line-strong underline-offset-4 hover:decoration-ink";

  return (
    <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_380px]">
      <div className="grid min-w-0 gap-6">
        <Mensagem m={acao.mensagem} />

        <Secao
          titulo="Dados do Perfil"
          descricao="Estes dados se mudam no painel do Google; aqui você confere se estão certos"
          acoes={
            perfil.maps_uri && (
              <a href={perfil.maps_uri} target="_blank" rel="noreferrer" className="inline-flex h-8 items-center gap-1.5 rounded-md border border-line-strong bg-surface-raised px-3 text-[13px] font-medium transition-colors hover:bg-surface-sunken [&_svg]:size-4">
                <ExternalLink /> Ver no Maps
              </a>
            )
          }
        >
          <dl className="m-0 grid gap-x-8 gap-y-5 text-sm leading-5 md:grid-cols-2">
            <div className="grid gap-1.5 md:col-span-2">
              <dt className="text-xs text-ink-muted">Categorias</dt>
              <dd className="m-0 flex flex-wrap gap-1.5">
                <Etiqueta tom="marca">{perfil.categoria_principal} · principal</Etiqueta>
                {perfil.categorias_adicionais.map((c) => <Etiqueta key={c}>{c}</Etiqueta>)}
              </dd>
            </div>
            <div className="grid content-start gap-1">
              <dt className="text-xs text-ink-muted">Endereço</dt>
              <dd className="m-0 flex gap-2"><MapPin className="mt-0.5 size-4 shrink-0 text-ink-muted" strokeWidth={1.5} />{perfil.endereco}</dd>
            </div>
            <div className="grid content-start gap-1">
              <dt className="text-xs text-ink-muted">Telefones</dt>
              <dd className="m-0 grid gap-0.5 font-mono text-[13px]">
                {[perfil.telefone, ...perfil.telefones_extras].filter(Boolean).map((t) => <span key={t}>{t}</span>)}
              </dd>
            </div>
            <div className="grid content-start gap-1.5">
              <dt className="text-xs text-ink-muted">Horário</dt>
              <dd className="m-0">
                <table className="w-full border-collapse text-[13px]">
                  <tbody>
                    {DIAS.slice(1).concat(DIAS[0]).map((dia) => {
                      const h = perfil.horarios.find((x) => x.dia === dia);
                      return (
                        <tr key={dia} className={cn(dia === hoje && "font-medium")}>
                          <td className="py-0.5 pr-3">
                            {dia}
                            {dia === hoje && <span aria-hidden className="ml-1.5 inline-block size-1.5 rounded-full bg-[var(--brand-cobre)] align-[2px]" />}
                          </td>
                          <td className="py-0.5 text-right font-mono tabular-nums text-ink-muted">{h ? `${h.abre} às ${h.fecha}` : "fechado"}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </dd>
            </div>
            <div className="grid content-start gap-1.5">
              <dt className="text-xs text-ink-muted">Área de atendimento · {areas.length} cidades</dt>
              <dd className="m-0 flex flex-wrap gap-1.5">{areas.map((a) => <Etiqueta key={a}>{a}</Etiqueta>)}</dd>
            </div>
            {atributos.length > 0 && (
              <div className="grid content-start gap-1.5">
                <dt className="text-xs text-ink-muted">Atributos ligados</dt>
                <dd className="m-0 flex flex-wrap gap-1.5">{atributos.map((a) => <Etiqueta key={a} tom="positivo">{a}</Etiqueta>)}</dd>
              </div>
            )}
            {links.length > 0 && (
              <div className="grid content-start gap-1.5">
                <dt className="text-xs text-ink-muted">Links no Perfil</dt>
                <dd className="m-0 flex flex-wrap gap-x-4 gap-y-1">
                  {links.map((l) => (
                    <a key={l.rotulo} href={l.url} target="_blank" rel="noreferrer" className={linkCls}>{l.rotulo} <ExternalLink className="size-3.5" /></a>
                  ))}
                </dd>
              </div>
            )}
          </dl>
        </Secao>

        <Secao
          titulo="Descrição"
          descricao="Até 750 caracteres. Nada vai para o Google sem você salvar"
          acoes={
            <Button
              size="sm"
              variant="outline"
              disabled={acao.ocupado === "sugerir"}
              onClick={() =>
                acao.rodar("sugerir", () => apiFetch("/presenca/perfil/sugerir-descricao", { method: "POST" }), "Sugestão pronta. Revise antes de salvar.", async (r) =>
                  setDescricao((await r.json()).texto),
                )
              }
            >
              Sugerir texto
            </Button>
          }
        >
          <TextoComOab valor={descricao} aoMudar={setDescricao} linhas={8} limite={750} aoConferir={setOabDescricao} />
          <div className="flex flex-wrap items-center gap-3">
            <Button
              disabled={acao.ocupado === "perfil" || descricao.length > 750 || bloqueia(oabDescricao) || descricao === perfil.descricao}
              onClick={() => salvarPerfil({ descricao }, "Descrição atualizada no Google.")}
            >
              <Send /> Salvar descrição no Google
            </Button>
            {descricao !== perfil.descricao && (
              <button type="button" className="text-[13px] text-ink-muted underline underline-offset-4" onClick={() => setDescricao(perfil.descricao)}>
                Desfazer mudanças
              </button>
            )}
          </div>
        </Secao>

        <Secao
          titulo="Serviços"
          descricao={`${servicos.length} serviços${semDescricao ? `, ${semDescricao} sem descrição` : ""}. Serviço com descrição ajuda o Google a mostrar o Perfil para buscas sobre aquele assunto`}
        >
          <ul className="m-0 grid list-none gap-2 p-0">
            {servicos.map((s, i) => (
              <li key={i} className="grid gap-2 rounded-md border border-line p-3 md:grid-cols-[14rem_minmax(0,1fr)_auto] md:items-start">
                <div className="grid gap-1.5">
                  <Input aria-label="Nome do serviço" value={s.nome} placeholder="Nome do serviço" onChange={(e) => setServicos(servicos.map((x, j) => (j === i ? { ...x, nome: e.target.value } : x)))} />
                  {s.nome.trim() && !s.descricao.trim() && <Etiqueta tom="atencao">Sem descrição</Etiqueta>}
                </div>
                <Input aria-label="Descrição do serviço" value={s.descricao} placeholder="Uma ou duas frases sobre o serviço" onChange={(e) => setServicos(servicos.map((x, j) => (j === i ? { ...x, descricao: e.target.value } : x)))} />
                <Button variant="ghost" size="icon" aria-label={`Remover ${s.nome || "serviço"}`} title="Remover" onClick={() => setServicos(servicos.filter((_, j) => j !== i))}><Trash2 /></Button>
              </li>
            ))}
          </ul>
          <div className="flex flex-wrap gap-2">
            <Button variant="outline" size="sm" onClick={() => setServicos([...servicos, { nome: "", descricao: "" }])}><Plus /> Adicionar serviço</Button>
            <Button size="sm" disabled={acao.ocupado === "perfil"} onClick={() => salvarPerfil({ servicos: servicos.filter((s) => s.nome.trim()) }, "Serviços atualizados no Google.")}>
              <Send /> Salvar serviços no Google
            </Button>
          </div>
          {!!perfil.servicos_padrao?.length && (
            <div className="grid gap-1.5">
              <span className="text-xs text-ink-muted">Serviços padrão do Google, editáveis só no painel do Google</span>
              <div className="flex flex-wrap gap-1.5">{perfil.servicos_padrao.map((s) => <Etiqueta key={s}>{SERVICO_PADRAO[s.toLowerCase()] ?? s}</Etiqueta>)}</div>
            </div>
          )}
        </Secao>

        <div className="grid items-start gap-6 lg:grid-cols-2">
          <Secao titulo="Link do site" descricao="Com o rastreio, o Analytics separa as visitas que vêm do Perfil">
            <Input aria-label="Link do site" value={site} onChange={(e) => setSite(e.target.value)} />
            <span className="text-xs text-ink-muted">{temRastreio ? "Com rastreio do Google ligado" : "Sem rastreio: as visitas do Perfil se misturam com as outras"}</span>
            <div className="flex flex-wrap gap-2">
              {!temRastreio && <Button size="sm" variant="outline" onClick={() => setSite(utm)}>Usar link com rastreio</Button>}
              <Button size="sm" disabled={acao.ocupado === "perfil" || site === perfil.site} onClick={() => salvarPerfil({ site }, "Link do site atualizado no Google.")}><Send /> Salvar link</Button>
            </div>
          </Secao>
          <Secao titulo="Botão Agendar" descricao="Aparece no Perfil para quem quer marcar horário">
            <AvisoSecao erro={painel.erros.botoes} nome="Botões do Perfil" />
            <Input aria-label="Link do botão Agendar" value={agendar} onChange={(e) => setAgendar(e.target.value)} />
            <span className="text-xs text-ink-muted">{agendar.includes("wa.me") ? "Abre o WhatsApp com a mensagem pronta" : "Abre o link acima"}</span>
            <Button
              className="justify-self-start"
              size="sm"
              disabled={acao.ocupado === "botao"}
              onClick={() => acao.rodar("botao", () => apiFetch("/presenca/botao", { method: "PUT", body: JSON.stringify({ tipo: "APPOINTMENT", url: agendar }) }), "Botão Agendar salvo no Google.", recarregar)}
            >
              <CalendarClock /> Salvar botão
            </Button>
          </Secao>
        </div>

        <Secao
          titulo="Fotos"
          descricao={painel.midia ? `${painel.midia.fotos} fotos e ${painel.midia.videos} vídeos no Perfil. Perfis com fachada, sala e equipe recebem mais cliques` : undefined}
        >
          <AvisoSecao erro={painel.erros.midia} nome="Fotos" />
          {fotosPorTipo.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {fotosPorTipo.map(([k, n]) => <Etiqueta key={k}>{`${CATEGORIA_FOTO[k] ?? k}: ${n}`}</Etiqueta>)}
              {["INTERIOR", "TEAMS", "AT_WORK"].filter((k) => !painel.midia?.por_categoria[k]).map((k) => (
                <Etiqueta key={k} tom="atencao">{`Falta: ${CATEGORIA_FOTO[k]}`}</Etiqueta>
              ))}
            </div>
          )}
          {painel.midia && painel.midia.recentes.length > 0 && (
            <div className="grid grid-cols-3 gap-2 sm:grid-cols-4 lg:grid-cols-6">
              {painel.midia.recentes.map((m) => (
                // eslint-disable-next-line @next/next/no-img-element
                <img key={m.name} src={m.url} alt="" loading="lazy" className="aspect-square w-full rounded-md bg-surface-sunken object-cover" />
              ))}
            </div>
          )}
          <div className="flex flex-wrap items-end gap-2">
            <Campo rotulo="Tipo de foto" htmlFor="tipo-foto" className="w-full sm:w-56">
              <select id="tipo-foto" value={categoriaFoto} onChange={(e) => setCategoriaFoto(e.target.value)} className={classeSelect}>
                {["ADDITIONAL", "AT_WORK", "TEAMS", "INTERIOR", "EXTERIOR", "COVER", "LOGO"].map((k) => <option key={k} value={k}>{CATEGORIA_FOTO[k]}</option>)}
              </select>
            </Campo>
            <EnviarArquivo rotulo="Enviar foto" ocupado={acao.ocupado === "foto"} aoEscolher={enviarFoto} />
          </div>
        </Secao>
      </div>

      <aside className="min-w-0 xl:sticky xl:top-6">
        <PreviaGoogle painel={painel} descricao={descricao} site={site} agendar={agendar} agora={agora} />
      </aside>
    </div>
  );
}
