"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";

import { acceptFarmInvitation } from "@/src/lib/farm-member-api";
import { clearTokens, getAccessToken } from "@/src/lib/auth_storage";

export default function AcceptFarmInvitationPage() {
  const { farmId } = useParams<{ farmId: string }>();
  const router = useRouter();
  const [message, setMessage] = useState("Checking your invitation...");
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    const token = window.location.hash.slice(1);

    async function acceptInvitation() {
      if (!/^[A-Za-z0-9_-]{32,128}$/.test(token)) {
        setMessage("");
        setError("This invitation link is missing a valid token.");
        return;
      }

      if (!getAccessToken()) {
        const next = `/user/farms/${farmId}/invitations/accept#${token}`;
        router.replace(`/login?next=${encodeURIComponent(next)}`);
        return;
      }

      try {
        await acceptFarmInvitation(farmId, token);
        if (active) {
          setMessage("Invitation accepted. Opening your farm...");
          router.replace(`/user/farms/${farmId}`);
        }
      } catch (acceptError) {
        if (active) {
          setError(
            acceptError instanceof Error
              ? acceptError.message
              : "Unable to accept this invitation.",
          );
          setMessage("");
        }
      }
    }

    void acceptInvitation();
    return () => {
      active = false;
    };
  }, [farmId, router]);

  return (
    <main className="mx-auto flex min-h-[60vh] w-full max-w-xl flex-col justify-center px-6 py-10">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
        <h1 className="text-2xl font-semibold text-slate-900">
          Farm invitation
        </h1>
        {message && (
          <p className="mt-3 text-sm text-slate-600" role="status">
            {message}
          </p>
        )}
        {error && (
          <>
            <p className="mt-3 text-sm text-red-700" role="alert">
              {error}
            </p>
            <div className="mt-6 flex flex-wrap justify-center gap-3">
              <button
                type="button"
                onClick={() => {
                  clearTokens();
                  const token = window.location.hash.slice(1);
                  const next =
                    `/user/farms/${farmId}/invitations/accept#${token}`;
                  router.replace(`/login?next=${encodeURIComponent(next)}`);
                }}
                className="rounded-lg bg-green-700 px-4 py-2.5 text-sm font-semibold text-white hover:bg-green-800"
              >
                Sign in with another account
              </button>
              <Link
                href="/user/dashboard"
                className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              >
                Go to dashboard
              </Link>
            </div>
          </>
        )}
      </div>
    </main>
  );
}
