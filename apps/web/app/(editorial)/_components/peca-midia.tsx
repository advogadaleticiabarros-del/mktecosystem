"use client";

import { Clapperboard, FileText, Mic } from "lucide-react";
import { cn } from "@/lib/utils";
import { capaDaPeca, videoDaPeca, type ContentPieceEditorial } from "../_lib/types";
import { STATUS_EDITORIAL } from "../_lib/types";

/** A imagem que representa a peça: arte, capa ou o primeiro quadro do vídeo do Reels. */
export function PecaMidia({ peca, className }: { peca: ContentPieceEditorial; className?: string }) {
  const capa = capaDaPeca(peca);
  const video = videoDaPeca(peca);
  const caixa = cn("relative overflow-hidden bg-surface-sunken", className);
  if (capa) {
    return (
      <span className={caixa}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={capa} alt="" loading="lazy" className="size-full object-cover" />
      </span>
    );
  }
  if (video) {
    return (
      <span className={caixa}>
        <video src={`${video}#t=1`} muted playsInline preload="metadata" className="size-full object-cover" />
        <Clapperboard className="absolute right-2 top-2 size-4 text-white drop-shadow" strokeWidth={1.5} aria-hidden />
      </span>
    );
  }
  const Icone = peca.tipo === "artigo" ? FileText : peca.tipo === "tiktok" ? Mic : Clapperboard;
  return (
    <span className={cn(caixa, "grid place-items-center text-ink-muted")}>
      <Icone className="size-6" strokeWidth={1.5} aria-hidden />
    </span>
  );
}

export function EtiquetaStatus({ status }: { status: string }) {
  const s = STATUS_EDITORIAL[status] ?? { rotulo: status };
  return (
    <span
      className={cn(
        "inline-flex h-6 w-fit shrink-0 items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 text-xs font-medium before:size-1.5 before:rounded-full before:bg-current",
        s.tom === "positivo" && "bg-positivo-soft text-positivo",
        s.tom === "atencao" && "bg-atencao-soft text-atencao",
        s.tom === "marca" && "bg-cobre-suave text-cobre-texto",
        !s.tom && "bg-surface-sunken text-ink-muted",
      )}
    >
      {s.rotulo}
    </span>
  );
}
