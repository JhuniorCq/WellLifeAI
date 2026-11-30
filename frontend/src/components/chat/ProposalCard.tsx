import type { WellnessProposal } from "../../types/ai";

interface ProposalCardProps {
  proposal: WellnessProposal;
  onApprove: () => void;
  onReject: () => void;
  loading: boolean;
}

function ProposalCard({
  proposal,
  onApprove,
  onReject,
  loading,
}: ProposalCardProps) {
  return (
    <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-5">
      <div className="mb-4">
        <span className="text-xs font-semibold uppercase tracking-wide text-emerald-700">
          Propuesta de bienestar
        </span>

        <h3 className="mt-2 text-lg font-bold text-slate-800">
          {proposal.title}
        </h3>

        <p className="mt-2 text-sm text-slate-600">{proposal.description}</p>
      </div>

      <div className="space-y-3 text-sm">
        <div>
          <span className="font-semibold text-slate-700">Categoría:</span>
          <p className="text-slate-600">{proposal.category}</p>
        </div>

        <div>
          <span className="font-semibold text-slate-700">Frecuencia:</span>
          <p className="text-slate-600">{proposal.frequency}</p>
        </div>

        <div>
          <span className="font-semibold text-slate-700">Justificación:</span>
          <p className="text-slate-600">{proposal.justification}</p>
        </div>
      </div>

      <div className="mt-5 flex flex-wrap gap-3">
        <button
          onClick={onApprove}
          disabled={loading}
          className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
        >
          Aprobar propuesta
        </button>

        <button
          onClick={onReject}
          disabled={loading}
          className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-50"
        >
          Rechazar
        </button>
      </div>
    </div>
  );
}

export default ProposalCard;
