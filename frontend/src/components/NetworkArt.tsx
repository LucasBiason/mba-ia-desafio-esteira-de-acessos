import { Cloud, GitFork, KeyRound, Mail, MessagesSquare, ShieldCheck } from "lucide-react";

export function NetworkArt() {
  return <div className="network" aria-hidden="true">
    <svg viewBox="0 0 402 176" fill="none" className="wires">
      <path d="M40 88H189 M184 88H256C288 88 257 26 302 26H381 M184 88H381 M184 88H256C288 88 257 150 302 150H381" />
      <path d="M192 88V26Q192 16 202 16H225 M192 88V150Q192 160 202 160H225" strokeDasharray="3 6" />
      <circle cx="92" cy="88" r="3" /><circle cx="270" cy="59" r="3" /><circle cx="270" cy="117" r="3" />
    </svg>
    <span className="art-key"><KeyRound size={24} /></span>
    <span className="art-shield"><ShieldCheck size={48} strokeWidth={1.65} /></span>
    <span className="art-mail"><Mail /></span>
    <span className="art-git"><GitFork /></span>
    <span className="art-chat"><MessagesSquare /></span>
    <span className="art-cloud"><Cloud /></span>
  </div>;
}
