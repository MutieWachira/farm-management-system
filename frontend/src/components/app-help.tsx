"use client";

import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";
import Link from "next/link";
import packageJson from "../../package.json";

type Modal = "tour" | "whats-new" | null;

const TOUR_KEY = "agricore:first-run-tour:v1";
const WHATS_NEW_KEY = "agricore:whats-new";

type ReleaseNotes = {
  version: string;
  released_at: string;
  sections: {
    category: string;
    notes: string[];
  }[];
};

const TOUR_STEPS = [
  {
    title: "Welcome to AgriCore",
    description:
      "Keep farm operations, team access, inventory, and finances together in one workspace.",
  },
  {
    title: "Set up your farm",
    description:
      "Start with a farm profile, then add fields, crops, livestock, and activity records as you go.",
  },
  {
    title: "Bring in your team",
    description:
      "Farm owners and managers can invite people with secure links. Invitees must use the matching email address.",
  },
  {
    title: "Track resources and money",
    description:
      "Record inventory receipts, activities, and expenses to keep your farm records connected.",
  },
];

function isReleaseNotes(value: unknown): value is ReleaseNotes {
  if (typeof value !== "object" || value === null) return false;

  const candidate = value as {
    version?: unknown;
    released_at?: unknown;
    sections?: unknown;
  };
  return (
    typeof candidate.version === "string" &&
    typeof candidate.released_at === "string" &&
    Array.isArray(candidate.sections) &&
    candidate.sections.every(
      (section) =>
        typeof section === "object" &&
        section !== null &&
        "category" in section &&
        typeof section.category === "string" &&
        "notes" in section &&
        Array.isArray(section.notes) &&
        section.notes.every((note: unknown) => typeof note === "string"),
    )
  );
}

async function fetchReleaseNotes(): Promise<ReleaseNotes> {
  const response = await fetch(
    `/release-notes.json?v=${encodeURIComponent(packageJson.version)}`,
    { cache: "no-store" },
  );
  if (!response.ok) {
    throw new Error(
      `Release notes could not be loaded (HTTP ${response.status}).`,
    );
  }

  const payload: unknown = await response.json();
  if (!isReleaseNotes(payload) || payload.version !== packageJson.version) {
    throw new Error(
      `Release notes for version ${packageJson.version} are not available yet.`,
    );
  }
  return payload;
}

function getErrorMessage(error: unknown): string {
  return error instanceof Error
    ? error.message
    : "Release notes could not be loaded.";
}

function formatReleaseNote(category: string, note: string): string {
  const prefix = `${category} `;
  const withoutCategory = note
    .toLowerCase()
    .startsWith(prefix.toLowerCase())
    ? note.slice(prefix.length).trimStart()
    : note;
  return withoutCategory
    ? withoutCategory[0].toUpperCase() + withoutCategory.slice(1)
    : note;
}

function formatReleaseDate(value: string): string {
  const date = new Date(`${value}T00:00:00`);
  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleDateString(undefined, {
        day: "numeric",
        month: "short",
        year: "numeric",
      });
}

function getUserIdFromToken(token: string): string | null {
  try {
    const payload = token.split(".")[1];
    if (!payload) return null;
    const normalized = payload.replace(/-/g, "+").replace(/_/g, "/");
    const padded = normalized.padEnd(
      Math.ceil(normalized.length / 4) * 4,
      "=",
    );
    const decoded: unknown = JSON.parse(window.atob(padded));
    if (
      typeof decoded === "object" &&
      decoded !== null &&
      "sub" in decoded &&
      typeof decoded.sub === "string"
    ) {
      return decoded.sub;
    }
  } catch {
    return null;
  }
  return null;
}

function readStorage(key: string): string | null {
  try {
    return window.localStorage.getItem(key);
  } catch {
    return null;
  }
}

function writeStorage(key: string, value: string): void {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    // The feature remains usable for this page session when storage is disabled.
  }
}

