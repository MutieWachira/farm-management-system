"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";

import { getAccessToken } from "@/src/lib/auth_storage";
import { getFarm, updateFarm } from "@/src/lib/farm-api";
import type { Farm } from "@/src/types/farm";

type SettingsForm = {
  name: string;
  location: string;
  area_hectares: string;
  description: string;
};

function toSettingsForm(farm: Farm): SettingsForm {
  return {
    name: farm.name,
    location: farm.location,
    area_hectares:
      farm.area_hectares === null ? "" : String(farm.area_hectares),
    description: farm.description ?? "",
  };
}

export default function FarmSettingsPage() {
  const { farmId } = useParams<{ farmId: string }>();
  const router = useRouter();
  const [farm, setFarm] = useState<Farm | null>(null);
  const [form, setForm] = useState<SettingsForm>({
    name: "",
    location: "",
    area_hectares: "",
    description: "",
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    let active = true;

    async function loadFarm() {
      const token = getAccessToken();
      if (!token) {
        const next = `/user/farms/${farmId}/settings`;
        router.replace(`/login?next=${encodeURIComponent(next)}`);
        return;
      }

      try {
        const result = await getFarm(farmId);
        if (active) {
          setFarm(result);
          setForm(toSettingsForm(result));
        }
      } catch (loadError) {
        if (active) {
          setError(
            loadError instanceof Error
              ? loadError.message
              : "Unable to load farm settings.",
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    void loadFarm();
    return () => {
      active = false;
    };
  }, [farmId, router]);

  function updateField(field: keyof SettingsForm, value: string) {
    setForm((current) => ({ ...current, [field]: value }));
    setError("");
    setSuccess("");
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSuccess("");

    const area = form.area_hectares.trim()
      ? Number(form.area_hectares)
      : null;
    if (
      area !== null &&
      (!Number.isFinite(area) || area <= 0 || area > 1_000_000)
    ) {
      setError("Enter a farm area greater than 0 and no more than 1,000,000 hectares.");
      return;
    }
    if (!form.name.trim() || !form.location.trim()) {
      setError("Farm name and location are required.");
      return;
    }

    setSaving(true);
    try {
      const updatedFarm = await updateFarm(farmId, {
        name: form.name.trim(),
        location: form.location.trim(),
        area_hectares: area,
        description: form.description.trim() || null,
      });
      setFarm(updatedFarm);
      setForm(toSettingsForm(updatedFarm));
      setSuccess("Farm settings saved.");
    } catch (saveError) {
      setError(
        saveError instanceof Error
          ? saveError.message
          : "Unable to save farm settings.",
      );
    } finally {
      setSaving(false);
    }
  }

  function resetForm() {
    if (farm) setForm(toSettingsForm(farm));
    setError("");
    setSuccess("");
  }

  if (loading) {
    return (
      <main className="min-h-screen bg-slate-50 p-4 sm:p-6">
        <div className="mx-auto max-w-7xl">
          <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <p className="text-sm text-slate-500" role="status">
              Loading farm settings...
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
                    ⚙️
                  </div>
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">
                      Farm configuration
                    </p>
                    <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
                      Farm settings
                    </h1>
                    <p className="mt-2 text-sm text-slate-500">
                      Update the profile details for{" "}
                      {farm?.name ?? "this farm"}.
                    </p>
                  </div>
                </div>
              </div>
              <Link
                href={`/user/farms/${farmId}/members`}
                className="inline-flex items-center justify-center rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
              >
                Manage members
              </Link>
            </div>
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
        {success && (
          <div
            className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800"
            role="status"
          >
            {success}
          </div>
        )}

        <div className="grid gap-6 xl:grid-cols-[minmax(0,2fr)_minmax(280px,1fr)]">
          <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
            <div className="border-b border-slate-200 px-6 py-5">
              <h2 className="text-lg font-semibold text-slate-900">
                Farm profile
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                These details appear throughout your farm workspace.
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5 p-6">
              <div className="grid gap-5 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="farm-name"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    Farm name
                  </label>
                  <input
                    id="farm-name"
                    required
                    minLength={2}
                    maxLength={150}
                    value={form.name}
                    onChange={(event) =>
                      updateField("name", event.target.value)
                    }
                    className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-emerald-500 focus:bg-white focus:ring-2 focus:ring-emerald-100"
                  />
                </div>

                <div>
                  <label
                    htmlFor="farm-location"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    Location
                  </label>
                  <input
                    id="farm-location"
                    required
                    minLength={2}
                    maxLength={255}
                    value={form.location}
                    onChange={(event) =>
                      updateField("location", event.target.value)
                    }
                    className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-emerald-500 focus:bg-white focus:ring-2 focus:ring-emerald-100"
                  />
                </div>

                <div>
                  <label
                    htmlFor="farm-area"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    Area (hectares)
                  </label>
                  <input
                    id="farm-area"
                    type="number"
                    min="0"
                    max="1000000"
                    step="any"
                    value={form.area_hectares}
                    onChange={(event) =>
                      updateField("area_hectares", event.target.value)
                    }
                    className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-emerald-500 focus:bg-white focus:ring-2 focus:ring-emerald-100"
                  />
                  <p className="mt-1.5 text-xs text-slate-500">
                    Leave blank if the area is unknown.
                  </p>
                </div>

                <div className="sm:col-span-2">
                  <label
                    htmlFor="farm-description"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    Description
                  </label>
                  <textarea
                    id="farm-description"
                    rows={4}
                    maxLength={2000}
                    value={form.description}
                    onChange={(event) =>
                      updateField("description", event.target.value)
                    }
                    className="w-full resize-y rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-emerald-500 focus:bg-white focus:ring-2 focus:ring-emerald-100"
                  />
                </div>
              </div>

              <div className="flex flex-wrap justify-end gap-3 border-t border-slate-100 pt-5">
                <button
                  type="button"
                  onClick={resetForm}
                  disabled={saving}
                  className="rounded-xl border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
                >
                  Reset changes
                </button>
                <button
                  type="submit"
                  disabled={saving || !farm}
                  className="rounded-xl bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {saving ? "Saving..." : "Save settings"}
                </button>
              </div>
            </form>
          </section>

          <aside className="space-y-6">
            <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-base font-semibold text-slate-900">
                Farm overview
              </h2>
              <dl className="mt-5 space-y-4">
                <div>
                  <dt className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                    Farm name
                  </dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">
                    {farm?.name ?? "—"}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                    Location
                  </dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">
                    {farm?.location ?? "—"}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                    Area
                  </dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">
                    {farm?.area_hectares
                      ? `${farm.area_hectares.toLocaleString()} hectares`
                      : "Not recorded"}
                  </dd>
                </div>
              </dl>
            </section>
            <section className="rounded-2xl border border-emerald-100 bg-emerald-50 p-6">
              <h2 className="text-sm font-semibold text-emerald-950">
                Changes take effect across the farm
              </h2>
              <p className="mt-2 text-sm leading-6 text-emerald-900/80">
                Updating the profile changes the farm details shown to
                everyone who has access. Member roles and invitations are
                managed separately.
              </p>
              <Link
                href={`/user/farms/${farmId}/members`}
                className="mt-4 inline-flex text-sm font-semibold text-emerald-800 hover:text-emerald-950"
              >
                Go to members →
              </Link>
            </section>
          </aside>
        </div>
      </div>
    </main>
  );
}
