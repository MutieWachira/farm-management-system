"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import {
  beginTotpSetup,
  changePassword,
  disableTotp,
  enableTotp,
  getCurrentUser,
  updateCurrentUser,
} from "@/src/lib/auth-api";
import { clearTokens, getAccessToken } from "@/src/lib/auth_storage";
import type { TotpSetupResponse, User } from "@/src/types/auth";
import { QRCodeSVG } from "qrcode.react";

type ProfileForm = {
  first_name: string;
  last_name: string;
};

type PasswordForm = {
  current_password: string;
  new_password: string;
  confirm_password: string;
};

const inputClassName =
  "w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-emerald-500 focus:bg-white focus:ring-2 focus:ring-emerald-100";

export default function AccountSettingsPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<ProfileForm>({
    first_name: "",
    last_name: "",
  });
  const [password, setPassword] = useState<PasswordForm>({
    current_password: "",
    new_password: "",
    confirm_password: "",
  });
  const [loading, setLoading] = useState(true);
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPassword, setSavingPassword] = useState(false);
  const [totpSetup, setTotpSetup] = useState<TotpSetupResponse | null>(null);
  const [totpPassword, setTotpPassword] = useState("");
  const [totpCode, setTotpCode] = useState("");
  const [totpActionLoading, setTotpActionLoading] = useState(false);
  const [error, setError] = useState("");
  const [profileSaved, setProfileSaved] = useState(false);

  function updateProfileField(field: keyof ProfileForm, value: string) {
    setProfile((current) => ({ ...current, [field]: value }));
    setProfileSaved(false);
    setError("");
  }

  function updatePasswordField(field: keyof PasswordForm, value: string) {
    setPassword((current) => ({ ...current, [field]: value }));
    setError("");
  }

  useEffect(() => {
    let active = true;

    async function loadProfile() {
      const accessToken = getAccessToken();
      if (!accessToken) {
        const next = "/user/settings";
        router.replace(`/login?next=${encodeURIComponent(next)}`);
        return;
      }

      try {
        const currentUser = await getCurrentUser(accessToken);
        if (active) {
          setUser(currentUser);
          setProfile({
            first_name: currentUser.first_name,
            last_name: currentUser.last_name,
          });
        }
      } catch (loadError) {
        if (active) {
          setError(
            loadError instanceof Error
              ? loadError.message
              : "Unable to load your account settings.",
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void loadProfile();
    return () => {
      active = false;
    };
  }, [router]);

  async function handleProfileSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setProfileSaved(false);

    const firstName = profile.first_name.trim();
    const lastName = profile.last_name.trim();
    if (!firstName || !lastName) {
      setError("First and last name are required.");
      return;
    }

    const accessToken = getAccessToken();
    if (!accessToken) {
      router.replace(
        `/login?next=${encodeURIComponent("/user/settings")}`,
      );
      return;
    }

    setSavingProfile(true);
    try {
      const updatedUser = await updateCurrentUser(accessToken, {
        first_name: firstName,
        last_name: lastName,
      });
      setUser(updatedUser);
      setProfile({
        first_name: updatedUser.first_name,
        last_name: updatedUser.last_name,
      });
      setProfileSaved(true);
    } catch (saveError) {
      setError(
        saveError instanceof Error
          ? saveError.message
          : "Unable to save your profile.",
      );
    } finally {
      setSavingProfile(false);
    }
  }

  async function handleTotpSetup(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    const accessToken = getAccessToken();
    if (!accessToken) {
      router.replace(`/login?next=${encodeURIComponent("/user/settings")}`);
      return;
    }

    setTotpActionLoading(true);
    try {
      const setup = await beginTotpSetup(accessToken, totpPassword);
      setTotpSetup(setup);
      setTotpPassword("");
    } catch (setupError) {
      setError(
        setupError instanceof Error
          ? setupError.message
          : "Unable to start authenticator setup.",
      );
    } finally {
      setTotpActionLoading(false);
    }
  }

  async function handleTotpEnable(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    const accessToken = getAccessToken();
    if (!accessToken) {
      router.replace(`/login?next=${encodeURIComponent("/user/settings")}`);
      return;
    }

    setTotpActionLoading(true);
    try {
      await enableTotp(accessToken, totpCode);
      setUser((current) =>
        current ? { ...current, totp_enabled: true } : current,
      );
      clearTokens();
      router.replace("/login?twoFactorEnabled=1");
    } catch (enableError) {
      setError(
        enableError instanceof Error
          ? enableError.message
          : "Unable to enable two-factor authentication.",
      );
    } finally {
      setTotpActionLoading(false);
    }
  }

  async function handleTotpDisable(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    const accessToken = getAccessToken();
    if (!accessToken) {
      router.replace(`/login?next=${encodeURIComponent("/user/settings")}`);
      return;
    }

    setTotpActionLoading(true);
    try {
      await disableTotp(accessToken, {
        current_password: totpPassword,
        code: totpCode,
      });
      setUser((current) =>
        current ? { ...current, totp_enabled: false } : current,
      );
      clearTokens();
      router.replace("/login?twoFactorDisabled=1");
    } catch (disableError) {
      setError(
        disableError instanceof Error
          ? disableError.message
          : "Unable to disable two-factor authentication.",
      );
    } finally {
      setTotpActionLoading(false);
    }
  }

  async function handlePasswordSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    if (password.new_password !== password.confirm_password) {
      setError("The new password and confirmation do not match.");
      return;
    }
    if (password.current_password === password.new_password) {
      setError("Choose a new password that is different from your current one.");
      return;
    }

    const accessToken = getAccessToken();
    if (!accessToken) {
      router.replace(
        `/login?next=${encodeURIComponent("/user/settings")}`,
      );
      return;
    }

    setSavingPassword(true);
    try {
      await changePassword(accessToken, {
        current_password: password.current_password,
        new_password: password.new_password,
      });
      setPassword({
        current_password: "",
        new_password: "",
        confirm_password: "",
      });
      clearTokens();
      router.replace("/login?passwordChanged=1");
    } catch (changeError) {
      setError(
        changeError instanceof Error
          ? changeError.message
          : "Unable to change your password.",
      );
    } finally {
      setSavingPassword(false);
    }
  }

  if (loading) {
    return (
      <main
        aria-busy="true"
        className="flex min-h-dvh items-center justify-center bg-[#f6f8f5] px-6"
      >
        <p className="text-sm text-slate-500" role="status">
          Loading your account settings...
        </p>
      </main>
    );
  }

  return (
    <div className="min-h-dvh bg-[#f6f8f5] text-slate-900">
      <header className="border-b border-slate-200/80 bg-white/90">
        <div className="mx-auto flex h-[72px] max-w-7xl items-center justify-between px-4 sm:px-7 lg:px-10">
          <Link
            href="/user/dashboard"
            className="flex items-center gap-2.5"
          >
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-700 text-white">
              <svg
                aria-hidden="true"
                className="h-5 w-5"
                fill="none"
                stroke="currentColor"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="1.7"
                viewBox="0 0 24 24"
              >
                <path d="M20 4c-8 0-14 3-14 10a6 6 0 0 0 6 6c7 0 10-7 8-16Z" />
                <path d="M4 21c2-5 6-9 12-12" />
              </svg>
            </span>
            <span className="text-base font-semibold tracking-tight">
              AgriCore
            </span>
          </Link>
          <Link
            href="/user/dashboard"
            className="rounded-xl px-3.5 py-2.5 text-sm font-semibold text-slate-600 transition hover:bg-slate-100 hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-600"
          >
            Back to dashboard
          </Link>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl px-4 pb-12 pt-7 sm:px-7 sm:pt-9 lg:px-10 lg:pt-10">
        <div className="mb-7">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-emerald-700">
            Account
          </p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-900">
            Profile &amp; settings
          </h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
            Manage the personal details and sign-in security for your AgriCore
            account.
          </p>
        </div>

        {error && (
          <p
            className="mb-6 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
            role="alert"
          >
            {error}
          </p>
        )}

        {!user ? (
          <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <p className="text-sm text-slate-600">
              Your account details are unavailable. Please try signing in
              again.
            </p>
            <Link
              href="/login?next=%2Fuser%2Fsettings"
              className="mt-4 inline-flex rounded-xl bg-emerald-700 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-800"
            >
              Sign in
            </Link>
          </section>
        ) : (
          <div className="grid gap-6 xl:grid-cols-[minmax(0,1.4fr)_minmax(320px,0.8fr)]">
            <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
              <div className="border-b border-slate-200 px-6 py-5">
                <h2 className="text-lg font-semibold text-slate-900">
                  Two-factor authentication
                </h2>
                <p className="mt-1 text-sm leading-6 text-slate-500">
                  {user.totp_enabled
                    ? "Your account requires an authenticator code when you sign in."
                    : "Add a time-based code from Google Authenticator or another compatible app."}
                </p>
              </div>

              {user.totp_enabled ? (
                <form
                  onSubmit={handleTotpDisable}
                  className="space-y-4 p-6"
                >
                  <p className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
                    Authenticator verification is enabled.
                  </p>
                  <div>
                    <label
                      htmlFor="totp-disable-password"
                      className="mb-1.5 block text-sm font-medium text-slate-700"
                    >
                      Current password
                    </label>
                    <input
                      id="totp-disable-password"
                      type="password"
                      autoComplete="current-password"
                      required
                      maxLength={128}
                      value={totpPassword}
                      onChange={(event) => setTotpPassword(event.target.value)}
                      className={inputClassName}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="totp-disable-code"
                      className="mb-1.5 block text-sm font-medium text-slate-700"
                    >
                      Authenticator code
                    </label>
                    <input
                      id="totp-disable-code"
                      type="text"
                      inputMode="numeric"
                      autoComplete="one-time-code"
                      pattern="[0-9]{6}"
                      maxLength={6}
                      required
                      value={totpCode}
                      onChange={(event) =>
                        setTotpCode(event.target.value.replace(/\D/g, "").slice(0, 6))
                      }
                      className={inputClassName}
                    />
                  </div>
                  <button
                    type="submit"
                    disabled={totpActionLoading}
                    className="w-full rounded-xl border border-red-300 px-4 py-2.5 text-sm font-semibold text-red-700 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {totpActionLoading ? "Disabling..." : "Disable two-factor authentication"}
                  </button>
                </form>
              ) : totpSetup ? (
                <form onSubmit={handleTotpEnable} className="space-y-4 p-6">
                  <p className="text-sm leading-6 text-slate-600">
                    Scan this QR code with Google Authenticator or another
                    authenticator app, then enter the six-digit code it shows.
                  </p>
                  <div className="flex justify-center rounded-xl bg-white p-3">
                    <QRCodeSVG
                      value={totpSetup.provisioning_uri}
                      size={192}
                      level="M"
                      marginSize={2}
                      aria-label="Authenticator setup QR code"
                    />
                  </div>
                  <p className="break-all rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-600">
                    Manual setup key:{" "}
                    <span className="font-mono font-semibold text-slate-900">
                      {totpSetup.secret}
                    </span>
                  </p>
                  <div>
                    <label
                      htmlFor="totp-enable-code"
                      className="mb-1.5 block text-sm font-medium text-slate-700"
                    >
                      Authenticator code
                    </label>
                    <input
                      id="totp-enable-code"
                      type="text"
                      inputMode="numeric"
                      autoComplete="one-time-code"
                      pattern="[0-9]{6}"
                      maxLength={6}
                      required
                      value={totpCode}
                      onChange={(event) =>
                        setTotpCode(event.target.value.replace(/\D/g, "").slice(0, 6))
                      }
                      className={inputClassName}
                    />
                  </div>
                  <button
                    type="submit"
                    disabled={totpActionLoading}
                    className="w-full rounded-xl bg-emerald-700 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {totpActionLoading ? "Verifying..." : "Verify and enable"}
                  </button>
                </form>
              ) : (
                <form onSubmit={handleTotpSetup} className="space-y-4 p-6">
                  <div>
                    <label
                      htmlFor="totp-setup-password"
                      className="mb-1.5 block text-sm font-medium text-slate-700"
                    >
                      Confirm current password
                    </label>
                    <input
                      id="totp-setup-password"
                      type="password"
                      autoComplete="current-password"
                      required
                      maxLength={128}
                      value={totpPassword}
                      onChange={(event) => setTotpPassword(event.target.value)}
                      className={inputClassName}
                    />
                  </div>
                  <button
                    type="submit"
                    disabled={totpActionLoading}
                    className="w-full rounded-xl bg-emerald-700 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {totpActionLoading ? "Preparing..." : "Set up authenticator"}
                  </button>
                </form>
              )}
            </section>

            <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
              <div className="border-b border-slate-200 px-6 py-5 sm:px-7">
                <div className="flex items-center gap-4">
                  <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-emerald-100 text-lg font-semibold text-emerald-800">
                    {user.first_name.charAt(0).toUpperCase()}
                    {user.last_name.charAt(0).toUpperCase()}
                  </span>
                  <div>
                    <h2 className="text-lg font-semibold text-slate-900">
                      Personal information
                    </h2>
                    <p className="mt-1 text-sm text-slate-500">
                      Keep your account profile up to date.
                    </p>
                  </div>
                </div>
              </div>

              <form onSubmit={handleProfileSubmit} className="space-y-5 p-6 sm:p-7">
                <div className="grid gap-5 sm:grid-cols-2">
                  <div>
                    <label
                      htmlFor="first-name"
                      className="mb-1.5 block text-sm font-medium text-slate-700"
                    >
                      First name
                    </label>
                    <input
                      id="first-name"
                      autoComplete="given-name"
                      required
                      minLength={1}
                      maxLength={100}
                      value={profile.first_name}
                      onChange={(event) =>
                        updateProfileField("first_name", event.target.value)
                      }
                      className={inputClassName}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="last-name"
                      className="mb-1.5 block text-sm font-medium text-slate-700"
                    >
                      Last name
                    </label>
                    <input
                      id="last-name"
                      autoComplete="family-name"
                      required
                      minLength={1}
                      maxLength={100}
                      value={profile.last_name}
                      onChange={(event) =>
                        updateProfileField("last_name", event.target.value)
                      }
                      className={inputClassName}
                    />
                  </div>
                  <div className="sm:col-span-2">
                    <label
                      htmlFor="account-email"
                      className="mb-1.5 block text-sm font-medium text-slate-700"
                    >
                      Email address
                    </label>
                    <input
                      id="account-email"
                      type="email"
                      autoComplete="email"
                      readOnly
                      value={user.email}
                      className={`${inputClassName} cursor-not-allowed text-slate-500`}
                    />
                    <p className="mt-1.5 text-xs leading-5 text-slate-500">
                      Email changes are unavailable until account verification
                      is supported.
                    </p>
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-5">
                  <p className="text-sm text-emerald-700" role="status">
                    {profileSaved ? "Profile saved." : ""}
                  </p>
                  <button
                    type="submit"
                    disabled={savingProfile}
                    className="rounded-xl bg-emerald-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-emerald-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-600 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {savingProfile ? "Saving..." : "Save profile"}
                  </button>
                </div>
              </form>
            </section>

            <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
              <div className="border-b border-slate-200 px-6 py-5">
                <h2 className="text-lg font-semibold text-slate-900">
                  Sign-in security
                </h2>
                <p className="mt-1 text-sm text-slate-500">
                  Choose a strong password you do not use elsewhere.
                </p>
              </div>

              <form onSubmit={handlePasswordSubmit} className="space-y-4 p-6">
                <div>
                  <label
                    htmlFor="current-password"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    Current password
                  </label>
                  <input
                    id="current-password"
                    type="password"
                    autoComplete="current-password"
                    required
                    maxLength={128}
                    value={password.current_password}
                    onChange={(event) =>
                      updatePasswordField(
                        "current_password",
                        event.target.value,
                      )
                    }
                    className={inputClassName}
                  />
                </div>
                <div>
                  <label
                    htmlFor="new-password"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    New password
                  </label>
                  <input
                    id="new-password"
                    type="password"
                    autoComplete="new-password"
                    required
                    minLength={8}
                    maxLength={128}
                    value={password.new_password}
                    onChange={(event) =>
                      updatePasswordField("new_password", event.target.value)
                    }
                    className={inputClassName}
                  />
                  <p className="mt-1.5 text-xs text-slate-500">
                    Use at least 8 characters.
                  </p>
                </div>
                <div>
                  <label
                    htmlFor="confirm-password"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    Confirm new password
                  </label>
                  <input
                    id="confirm-password"
                    type="password"
                    autoComplete="new-password"
                    required
                    minLength={8}
                    maxLength={128}
                    value={password.confirm_password}
                    onChange={(event) =>
                      updatePasswordField(
                        "confirm_password",
                        event.target.value,
                      )
                    }
                    className={inputClassName}
                  />
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs leading-5 text-amber-900">
                  This signs out this browser and revokes refresh sessions.
                  Other devices may remain signed in until their access tokens
                  expire.
                </div>
                <button
                  type="submit"
                  disabled={savingPassword}
                  className="w-full rounded-xl border border-emerald-700 px-4 py-2.5 text-sm font-semibold text-emerald-800 transition hover:bg-emerald-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-600 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {savingPassword ? "Updating..." : "Change password"}
                </button>
              </form>
            </section>
          </div>
        )}
      </main>
    </div>
  );
}
