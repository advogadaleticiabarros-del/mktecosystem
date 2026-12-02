// Resposta de GET /desempenho (apps/api/app/services/desempenho.py e desempenho_painel.py).

export type Par = [number, number | null];
export type Ponto = [string, number];
export type Semana = { inicio: string; publicados: number; agendados: number; atual: boolean };

export type Lista = { titulo: string; colunas: string[]; linhas: (string | number)[][]; links?: (string | null)[] };
export type Secao = { chave: string; titulo: string; link: string; situacao: string; resumo: string; listas: Lista[] };

export type Painel = {
  series: { visitas: Ponto[]; cliques: Ponto[]; aparicoes: Ponto[]; posicao: Ponto[]; alcance: Ponto[]; perfil: Ponto[] };
  site: {
    visitas: Par; pessoas: Par;
    contatos: { total: number; por_tipo: Record<string, number>; por_pagina: { caminho: string; whatsapp: number; formulario: number; ligacao: number }[] };
    ia: { total_90d: number; por_fonte: [string, number][] };
    origens: [string, number][]; por_secao: Record<string, number>; paginas: [string, number][];
  };
  busca: {
    cliques: Par; aparicoes: Par; ctr: Par; posicao: Par;
    faixas: { rotulo: string; buscas: number; aparicoes: number; cliques: number }[];
    buscas_identificadas: number; aparicoes_identificadas: number;
    mais_cliques: Consulta[]; oportunidades: Consulta[];
    paginas: { pagina: string; cliques: number; aparicoes: number; posicao: number }[];
  };
  perfil: {
    visualizacoes: Par; rotas: Par; ligacoes: Par; cliques_site: Par;
    semanas: { inicio: string; busca: number; maps: number; rotas: number }[];
    avaliacoes: { media: number | null; total: number; notas: Record<string, number>; ultima_em: string | null; respondidas: number };
    posts: { total: number; ultimos_30d: number; ultimo_em: string | null; semanas: Semana[] };
    midia: { total: number; videos: number; ultima_em: string | null };
  };
  instagram: {
    kpis: Record<string, number>; alcance_diario: [number, number];
    posts: { data: string; formato: string; alcance: number; legenda: string; link: string | null }[];
    volume: { rotulo: string; posts: number; alcance_medio: number }[];
    formatos: { formato: string; posts: number; alcance_tipico: number; compartilhamentos: number; salvamentos: number; seguidores_ganhos: number }[];
    horarios: { hora: number; posts: number; alcance_tipico: number }[];
    dias: { dia: string; posts: number; alcance_tipico: number }[];
    areas: { area: string; posts: number; alcance_tipico: number }[];
    publico: { genero?: Fatia[]; idade?: Fatia[]; cidades?: Fatia[] };
    melhores: Melhor[];
    recomendacoes: string[];
  };
  linkedin: { publicados_30d: number; agendados: number; visitas_90d: number; contatos_90d: number; vence_em: number | null; conectado: boolean;
    semanas: Semana[]; presos: [string, string][]; proximos: [string, string][] };
  tiktok: { conectado: boolean; para_gravar: number; para_editar: number; na_fila: number; nos_rascunhos: number; publicados: number;
    fila_semanas: Semana[]; parados: [string, number][] };
  blog: { publicados_30d: number; agendados: number; semanas: Semana[]; proximos: [string, string][]; mais_lidos: [string, number][] };
};

export type Consulta = { termo: string; cliques: number; impressoes: number; ctr: number; posicao: number };
export type Fatia = { rotulo: string; valor: number; pct: number };
export type Melhor = { id: string | null; data: string; formato: string; alcance: number; compartilhamentos: number; seguidores_ganhos: number | null; link: string | null; legenda: string };

export type Desempenho = { avisos: { texto: string; link: string }[]; secoes: Secao[]; painel: Painel; gerado_em: string };
