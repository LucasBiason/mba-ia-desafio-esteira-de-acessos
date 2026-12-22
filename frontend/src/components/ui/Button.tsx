import { Button as Primitive } from "@base-ui/react/button";
import { cva, type VariantProps } from "class-variance-authority";
import type { ComponentProps } from "react";

const variants = cva("btn", {
  variants: {
    variant: {
      default: "btn-primary",
      outline: "btn-outline",
      ghost: "btn-ghost",
      destructive: "btn-danger",
    },
  },
  defaultVariants: { variant: "default" },
});

type Props = ComponentProps<typeof Primitive> & VariantProps<typeof variants>;

export function Button({ variant, className, type = "button", ...props }: Props) {
  return <Primitive {...props} type={type} className={variants({
    variant, className: typeof className === "string" ? className : undefined,
  })} />;
}
