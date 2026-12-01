import { mergeProps } from "@base-ui/react/merge-props"
import { useRender } from "@base-ui/react/use-render"
import { cva, type VariantProps } from "class-variance-authority"

import { cn } from "@/lib/utils"

const badgeVariants = cva(
  "group/badge inline-flex h-6 w-fit shrink-0 items-center justify-center gap-1.5 overflow-hidden rounded-full border border-transparent px-2.5 text-xs font-medium whitespace-nowrap transition-colors has-data-[icon=inline-end]:pr-2 has-data-[icon=inline-start]:pl-2 [&>svg]:pointer-events-none [&>svg]:size-3!",
  {
    variants: {
      variant: {
        default: "bg-surface-sunken text-ink-muted",
        positivo: "bg-positivo-soft text-positivo before:size-1.5 before:rounded-full before:bg-current",
        atencao: "bg-atencao-soft text-atencao before:size-1.5 before:rounded-full before:bg-current",
        erro: "bg-erro-soft text-erro before:size-1.5 before:rounded-full before:bg-current",
        marca: "bg-cobre-suave text-cobre-texto before:size-1.5 before:rounded-full before:bg-current",
        secondary:
          "border-line bg-surface-raised text-ink-muted",
        destructive:
          "bg-erro-soft text-erro",
        outline:
          "border-line-strong text-foreground",
        ghost:
          "text-ink-muted hover:bg-surface-sunken",
        link: "text-cobre-texto underline-offset-4 hover:underline",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
)

function Badge({
  className,
  variant = "default",
  render,
  ...props
}: useRender.ComponentProps<"span"> & VariantProps<typeof badgeVariants>) {
  return useRender({
    defaultTagName: "span",
    props: mergeProps<"span">(
      {
        className: cn(badgeVariants({ variant }), className),
      },
      props
    ),
    render,
    state: {
      slot: "badge",
      variant,
    },
  })
}

export { Badge, badgeVariants }
