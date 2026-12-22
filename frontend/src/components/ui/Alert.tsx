import { CircleCheck, CircleAlert } from "lucide-react";

export function Alert({ message, success = false }: { message: string; success?: boolean }) {
  const Icon = success ? CircleCheck : CircleAlert;
  return <div role={success ? "status" : "alert"} className={success ? "alert success" : "alert error"}>
    <Icon aria-hidden size={18} /><span>{message}</span>
  </div>;
}
