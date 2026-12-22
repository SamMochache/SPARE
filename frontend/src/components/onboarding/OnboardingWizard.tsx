import React, { useEffect, useMemo, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { ArrowLeft, ArrowRight, CheckCircle2, CircleHelp, Package, Settings, Store, Truck, Users, Wallet, X } from "lucide-react";
import { useAuth } from "../../contexts/AuthContext";

const OPEN_EVENT = "spare:open-onboarding";
const STORAGE_PREFIX = "spare:onboarding:v1:";

type Step = {
  eyebrow: string;
  title: string;
  description: string;
  detail: string;
  path?: string;
  action?: string;
  icon: React.ElementType;
};

const steps: Step[] = [
  { eyebrow: "WELCOME", title: "Let's set up your spare-parts business", description: "SPARE is ready for your real business data. This short guide helps you configure the workspace before you start selling.", detail: "You can move through the setup in any order, skip it and return later from Help & tour. Nothing is pre-filled with demo business records.", icon: Store },
  { eyebrow: "STEP 1 · BUSINESS", title: "Create your shop branch", description: "Add your shop location first. Branches help organise stock, staff access and reporting.", detail: "Open Branches and add your main shop with its name, code, address and phone number. You can add more locations later.", path: "/branches", action: "Open branch management", icon: Store },
  { eyebrow: "STEP 2 · CATALOGUE", title: "Add your suppliers and parts", description: "Build a catalogue from the products you actually stock and the suppliers you work with.", detail: "Add suppliers, then create products with their SKU, category, buying price, selling price and vehicle compatibility. Avoid importing estimates as real stock.", path: "/suppliers", action: "Open suppliers", icon: Truck },
  { eyebrow: "STEP 3 · STOCK", title: "Record your opening stock", description: "Enter the quantities physically available in your shop so stock reports start from a reliable baseline.", detail: "Use Inventory Management to record opening quantities and review stock balances. Check units and costs before saving.", path: "/inventory", action: "Open inventory", icon: Package },
  { eyebrow: "STEP 4 · TEAM", title: "Set up your staff accounts", description: "Give each staff member an individual account and the minimum access needed for their role.", detail: "Create staff accounts and assign roles and branches. Never share the administrator's login with cashiers or other staff.", path: "/users", action: "Open user management", icon: Users },
  { eyebrow: "STEP 5 · DAILY WORK", title: "You're ready to operate", description: "Your everyday workflow starts at the counter and is supported by sales history and reports.", detail: "Use Point of Sale to record a sale, Customers to manage customer records, Purchases to restock, and Reports to review performance. Payment-provider settlement and tax workflows should be verified before relying on them for compliance.", path: "/pos", action: "Open point of sale", icon: Wallet },
  { eyebrow: "QUICK TOUR", title: "Know where everything lives", description: "A quick orientation to the main areas of SPARE.", detail: "Overview shows business activity; Products stores your catalogue; Inventory tracks quantities and movements; Purchases handles restocking; Sales stores completed transactions; Reports summarise performance; Settings contains your personal profile.", icon: CircleHelp }
];

export function OnboardingWizard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const storageKey = useMemo(() => user ? `${STORAGE_PREFIX}${user.id}` : "", [user]);
  const [step, setStep] = useState(0);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (!user || !(user.is_superuser || user.role === "owner")) return;
    const saved = window.localStorage.getItem(storageKey);
    if (!saved) setOpen(true);
  }, [user, storageKey]);

  useEffect(() => {
    const openWizard = () => { setStep(0); setOpen(true); };
    window.addEventListener(OPEN_EVENT, openWizard);
    return () => window.removeEventListener(OPEN_EVENT, openWizard);
  }, []);

  if (!open || !user || !(user.is_superuser || user.role === "owner")) return null;

  const current = steps[step];
  const Icon = current.icon;
  const dismiss = () => {
    window.localStorage.setItem(storageKey, "dismissed");
    setOpen(false);
  };
  const finish = () => {
    window.localStorage.setItem(storageKey, "completed");
    setOpen(false);
  };
  const goToPage = () => {
    if (current.path) navigate(current.path);
  };

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-950/55 p-3 backdrop-blur-sm sm:p-6" role="dialog" aria-modal="true" aria-labelledby="onboarding-title">
      <section className="w-full max-w-xl overflow-hidden rounded-2xl border border-line bg-white shadow-2xl">
        <div className="flex items-center justify-between border-b border-line px-5 py-4 sm:px-7">
          <div className="flex items-center gap-2 text-sm font-semibold text-ink"><span className="grid h-8 w-8 place-items-center rounded-lg bg-navy text-white"><Icon className="h-4 w-4" /></span>SPARE · Getting started</div>
          <button type="button" onClick={dismiss} aria-label="Close setup guide" className="rounded-lg p-2 text-ink-muted hover:bg-canvas hover:text-ink"><X className="h-4 w-4" /></button>
        </div>
        <div className="px-5 pb-6 pt-6 sm:px-7 sm:pb-7">
          <div className="mb-4 flex items-center justify-between gap-3">
            <p className="text-[11px] font-bold tracking-[0.16em] text-accent">{current.eyebrow}</p>
            <p className="text-xs tabular-nums text-ink-muted">{step + 1} of {steps.length}</p>
          </div>
          <div className="mb-5 flex gap-1.5" aria-label={`Step ${step + 1} of ${steps.length}`}>
            {steps.map((item, index) => <span key={item.title} className={`h-1.5 flex-1 rounded-full ${index <= step ? "bg-accent" : "bg-slate-100"}`} />)}
          </div>
          <h2 id="onboarding-title" className="text-2xl font-semibold tracking-tight text-ink sm:text-[28px]">{current.title}</h2>
          <p className="mt-3 text-sm leading-6 text-ink-muted">{current.description}</p>
          <div className="mt-5 rounded-xl border border-line bg-canvas/70 p-4">
            <div className="flex gap-3">
              <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-accent" />
              <p className="text-sm leading-6 text-ink">{current.detail}</p>
            </div>
          </div>
          {current.path && <button type="button" onClick={goToPage} className="mt-5 inline-flex w-full items-center justify-center rounded-lg border border-line px-4 py-2.5 text-sm font-semibold text-ink transition hover:border-accent hover:bg-canvas sm:w-auto">{current.action}<ArrowRight className="ml-2 h-4 w-4" /></button>}
          <div className="mt-7 flex items-center justify-between gap-3 border-t border-line pt-5">
            <button type="button" onClick={() => setStep((value) => Math.max(0, value - 1))} disabled={step === 0} className="inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-ink-muted hover:bg-canvas disabled:invisible"><ArrowLeft className="h-4 w-4" />Back</button>
            <div className="flex items-center gap-2">
              <button type="button" onClick={dismiss} className="rounded-lg px-3 py-2 text-sm font-medium text-ink-muted hover:bg-canvas">Do this later</button>
              {step === steps.length - 1
                ? <button type="button" onClick={finish} className="rounded-lg bg-navy px-4 py-2.5 text-sm font-semibold text-white hover:bg-navy/90">Finish tour</button>
                : <button type="button" onClick={() => setStep((value) => Math.min(steps.length - 1, value + 1))} className="inline-flex items-center gap-2 rounded-lg bg-navy px-4 py-2.5 text-sm font-semibold text-white hover:bg-navy/90">Next<ArrowRight className="h-4 w-4" /></button>}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}

export function openOnboardingWizard() {
  window.dispatchEvent(new Event(OPEN_EVENT));
}
