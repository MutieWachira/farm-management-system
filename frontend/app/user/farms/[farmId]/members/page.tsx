"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";

import { getCurrentUser } from "@/src/lib/auth-api";
import { getAccessToken } from "@/src/lib/auth_storage";
import {
  createFarmInvitation,
  getFarmInvitations,
  getFarmMembers,
  removeFarmMember,
  revokeFarmInvitation,
  updateFarmMember,
} from "@/src/lib/farm-member-api";
import type { User } from "@/src/types/auth";
import type {
  FarmInvitation,
  FarmMember,
  FarmRole,
} from "@/src/types/farm-member";

const ASSIGNABLE_ROLES: Exclude<FarmRole, "owner">[] = [
  "admin",
  "manager",
  "worker",
  "viewer",
];

function isFarmManager(role: FarmRole | undefined): boolean {
  return role === "owner" || role === "admin" || role === "manager";
}

function formatRole(role: FarmRole): string {
  return role.charAt(0).toUpperCase() + role.slice(1);
}

export default function FarmMembersPage() {
  const { farmId } = useParams<{ farmId: string }>();
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [members, setMembers] = useState<FarmMember[]>([]);
  const [invitations, setInvitations] = useState<FarmInvitation[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [email, setEmail] = useState("");
  const [inviteRole, setInviteRole] =
    useState<Exclude<FarmRole, "owner">>("viewer");
  const [inviteLink, setInviteLink] = useState("");
  const [inviteLinkId, setInviteLinkId] = useState<string | null>(null);
  const [editingMemberId, setEditingMemberId] = useState<string | null>(null);
  const [editingRole, setEditingRole] =
    useState<Exclude<FarmRole, "owner">>("worker");

  const currentMembership = members.find(
    (member) => member.user_id === user?.id,
  );
  const canManage = isFarmManager(currentMembership?.role);
  const isOwner = currentMembership?.role === "owner";

  useEffect(() => {
    let active = true;

    async function load() {
      setLoading(true);
      setError("");

      const token = getAccessToken();
      if (!token) {
        const next = `/user/farms/${farmId}/members`;
        router.replace(`/login?next=${encodeURIComponent(next)}`);
        return;
      }

      try {
        const [currentUser, farmMembers] = await Promise.all([
          getCurrentUser(token),
          getFarmMembers(farmId),
        ]);
        if (!active) return;

        setUser(currentUser);
        setMembers(farmMembers);
        const myRole = farmMembers.find(
          (member) => member.user_id === currentUser.id,
        )?.role;
        if (isFarmManager(myRole)) {
          setInvitations(await getFarmInvitations(farmId));
        } else {
          setInvitations([]);
        }
      } catch (loadError) {
        if (active) {
          setError(
            loadError instanceof Error
              ? loadError.message
              : "Unable to load farm members.",
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    void load();
    return () => {
      active = false;
    };
  }, [farmId, router]);

  async function refreshMembers() {
    const updatedMembers = await getFarmMembers(farmId);
    setMembers(updatedMembers);
    if (isFarmManager(
      updatedMembers.find((member) => member.user_id === user?.id)?.role,
    )) {
      setInvitations(await getFarmInvitations(farmId));
    }
  }

  async function handleInvite(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError("");

    try {
      const invitation = await createFarmInvitation(farmId, {
        email,
        role: inviteRole,
      });
      setInviteLink(
        `${window.location.origin}/user/farms/${farmId}/invitations/accept#${invitation.invitation_token}`,
      );
      setInviteLinkId(invitation.id);
      setEmail("");
      await refreshMembers();
    } catch (inviteError) {
      setError(
        inviteError instanceof Error
          ? inviteError.message
          : "Unable to create the invitation.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function handleRoleSave(member: FarmMember) {
    setSubmitting(true);
    setError("");
    try {
      await updateFarmMember(farmId, member.user_id, {
        role: editingRole,
      });
      setEditingMemberId(null);
      await refreshMembers();
    } catch (updateError) {
      setError(
        updateError instanceof Error
          ? updateError.message
          : "Unable to update the member role.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function handleRemove(member: FarmMember) {
    if (!window.confirm(`Remove ${member.email} from this farm?`)) return;
    setSubmitting(true);
    setError("");
    try {
      await removeFarmMember(farmId, member.user_id);
      await refreshMembers();
    } catch (removeError) {
      setError(
        removeError instanceof Error
          ? removeError.message
          : "Unable to remove the member.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function handleRevoke(invitation: FarmInvitation) {
    if (!window.confirm(`Revoke the invitation for ${invitation.email}?`)) {
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      await revokeFarmInvitation(farmId, invitation.id);
      setInvitations((current) =>
        current.filter((entry) => entry.id !== invitation.id),
      );
      if (inviteLinkId === invitation.id) {
        setInviteLink("");
        setInviteLinkId(null);
      }
    } catch (revokeError) {
      setError(
        revokeError instanceof Error
          ? revokeError.message
          : "Unable to revoke the invitation.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function copyInvitationLink() {
    try {
      await navigator.clipboard.writeText(inviteLink);
    } catch (copyError) {
      setError(
        copyError instanceof Error
          ? `Unable to copy the link: ${copyError.message}`
          : "Unable to copy the invitation link.",
      );
    }
  }

  if (loading) {
    return (
      <main className="min-h-screen bg-slate-50 p-4 sm:p-6">
        <div className="mx-auto max-w-7xl">
          <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <p className="text-sm text-slate-500" role="status">
              Loading farm members...
            </p>
          </section>
        </div>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-50 p-4 sm:p-6">
      <div className="mx-auto max-w-7xl space-y-6">
        <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="p-6 sm:p-8">
            <div className="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
              <div>
                <Link
                  href={`/user/farms/${farmId}`}
                  className="inline-flex items-center text-sm font-medium text-slate-500 transition hover:text-slate-900"
                >
                  ← Back to farm
                </Link>
                <div className="mt-5 flex items-start gap-4">
                  <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-green-100 text-2xl">
                    ♙
                  </div>
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">
                      Farm access
                    </p>
                    <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
                      Farm members
                    </h1>
                    <p className="mt-2 text-sm text-slate-500">
                      Manage people, roles, and invitations for this farm.
                    </p>
                  </div>
                </div>
              </div>
              {isOwner && (
                <Link
                  href={`/user/farms/${farmId}/settings`}
                  className="inline-flex items-center justify-center rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
                >
                  Farm settings
                </Link>
              )}
            </div>
          </div>
        </section>

        <section
          aria-label="Farm access summary"
          className="grid gap-4 sm:grid-cols-3"
        >
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-slate-500">Members</p>
            <p className="mt-2 text-3xl font-bold text-slate-950">
              {members.length}
            </p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-slate-500">
              Pending invitations
            </p>
            <p className="mt-2 text-3xl font-bold text-emerald-600">
              {canManage ? invitations.length : "—"}
            </p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-slate-500">Your role</p>
            <p className="mt-2 text-xl font-bold text-slate-950">
              {currentMembership
                ? formatRole(currentMembership.role)
                : "—"}
            </p>
          </div>
        </section>

      {error && (
        <div
          className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
          role="alert"
        >
          {error}
        </div>
      )}

      {canManage && (
        <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 px-6 py-5">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="flex items-start gap-3">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-emerald-100 text-lg text-emerald-700">
                  +
                </div>
                <div>
                  <h2 className="text-lg font-semibold text-slate-900">
                    Invite a member
                  </h2>
                  <p className="mt-1 max-w-2xl text-sm text-slate-500">
                    Invitees must use the matching email address. Links expire
                    after 7 days and can only be used once.
                  </p>
                </div>
              </div>
              <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
                Owner or manager
              </span>
            </div>
          </div>
          <div className="p-6">
          <form
            className="mt-5 grid gap-3 sm:grid-cols-[minmax(0,1fr)_180px_auto]"
            onSubmit={handleInvite}
          >
            <label className="sr-only" htmlFor="invite-email">
              Member email
            </label>
            <input
              id="invite-email"
              type="email"
              required
              maxLength={255}
              autoComplete="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="name@example.com"
              className="rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-emerald-500 focus:bg-white focus:ring-2 focus:ring-emerald-100"
            />
            <label className="sr-only" htmlFor="invite-role">
              Member role
            </label>
            <select
              id="invite-role"
              value={inviteRole}
              onChange={(event) =>
                setInviteRole(
                  event.target.value as Exclude<FarmRole, "owner">,
                )
              }
              className="rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-100"
            >
              {ASSIGNABLE_ROLES.map((role) => (
                <option key={role} value={role}>
                  {formatRole(role)}
                </option>
              ))}
            </select>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {submitting ? "Creating..." : "Create invite"}
            </button>
          </form>

          {inviteLink && (
            <div className="mt-5 rounded-xl border border-emerald-200 bg-emerald-50 p-4">
              <p className="text-sm font-semibold text-emerald-950">
                Invitation link
              </p>
              <p className="mt-1 text-xs text-emerald-900">
                Copy and share this link securely. It will not be shown again
                after you leave this page.
              </p>
              <div className="mt-3 flex flex-wrap gap-2">
                <input
                  aria-label="Invitation link"
                  readOnly
                  value={inviteLink}
                  className="min-w-0 flex-1 rounded-xl border border-emerald-200 bg-white px-3 py-2.5 text-sm text-slate-700"
                />
                <button
                  type="button"
                  onClick={() => void copyInvitationLink()}
                  className="rounded-xl border border-emerald-700 px-4 py-2.5 text-sm font-semibold text-emerald-800 transition hover:bg-emerald-100"
                >
                  Copy link
                </button>
              </div>
            </div>
          )}
          </div>
        </section>
      )}

      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-6 py-4">
          <h2 className="font-semibold text-slate-900">Current members</h2>
        </div>
        {members.length === 0 ? (
          <p className="px-6 py-10 text-center text-sm text-slate-500">
            No members found.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[640px] text-left">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-6 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Member
                  </th>
                  <th className="px-6 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Role
                  </th>
                  {canManage && (
                    <th className="px-6 py-3 text-right text-xs font-semibold uppercase tracking-wide text-slate-500">
                      Actions
                    </th>
                  )}
                </tr>
              </thead>
              <tbody>
                {members.map((member) => (
                  <tr
                    key={member.id}
                    className="border-t border-slate-100"
                  >
                    <td className="px-6 py-4">
                      <p className="font-medium text-slate-900">
                        {member.email}
                        {member.user_id === user?.id && (
                          <span className="ml-2 text-xs text-slate-500">
                            (you)
                          </span>
                        )}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        Joined{" "}
                        {new Date(member.joined_at).toLocaleDateString()}
                      </p>
                    </td>
                    <td className="px-6 py-4">
                      {editingMemberId === member.id ? (
                        <select
                          aria-label={`Role for ${member.email}`}
                          value={editingRole}
                          onChange={(event) =>
                            setEditingRole(
                              event.target.value as Exclude<FarmRole, "owner">,
                            )
                          }
                          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                        >
                          {ASSIGNABLE_ROLES.map((role) => (
                            <option key={role} value={role}>
                              {formatRole(role)}
                            </option>
                          ))}
                        </select>
                      ) : (
                        <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700">
                          {formatRole(member.role)}
                        </span>
                      )}
                    </td>
                    {canManage && (
                      <td className="px-6 py-4">
                        {member.role === "owner" ? (
                          <span className="block text-right text-sm text-slate-400">
                            Owner
                          </span>
                        ) : editingMemberId === member.id ? (
                          <div className="flex justify-end gap-2">
                            <button
                              type="button"
                              disabled={submitting}
                              onClick={() => void handleRoleSave(member)}
                              className="rounded-lg bg-slate-900 px-3 py-2 text-xs font-semibold text-white disabled:opacity-50"
                            >
                              Save
                            </button>
                            <button
                              type="button"
                              onClick={() => setEditingMemberId(null)}
                              className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-semibold text-slate-700"
                            >
                              Cancel
                            </button>
                          </div>
                        ) : (
                          <div className="flex justify-end gap-2">
                            <button
                              type="button"
                              onClick={() => {
                                const role = member.role;
                                if (role === "owner") return;
                                setEditingMemberId(member.id);
                                setEditingRole(role);
                              }}
                              className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-semibold text-slate-700"
                            >
                              Edit role
                            </button>
                            <button
                              type="button"
                              disabled={submitting}
                              onClick={() => void handleRemove(member)}
                              className="rounded-lg border border-red-200 px-3 py-2 text-xs font-semibold text-red-700 hover:bg-red-50 disabled:opacity-50"
                            >
                              Remove
                            </button>
                          </div>
                        )}
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {canManage && (
        <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 px-6 py-4">
            <h2 className="font-semibold text-slate-900">
              Pending invitations
            </h2>
          </div>
          {invitations.length === 0 ? (
            <p className="px-6 py-8 text-sm text-slate-500">
              There are no pending invitations.
            </p>
          ) : (
            <ul className="divide-y divide-slate-100">
              {invitations.map((invitation) => (
                <li
                  key={invitation.id}
                  className="flex flex-wrap items-center justify-between gap-3 px-6 py-4"
                >
                  <div>
                    <p className="font-medium text-slate-900">
                      {invitation.email}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {formatRole(invitation.role)} · Expires{" "}
                      {new Date(invitation.expires_at).toLocaleDateString()}
                    </p>
                  </div>
                  <button
                    type="button"
                    disabled={submitting}
                    onClick={() => void handleRevoke(invitation)}
                    className="rounded-lg border border-red-200 px-3 py-2 text-xs font-semibold text-red-700 hover:bg-red-50 disabled:opacity-50"
                  >
                    Revoke
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
      </div>
    </main>
  );
}
