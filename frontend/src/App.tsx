import { useState } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import { api } from "./api/client";
import LendersPage from "./pages/Lenders";

type ApplicationPayload = {
  business_name: string;
  industry: string;
  state: string;
  years_in_business: number;
  annual_revenue: number;
  fico_score: number;
  has_bankruptcy: boolean;
  has_tax_lien: boolean;
  paynet_score: number | null;
  trade_lines: number;
  requested_amount: number;
  term_months: number;
  equipment_type: string;
  equipment_year: number;
  equipment_condition: string;
};

type MatchResult = {
  id: number;
  lender_name: string;
  program_name: string;
  eligible: boolean;
  fit_score: number;
  reasons: string[];
  criteria_results: {
    criterion: string;
    passed: boolean;
    required: string;
    actual: string | number | null;
    reason: string;
  }[];
};

const defaultForm: ApplicationPayload = {
  business_name: "ABC Construction LLC",
  industry: "construction",
  state: "FL",
  years_in_business: 4,
  annual_revenue: 500000,
  fico_score: 710,
  has_bankruptcy: false,
  has_tax_lien: false,
  paynet_score: 680,
  trade_lines: 5,
  requested_amount: 75000,
  term_months: 48,
  equipment_type: "construction_equipment",
  equipment_year: 2021,
  equipment_condition: "used",
};

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-[#F6F8FB]">
        <nav className="sticky top-0 z-20 border-b border-slate-200/70 bg-white/80 backdrop-blur">
          <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
            <div>
              <p className="text-sm font-bold text-slate-900">
                Lender Matching Platform
              </p>
              <p className="text-xs text-slate-500">
                Policy-driven underwriting engine
              </p>
            </div>

            <div className="flex gap-2 rounded-full bg-slate-100 p-1">
              <Link
                to="/"
                className="rounded-full px-4 py-2 text-sm font-medium text-slate-700 hover:bg-white hover:shadow-sm"
              >
                Underwriting
              </Link>
              <Link
                to="/lenders"
                className="rounded-full px-4 py-2 text-sm font-medium text-slate-700 hover:bg-white hover:shadow-sm"
              >
                Lender Policies
              </Link>
            </div>
          </div>
        </nav>

        <Routes>
          <Route path="/" element={<UnderwritingPage />} />
          <Route path="/lenders" element={<LendersPage />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

function UnderwritingPage() {
  const [form, setForm] = useState<ApplicationPayload>(defaultForm);
  const [results, setResults] = useState<MatchResult[]>([]);
  const [loading, setLoading] = useState(false);

  const updateField = (
    field: keyof ApplicationPayload,
    value: string | number | boolean | null
  ) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const submitApplication = async () => {
    try {
      setLoading(true);

      const appResponse = await api.post("/applications", form);
      const applicationId = appResponse.data.id;

      const underwritingResponse = await api.post(
        `/underwriting/run/${applicationId}`
      );

      setResults(underwritingResponse.data);
    } catch (error) {
      console.error(error);
      alert("Something went wrong. Check backend and CORS.");
    } finally {
      setLoading(false);
    }
  };

  const matched = results.filter((result) => result.eligible);
  const unmatched = results.filter((result) => !result.eligible);
  const bestMatch = matched[0];

  return (
    <main className="px-6 py-8">
      <div className="mx-auto max-w-7xl">
        <section className="mb-8 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
          <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
            <div>
              <span className="rounded-full bg-blue-50 px-3 py-1 text-sm font-semibold text-blue-700">
                Underwriting Workspace
              </span>
              <h1 className="mt-4 text-4xl font-bold tracking-tight text-slate-950">
                Match loan applications with the best lender programs.
              </h1>
              <p className="mt-3 max-w-3xl text-slate-600">
                Submit borrower, credit, and equipment information to evaluate
                eligibility against normalized lender policies.
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <Metric label="Matched" value={matched.length} tone="green" />
              <Metric label="Unmatched" value={unmatched.length} tone="red" />
            </div>
          </div>
        </section>

        {bestMatch && (
          <section className="mb-6 rounded-3xl border border-blue-200 bg-gradient-to-br from-blue-50 to-white p-6 shadow-sm">
            <p className="text-sm font-semibold text-blue-700">Best Match</p>
            <h2 className="mt-1 text-2xl font-bold text-slate-950">
              {bestMatch.lender_name}
            </h2>
            <p className="text-slate-600">{bestMatch.program_name}</p>
            <div className="mt-4 h-3 overflow-hidden rounded-full bg-blue-100">
              <div
                className="h-full rounded-full bg-blue-600"
                style={{ width: `${bestMatch.fit_score}%` }}
              />
            </div>
            <p className="mt-2 text-sm font-medium text-blue-700">
              Fit Score: {bestMatch.fit_score}
            </p>
          </section>
        )}

        <section className="grid gap-6 lg:grid-cols-[430px_1fr]">
          <ApplicationForm
            form={form}
            updateField={updateField}
            submitApplication={submitApplication}
            loading={loading}
          />

          <div className="space-y-6">
            <ResultsSection title="Matched Lenders" results={matched} />
            <ResultsSection title="Unmatched Lenders" results={unmatched} />
          </div>
        </section>
      </div>
    </main>
  );
}

function ApplicationForm({
  form,
  updateField,
  submitApplication,
  loading,
}: {
  form: ApplicationPayload;
  updateField: (
    field: keyof ApplicationPayload,
    value: string | number | boolean | null
  ) => void;
  submitApplication: () => void;
  loading: boolean;
}) {
  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-6">
        <h2 className="text-xl font-bold text-slate-950">Loan Application</h2>
        <p className="mt-1 text-sm text-slate-500">
          Borrower, guarantor, business credit, and equipment details.
        </p>
      </div>

      <div className="space-y-6">
        <FormGroup title="Business">
          <Input label="Business Name" value={form.business_name} onChange={(v) => updateField("business_name", v)} />
          <Input label="Industry" value={form.industry} onChange={(v) => updateField("industry", v)} />
          <Input label="State" value={form.state} onChange={(v) => updateField("state", v.toUpperCase())} />
          <NumberInput label="Years in Business" value={form.years_in_business} onChange={(v) => updateField("years_in_business", v)} />
          <NumberInput label="Annual Revenue" value={form.annual_revenue} onChange={(v) => updateField("annual_revenue", v)} />
        </FormGroup>

        <FormGroup title="Credit">
          <NumberInput label="FICO Score" value={form.fico_score} onChange={(v) => updateField("fico_score", v)} />
          <NumberInput label="PayNet Score" value={form.paynet_score ?? 0} onChange={(v) => updateField("paynet_score", v)} />
          <NumberInput label="Trade Lines" value={form.trade_lines} onChange={(v) => updateField("trade_lines", v)} />
        </FormGroup>

        <FormGroup title="Loan Request">
          <NumberInput label="Requested Amount" value={form.requested_amount} onChange={(v) => updateField("requested_amount", v)} />
          <NumberInput label="Term Months" value={form.term_months} onChange={(v) => updateField("term_months", v)} />
          <Input label="Equipment Type" value={form.equipment_type} onChange={(v) => updateField("equipment_type", v)} />
          <NumberInput label="Equipment Year" value={form.equipment_year} onChange={(v) => updateField("equipment_year", v)} />
          <Input label="Equipment Condition" value={form.equipment_condition} onChange={(v) => updateField("equipment_condition", v)} />
        </FormGroup>

        <button
          onClick={submitApplication}
          disabled={loading}
          className="w-full rounded-2xl bg-slate-950 px-4 py-3 font-semibold text-white shadow-sm transition hover:bg-slate-800 disabled:opacity-60"
        >
          {loading ? "Running underwriting..." : "Run Underwriting"}
        </button>
      </div>
    </div>
  );
}

function FormGroup({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section>
      <h3 className="mb-3 text-sm font-bold uppercase tracking-wide text-slate-500">
        {title}
      </h3>
      <div className="grid gap-3">{children}</div>
    </section>
  );
}

function Input({
  label,
  value,
  onChange,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
}) {
  return (
    <label className="block">
      <span className="text-sm font-medium text-slate-700">{label}</span>
      <input
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="mt-1 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm outline-none transition focus:border-blue-500 focus:bg-white focus:ring-4 focus:ring-blue-100"
      />
    </label>
  );
}

function NumberInput({
  label,
  value,
  onChange,
}: {
  label: string;
  value: number;
  onChange: (value: number) => void;
}) {
  return (
    <label className="block">
      <span className="text-sm font-medium text-slate-700">{label}</span>
      <input
        type="number"
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
        className="mt-1 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm outline-none transition focus:border-blue-500 focus:bg-white focus:ring-4 focus:ring-blue-100"
      />
    </label>
  );
}

function Metric({
  label,
  value,
  tone,
}: {
  label: string;
  value: number;
  tone: "green" | "red";
}) {
  const classes =
    tone === "green"
      ? "border-green-200 bg-green-50 text-green-800"
      : "border-red-200 bg-red-50 text-red-800";

  return (
    <div className={`min-w-32 rounded-2xl border p-4 ${classes}`}>
      <p className="text-xs font-semibold uppercase tracking-wide">{label}</p>
      <p className="mt-1 text-3xl font-bold">{value}</p>
    </div>
  );
}

function ResultsSection({
  title,
  results,
}: {
  title: string;
  results: MatchResult[];
}) {
  return (
    <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
      <h2 className="text-xl font-bold text-slate-950">{title}</h2>

      {results.length === 0 ? (
        <div className="mt-5 rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-8 text-center text-sm text-slate-500">
          No results yet.
        </div>
      ) : (
        <div className="mt-5 space-y-4">
          {results.map((result) => (
            <ResultCard key={result.id} result={result} />
          ))}
        </div>
      )}
    </section>
  );
}

function ResultCard({ result }: { result: MatchResult }) {
  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="font-bold text-slate-950">{result.lender_name}</h3>
          <p className="text-sm text-slate-500">{result.program_name}</p>
        </div>

        <div className="text-right">
          <span
            className={`rounded-full px-3 py-1 text-xs font-bold ${
              result.eligible
                ? "bg-green-100 text-green-700"
                : "bg-red-100 text-red-700"
            }`}
          >
            {result.eligible ? "Eligible" : "Not Eligible"}
          </span>
          <p className="mt-2 text-sm font-semibold text-slate-700">
            Fit Score: {result.fit_score}
          </p>
        </div>
      </div>

      <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-100">
        <div
          className={`h-full rounded-full ${
            result.eligible ? "bg-green-500" : "bg-red-500"
          }`}
          style={{ width: `${result.fit_score}%` }}
        />
      </div>

      <ul className="mt-4 space-y-2 text-sm text-slate-600">
        {result.reasons.map((reason, index) => (
          <li key={index} className="rounded-xl bg-slate-50 px-3 py-2">
            {reason}
          </li>
        ))}
      </ul>

      <details className="mt-4">
        <summary className="cursor-pointer text-sm font-semibold text-blue-600">
          View criteria details
        </summary>

        <div className="mt-3 space-y-2">
          {result.criteria_results.map((item, index) => (
            <div
              key={index}
              className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm"
            >
              <p className="font-semibold text-slate-800">
                {item.passed ? "✅" : "❌"} {item.criterion}
              </p>
              <p className="text-slate-600">Required: {String(item.required)}</p>
              <p className="text-slate-600">Actual: {String(item.actual)}</p>
              <p className="text-slate-600">{item.reason}</p>
            </div>
          ))}
        </div>
      </details>
    </article>
  );
}

export default App;