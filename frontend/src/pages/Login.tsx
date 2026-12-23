import React, { FormEvent, useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import {
  ArrowRightIcon, BoxesIcon, EyeIcon, EyeOffIcon, LoaderCircleIcon,
  LockKeyholeIcon, ShieldCheckIcon, UserRoundIcon
} from "lucide-react";
import { toast } from "sonner";
import { ApiRequestError } from "../api/client";
import { useAuth } from "../contexts/AuthContext";

export function Login() {
  const { user, loading: authLoading, login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  if (authLoading) return <main className="min-h-screen grid place-items-center bg-slate-50 text-sm text-slate-500"><div className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-white px-5 py-4 shadow-sm"><LoaderCircleIcon className="h-5 w-5 animate-spin text-indigo-600" />Preparing your workspace…</div></main>;
  if (user) return <Navigate to="/" replace />;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(username, password);
      toast.success("Welcome back", { description: "Your workspace is ready." });
      const destination = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname ?? "/";
      navigate(destination, { replace: true });
    } catch (cause) {
      setError(cause instanceof ApiRequestError
        ? (cause.status === 401 ? "Those sign-in details don't match an account. Please try again." : cause.message)
        : "Sign-in failed. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#f4f6fa] p-4 sm:p-6 lg:p-10">
      <div className="mx-auto grid min-h-[min(820px,calc(100vh-5rem))] w-full max-w-6xl overflow-hidden rounded-[28px] bg-white shadow-[0_30px_100px_rgba(15,23,42,0.12)] lg:grid-cols-[1.05fr_0.95fr]">
        <section className="relative hidden overflow-hidden bg-[#101b35] px-10 py-12 text-white lg:flex lg:flex-col lg:justify-between xl:px-14">
          <div className="pointer-events-none absolute -right-28 -top-28 h-96 w-96 rounded-full border border-white/10" />
          <div className="pointer-events-none absolute -right-12 -top-12 h-64 w-64 rounded-full border border-white/10" />
          <div className="pointer-events-none absolute -bottom-40 -left-32 h-[440px] w-[440px] rounded-full bg-indigo-500/15 blur-3xl" />
          <div className="relative z-10 flex items-center gap-3">
            <div className="grid h-12 w-12 place-items-center rounded-2xl border border-white/15 bg-white/10"><BoxesIcon className="h-6 w-6 text-indigo-200" /></div>
            <div><p className="text-xl font-bold tracking-[0.16em]">SPARE</p><p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-slate-400">Parts · People · Performance</p></div>
          </div>
          <div className="relative z-10 max-w-lg py-16">
            <p className="mb-5 inline-flex items-center gap-2 rounded-full border border-indigo-300/20 bg-indigo-300/10 px-3 py-1.5 text-xs font-medium text-indigo-100"><span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />Your operations, connected</p>
            <h1 className="text-4xl font-semibold leading-[1.12] tracking-tight xl:text-5xl">Run your parts business with <span className="text-indigo-300">clarity.</span></h1>
            <p className="mt-6 max-w-md text-base leading-7 text-slate-300">Keep sales, stock, purchasing and branch activity moving together — from the counter to the back office.</p>
            <div className="mt-10 grid grid-cols-2 gap-3">
              <div className="rounded-2xl border border-white/10 bg-white/[0.06] p-4"><BoxesIcon className="mb-3 h-5 w-5 text-indigo-200" /><p className="text-sm font-semibold">Inventory control</p><p className="mt-1 text-xs leading-5 text-slate-400">Know what each branch holds</p></div>
              <div className="rounded-2xl border border-white/10 bg-white/[0.06] p-4"><ShieldCheckIcon className="mb-3 h-5 w-5 text-indigo-200" /><p className="text-sm font-semibold">Accountable operations</p><p className="mt-1 text-xs leading-5 text-slate-400">Actions recorded and traceable</p></div>
            </div>
          </div>
          <p className="relative z-10 text-xs text-slate-500">A smarter workspace for automotive parts retail.</p>
        </section>

        <section className="flex items-center justify-center px-5 py-10 sm:px-10 lg:px-12 xl:px-16">
          <div className="w-full max-w-md">
            <div className="mb-10 flex items-center gap-3 lg:hidden"><div className="grid h-11 w-11 place-items-center rounded-xl bg-[#101b35] text-white"><BoxesIcon className="h-6 w-6" /></div><div><p className="text-lg font-bold tracking-[0.16em] text-slate-900">SPARE</p><p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-slate-400">Parts · People · Performance</p></div></div>
            <div className="mb-8"><p className="mb-3 text-xs font-semibold uppercase tracking-[0.2em] text-indigo-600">Secure workspace access</p><h2 className="text-3xl font-semibold tracking-tight text-slate-950 sm:text-[2.1rem]">Welcome back.</h2><p className="mt-3 text-sm leading-6 text-slate-500">Sign in with the account provided by your shop administrator.</p></div>
            <form onSubmit={handleSubmit} className="space-y-5">
              <div><label htmlFor="username" className="mb-2 block text-sm font-semibold text-slate-700">Username</label><div className="relative"><UserRoundIcon className="pointer-events-none absolute left-4 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-slate-400" /><input id="username" name="username" autoComplete="username" autoCapitalize="none" spellCheck={false} autoFocus required value={username} onChange={(event) => setUsername(event.target.value)} placeholder="Enter your username" className="h-13 w-full rounded-xl border border-slate-200 bg-slate-50/70 pl-11 pr-4 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 hover:border-slate-300 focus:border-indigo-500 focus:bg-white focus:ring-4 focus:ring-indigo-500/10" /></div></div>
              <div><div className="mb-2 flex items-center justify-between"><label htmlFor="password" className="block text-sm font-semibold text-slate-700">Password</label><span className="text-xs text-slate-400">Keep it private</span></div><div className="relative"><LockKeyholeIcon className="pointer-events-none absolute left-4 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-slate-400" /><input id="password" name="password" type={showPassword ? "text" : "password"} autoComplete="current-password" required value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Enter your password" className="h-13 w-full rounded-xl border border-slate-200 bg-slate-50/70 pl-11 pr-12 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 hover:border-slate-300 focus:border-indigo-500 focus:bg-white focus:ring-4 focus:ring-indigo-500/10" /><button type="button" onClick={() => setShowPassword((visible) => !visible)} className="absolute right-3 top-1/2 grid h-9 w-9 -translate-y-1/2 place-items-center rounded-lg text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500" aria-label={showPassword ? "Hide password" : "Show password"}>{showPassword ? <EyeOffIcon className="h-[18px] w-[18px]" /> : <EyeIcon className="h-[18px] w-[18px]" />}</button></div></div>
              {error && <p role="alert" className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm leading-5 text-rose-700">{error}</p>}
              <button type="submit" disabled={submitting} className="group flex h-13 w-full items-center justify-center gap-2 rounded-xl bg-[#17264a] px-4 text-sm font-semibold text-white shadow-lg shadow-indigo-950/10 transition hover:-translate-y-0.5 hover:bg-[#223765] hover:shadow-xl focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-indigo-500/20 disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0">{submitting ? <><LoaderCircleIcon className="h-4 w-4 animate-spin" />Signing you in…</> : <>Sign in to SPARE <ArrowRightIcon className="h-4 w-4 transition-transform group-hover:translate-x-1" /></>}</button>
            </form>
            <div className="mt-8 flex items-start gap-3 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3.5"><ShieldCheckIcon className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" /><p className="text-xs leading-5 text-slate-500">Your access is protected. Accounts and permissions are managed by an authorised shop administrator. If you cannot sign in, contact your administrator.</p></div>
            <p className="mt-8 text-center text-[11px] text-slate-400">SPARE · Automotive parts operations</p>
          </div>
        </section>
      </div>
    </main>
  );
}
