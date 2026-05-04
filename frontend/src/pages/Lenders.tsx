import { useEffect, useState } from "react";
import { api } from "../api/client";

type LenderPolicy = {
  id: number;
  lender_name: string;
  program_name: string;
  min_fico: number | null;
  min_paynet: number | null;
  min_years_in_business: number | null;
  min_amount: number | null;
  max_amount: number | null;
  max_equipment_age: number | null;
  excluded_states: string[] | null;
  excluded_industries: string[] | null;
  allowed_equipment_types: string[] | null;
};

export default function LendersPage() {
  const [policies, setPolicies] = useState<LenderPolicy[]>([]);

  useEffect(() => {
    api.get("/lenders").then((res) => setPolicies(res.data));
  }, []);

  return (
    <main className="px-6 py-8">
      <div className="mx-auto max-w-7xl">
        <section className="mb-8 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
          <span className="rounded-full bg-indigo-50 px-3 py-1 text-sm font-semibold text-indigo-700">
            Policy Management
          </span>
          <h1 className="mt-4 text-4xl font-bold tracking-tight text-slate-950">
            Lender Policies
          </h1>
          <p className="mt-3 max-w-3xl text-slate-600">
            View normalized lender programs extracted from real equipment finance
            guideline documents.
          </p>
        </section>

        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {policies.map((policy) => (
            <article
              key={policy.id}
              className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md"
            >
              <div className="mb-5">
                <p className="text-sm font-semibold text-blue-600">
                  {policy.lender_name}
                </p>
                <h2 className="mt-1 text-xl font-bold text-slate-950">
                  {policy.program_name}
                </h2>
              </div>

              <div className="grid grid-cols-2 gap-3 text-sm">
                <Info label="Min FICO" value={policy.min_fico} />
                <Info label="Min PayNet" value={policy.min_paynet} />
                <Info label="Years in Business" value={policy.min_years_in_business} />
                <Info label="Max Equipment Age" value={policy.max_equipment_age} />
                <Info label="Min Amount" value={policy.min_amount} />
                <Info label="Max Amount" value={policy.max_amount} />
              </div>

              <div className="mt-5 space-y-3">
                <TagList
                  label="Excluded States"
                  values={policy.excluded_states}
                />
                <TagList
                  label="Excluded Industries"
                  values={policy.excluded_industries}
                />
                <TagList
                  label="Allowed Equipment"
                  values={policy.allowed_equipment_types}
                />
              </div>
            </article>
          ))}
        </div>
      </div>
    </main>
  );
}

function Info({
  label,
  value,
}: {
  label: string;
  value: string | number | null;
}) {
  return (
    <div className="rounded-2xl bg-slate-50 p-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </p>
      <p className="mt-1 font-bold text-slate-900">{value ?? "—"}</p>
    </div>
  );
}

function TagList({
  label,
  values,
}: {
  label: string;
  values: string[] | null;
}) {
  return (
    <div>
      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </p>

      {!values || values.length === 0 ? (
        <p className="text-sm text-slate-400">None specified</p>
      ) : (
        <div className="flex flex-wrap gap-2">
          {values.slice(0, 8).map((value) => (
            <span
              key={value}
              className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-700"
            >
              {value}
            </span>
          ))}

          {values.length > 8 && (
            <span className="rounded-full bg-slate-200 px-3 py-1 text-xs font-medium text-slate-600">
              +{values.length - 8} more
            </span>
          )}
        </div>
      )}
    </div>
  );
}