export default function AppHelp() {
  const [userId, setUserId] = useState<string | null>(null);
  const [modal, setModal] = useState<Modal>(null);
  const [step, setStep] = useState(0);
  const [whatsNewUnread, setWhatsNewUnread] = useState(false);
  const [releaseNotes, setReleaseNotes] = useState<ReleaseNotes | null>(null);
  const [releaseNotesLoading, setReleaseNotesLoading] = useState(true);
  const [releaseNotesError, setReleaseNotesError] = useState("");
  const closeButtonRef = useRef<HTMLButtonElement>(null);

  const closeWhatsNew = useCallback(() => {
    if (userId && releaseNotes?.version === packageJson.version) {
      writeStorage(`${WHATS_NEW_KEY}:${userId}`, packageJson.version);
      setWhatsNewUnread(false);
    }
    setModal(null);
  }, [releaseNotes, userId]);

  const finishTour = useCallback(() => {
    if (userId) {
      writeStorage(`${TOUR_KEY}:${userId}`, "completed");
      if (
        readStorage(`${WHATS_NEW_KEY}:${userId}`) !== packageJson.version
      ) {
        setModal("whats-new");
        return;
      }
    }
    setModal(null);
  }, [userId]);

  useEffect(() => {
    let active = true;
    fetchReleaseNotes()
      .then((payload) => {
        if (active) setReleaseNotes(payload);
      })
      .catch((error: unknown) => {
        if (!active) return;
        console.error("Failed to load release notes:", error);
        setReleaseNotesError(getErrorMessage(error));
      })
      .finally(() => {
        if (active) setReleaseNotesLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    function syncAuthentication() {
      const token = window.sessionStorage.getItem("access_token");
      const nextUserId = token ? getUserIdFromToken(token) : null;
      setUserId(nextUserId);

      if (!nextUserId) {
        setModal(null);
        setWhatsNewUnread(false);
        return;
      }

      const userTourKey = `${TOUR_KEY}:${nextUserId}`;
      const releaseKey = `${WHATS_NEW_KEY}:${nextUserId}`;
      const tourIsNew = readStorage(userTourKey) !== "completed";
      const releaseIsNew = readStorage(releaseKey) !== packageJson.version;
      if (tourIsNew) {
        setStep(0);
        setModal("tour");
      } else if (releaseIsNew) {
        setModal("whats-new");
      } else {
        setModal(null);
      }
      setWhatsNewUnread(releaseIsNew);
    }

    window.addEventListener("auth-change", syncAuthentication);
    syncAuthentication();
    return () => window.removeEventListener("auth-change", syncAuthentication);
  }, []);

  useEffect(() => {
    if (!modal) return;
    closeButtonRef.current?.focus();
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        if (modal === "tour") {
          finishTour();
        } else {
          closeWhatsNew();
        }
      }
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [closeWhatsNew, finishTour, modal]);

  function openWhatsNew() {
    setModal("whats-new");
  }

  async function retryReleaseNotes() {
    setReleaseNotesLoading(true);
    setReleaseNotesError("");
    try {
      setReleaseNotes(await fetchReleaseNotes());
    } catch (error) {
      console.error("Failed to load release notes:", error);
      setReleaseNotesError(getErrorMessage(error));
    } finally {
      setReleaseNotesLoading(false);
    }
  }

  if (!userId) return null;

  return (
    <>
      <button
        type="button"
        onClick={openWhatsNew}
        aria-label={
          whatsNewUnread
            ? "Help and updates, new updates available"
            : "Help and updates"
        }
        className="fixed bottom-5 right-5 z-40 rounded-full bg-slate-900 px-4 py-3 text-sm font-semibold text-white shadow-lg transition hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2"
      >
        Help &amp; updates
        {whatsNewUnread && (
          <span
            aria-hidden="true"
            className="ml-2 inline-block h-2 w-2 rounded-full bg-lime-400"
          />
        )}
      </button>

      {modal && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) {
              if (modal === "tour") finishTour();
              else closeWhatsNew();
            }
          }}
        >
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="app-help-title"
            className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl"
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-green-700">
                  {modal === "tour" ? "Getting started" : "Product updates"}
                </p>
                <h2
                  id="app-help-title"
                  className="mt-1 text-2xl font-semibold text-slate-900"
                >
                  {modal === "tour" ? TOUR_STEPS[step].title : "What's new"}
                </h2>
              </div>
              <button
                ref={closeButtonRef}
                type="button"
                onClick={() => {
                  if (modal === "tour") finishTour();
                  else closeWhatsNew();
                }}
                aria-label="Close dialog"
                className="rounded-lg px-2 py-1 text-xl leading-none text-slate-500 hover:bg-slate-100 hover:text-slate-900"
              >
                ×
              </button>
            </div>

            {modal === "tour" ? (
              <>
                <p className="mt-4 leading-7 text-slate-600">
                  {TOUR_STEPS[step].description}
                </p>
                <div className="mt-5 h-1.5 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-full rounded-full bg-green-600 transition-all"
                    style={{
                      width: `${((step + 1) / TOUR_STEPS.length) * 100}%`,
                    }}
                  />
                </div>
                <p className="mt-2 text-xs text-slate-500">
                  Step {step + 1} of {TOUR_STEPS.length}
                </p>
                <div className="mt-6 flex items-center justify-between gap-3">
                  <button
                    type="button"
                    onClick={() => setStep((current) => Math.max(0, current - 1))}
                    disabled={step === 0}
                    className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 disabled:opacity-40"
                  >
                    Back
                  </button>
                  <Link
                    href="/user/farms"
                    onClick={finishTour}
                    className="text-sm font-semibold text-green-700 hover:text-green-800"
                  >
                    Browse farms
                  </Link>
                  {step === TOUR_STEPS.length - 1 ? (
                    <button
                      type="button"
                      onClick={finishTour}
                      className="rounded-lg bg-green-700 px-4 py-2 text-sm font-semibold text-white hover:bg-green-800"
                    >
                      Finish
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={() => setStep((current) => current + 1)}
                      className="rounded-lg bg-green-700 px-4 py-2 text-sm font-semibold text-white hover:bg-green-800"
                    >
                      Next
                    </button>
                  )}
                </div>
              </>
            ) : (
              <>
                <p className="mt-3 text-sm text-slate-600">
                  {releaseNotes
                    ? `Version ${releaseNotes.version} · Released ${formatReleaseDate(releaseNotes.released_at)}`
                    : `Release ${packageJson.version}`}
                </p>
                <div className="mt-5 max-h-[50vh] space-y-5 overflow-y-auto pr-2">
                  {releaseNotesLoading && (
                    <p className="text-sm text-slate-500" role="status">
                      Loading release notes...
                    </p>
                  )}
                  {releaseNotesError && (
                    <div className="rounded-lg border border-amber-200 bg-amber-50 p-4">
                      <p className="text-sm text-amber-900" role="alert">
                        {releaseNotesError}
                      </p>
                      <button
                        type="button"
                        onClick={() => void retryReleaseNotes()}
                        className="mt-3 text-sm font-semibold text-amber-900 underline"
                      >
                        Try again
                      </button>
                    </div>
                  )}
                  {releaseNotes?.sections.map((section) => (
                    <div key={section.category}>
                      <h3 className="text-sm font-semibold text-slate-900">
                        {section.category}
                      </h3>
                      <ul className="mt-2 space-y-3">
                        {section.notes.map((note) => (
                          <li
                            key={note}
                            className="flex gap-3 text-sm text-slate-700"
                          >
                            <span
                              aria-hidden="true"
                              className="mt-1 h-2 w-2 shrink-0 rounded-full bg-green-600"
                            />
                            <span>
                              {formatReleaseNote(section.category, note)}
                            </span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                  {releaseNotes &&
                    releaseNotes.sections.length === 0 &&
                    !releaseNotesError && (
                      <p className="text-sm text-slate-500">
                        No release notes were published for this version.
                      </p>
                    )}
                </div>
                <div className="mt-6 flex justify-between gap-3 border-t border-slate-100 pt-4">
                  <button
                    type="button"
                    onClick={() => {
                      setStep(0);
                      setModal("tour");
                    }}
                    className="text-sm font-semibold text-green-700 hover:text-green-800"
                  >
                    Start the tour
                  </button>
                  <button
                    type="button"
                    onClick={closeWhatsNew}
                    className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-700"
                  >
                    Done
                  </button>
                </div>
              </>
            )}
          </section>
        </div>
      )}
    </>
  );
}
