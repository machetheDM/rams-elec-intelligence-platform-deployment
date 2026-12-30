"use client";

/**
 * Headless state and validation for the public enquiry form.
 *
 * Zero markup, by the frontend convention in CLAUDE.md: the form can be
 * redesigned without touching any of the rules below, and the rules can be
 * corrected without touching the design.
 *
 * The validation here mirrors the contract in the Manager app repository
 * (`docs/integration/website.md`). It exists to save the visitor a round
 * trip, NOT to be the gate — the server validates independently and its 400
 * messages are shown verbatim beside the fields. Client-side validation that
 * is treated as authoritative is how a form ends up accepting something the
 * API will reject.
 */

import { useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore } from "react";

import {
  type EnquiryDraft,
  type EnquiryResult,
  type PreferredContact,
  type ServiceType,
  PREFERRED_CONTACTS,
  SERVICE_TYPES,
  newIdempotencyKey,
  submitEnquiry,
} from "@/lib/api/enquiries";
import { answer as permission, forget, keep, kept, subscribe } from "@/lib/remember";
import { townInAddress } from "@/lib/site";

const EMPTY_DRAFT: EnquiryDraft = {
  name: "",
  phone: "",
  email: "",
  area: "",
  serviceType: "",
  message: "",
  preferredContact: "",
  consent: false,
  leaveBlank: "",
};

/** Field-level messages, keyed by the contract's field names. */
export type FieldErrors = Partial<Record<keyof EnquiryDraft, string>>;

export const MESSAGE_MIN = 10;
export const MESSAGE_MAX = 2000;

/** Digits only — the contract counts digits, not characters. */
function digitCount(value: string): number {
  return (value.match(/\d/g) ?? []).length;
}

/**
 * One plain address. Deliberately loose: the server is the authority, and an
 * over-strict client regex rejects valid addresses (long TLDs, plus-tags,
 * apostrophes) that the API would have accepted.
 */
function looksLikeEmail(value: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

export function validateDraft(draft: EnquiryDraft): FieldErrors {
  const errors: FieldErrors = {};

  const name = draft.name.trim();
  if (name.length < 2) errors.name = "Please give us your name.";
  else if (name.length > 100) errors.name = "That name is too long for our system.";

  const digits = digitCount(draft.phone);
  if (digits === 0) errors.phone = "We need a number to call you on.";
  else if (digits < 9 || digits > 15)
    errors.phone = "That does not look like a complete phone number.";

  const email = draft.email.trim();
  if (email) {
    if (email.length > 254) errors.email = "That email address is too long.";
    else if (!looksLikeEmail(email)) errors.email = "Check that email address.";
  }

  const area = draft.area.trim();
  if (area.length < 2) errors.area = "Which suburb or town are you in?";
  else if (area.length > 100) errors.area = "That is too long — the suburb or town is enough.";

  if (!draft.serviceType) errors.serviceType = "Choose the kind of work you need.";
  else if (!SERVICE_TYPES.includes(draft.serviceType as ServiceType))
    errors.serviceType = "Choose the kind of work you need.";

  const message = draft.message.trim();
  if (message.length < MESSAGE_MIN)
    errors.message = `Tell us a little more — at least ${MESSAGE_MIN} characters.`;
  else if (message.length > MESSAGE_MAX)
    errors.message = `Please keep this under ${MESSAGE_MAX} characters.`;

  // The contract: preferredContact "email" needs email filled in.
  if (draft.preferredContact === "email" && !email)
    errors.email = "Add an email address, or choose another way for us to reply.";

  if (!draft.consent) errors.consent = "We need your permission before we can reply.";

  return errors;
}

/** /inquire?service=hvac or /inquire#town=Tzaneen: where the visitor came from, already filled in. */
const FROM_SERVICE_PAGE = new Map<string, ServiceType>([
  ["refrigeration", "refrigeration"],
  ["electrical", "electrical"],
  ["hvac", "hvac"],
  ["emergency", "emergency"],
  // The contract has no choice of its own for these two.
  ["backup-power", "other"],
  ["kitchen-equipment", "other"],
]);

/** Kept on the device only if the visitor accepted that. Never the permission, never the honeypot. */
type SavedDraft = Omit<EnquiryDraft, "consent" | "leaveBlank">;
const toSave = ({ name, phone, email, area, serviceType, message, preferredContact }: EnquiryDraft): SavedDraft => ({
  name,
  phone,
  email,
  area,
  serviceType,
  message,
  preferredContact,
});
const isEmpty = (saved: SavedDraft) => !Object.values(saved).some((value) => value.trim());
const text = (value: unknown) => (typeof value === "string" ? value.slice(0, MESSAGE_MAX) : "");

/** What a visitor typed before this script was there. The rest of the form needs the script. */
export type OnPage = Record<Exclude<keyof SavedDraft, "preferredContact"> | "leaveBlank", string> & { consent: boolean };

export interface UseEnquiryForm {
  draft: EnquiryDraft;
  /** The day a kept draft was typed, when one has been put back. */
  restored: Date | null;
  /** Empty the form and delete the kept draft. */
  startOver: () => void;
  setField: <K extends keyof EnquiryDraft>(field: K, value: EnquiryDraft[K]) => void;
  /** Client-side messages, plus any the server returned, per field. */
  errors: FieldErrors;
  /** Errors the server reported against fields this form does not render. */
  unmappedErrors: string[];
  submitting: boolean;
  result: EnquiryResult | null;
  /** True once a submit has been attempted — gate error display on this. */
  submitted: boolean;
  submit: () => Promise<void>;
  /** Clear the outcome and start a fresh enquiry with a fresh key. */
  reset: () => void;
  setTurnstileToken: (token: string) => void;
  messageLength: number;
  /** False until this script runs. The form must not be sent before that. */
  awake: boolean;
  /** To be called once, with what stands in the form on the page at that moment. */
  wake: (onPage: OnPage) => void;
}

export function useEnquiryForm(): UseEnquiryForm {
  const [draft, setDraft] = useState<EnquiryDraft>(EMPTY_DRAFT);
  const [serverErrors, setServerErrors] = useState<Record<string, string[]>>({});
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [result, setResult] = useState<EnquiryResult | null>(null);
  const [turnstileToken, setTurnstileToken] = useState("");
  const [restored, setRestored] = useState<Date | null>(null);

  /** The visitor changed something here. What only came back from the device does not count. */
  const touched = useRef(false);

  /**
   * Fills the form in, once, when this script arrives: the exported page cannot know the
   * address or the device.
   *
   * The page is a ready-made file, so on a slow line people have typed by then. That is on the
   * page but not in `draft`, and the next drawing would wipe it: so the form hands it over, and
   * it wins over what was kept.
   */
  const [awake, setAwake] = useState(false);
  const wake = useCallback((onPage: OnPage) => {
    const town = townInAddress();
    const service = FROM_SERVICE_PAGE.get(new URLSearchParams(window.location.search).get("service") ?? "");
    const saved = kept<Partial<SavedDraft>>("enquiry");
    if (saved) setRestored(new Date(saved.at));
    const old = saved?.value;
    const ours: EnquiryDraft = {
      ...EMPTY_DRAFT,
      name: text(old?.name),
      phone: text(old?.phone),
      email: text(old?.email),
      message: text(old?.message),
      preferredContact: PREFERRED_CONTACTS.find((c) => c === old?.preferredContact) ?? "",
      area: town ?? (text(old?.area) || text(kept("town")?.value)),
      serviceType: service ?? SERVICE_TYPES.find((s) => s === old?.serviceType) ?? "",
    };
    const next: EnquiryDraft = {
      ...ours,
      name: text(onPage.name) || ours.name,
      phone: text(onPage.phone) || ours.phone,
      email: text(onPage.email) || ours.email,
      area: text(onPage.area) || ours.area,
      message: text(onPage.message) || ours.message,
      serviceType: SERVICE_TYPES.find((s) => s === onPage.serviceType) ?? ours.serviceType,
      consent: onPage.consent,
      leaveBlank: onPage.leaveBlank,
    };
    // Somebody who comes back to the page finds the text put back by the browser itself. If we have it
    // already it is not new, and keeping it again would start its 30 days again.
    touched.current = JSON.stringify(toSave(next)) !== JSON.stringify(toSave(ours));
    setDraft(next);
    setAwake(true);
  }, []);

  // Kept half a second after the last letter, not on every one, and also when the yes comes later.
  // Somebody who leaves the page sooner would lose what they typed since their last pause: so then at once.
  const said = useSyncExternalStore(subscribe, permission, () => null);
  const unsaved = useRef<SavedDraft | null>(null);
  const save = useCallback(() => {
    const latest = unsaved.current;
    unsaved.current = null;
    if (!latest) return;
    if (isEmpty(latest)) forget("enquiry");
    else keep("enquiry", latest);
  }, []);
  useEffect(() => {
    unsaved.current = touched.current && said === "yes" ? toSave(draft) : null;
    const timer = setTimeout(save, 500);
    return () => clearTimeout(timer);
  }, [draft, said, save]);
  useEffect(() => {
    // Both: switching to another app gives only the first, leaving the page on an older iPhone only the second.
    document.addEventListener("visibilitychange", save);
    window.addEventListener("pagehide", save);
    return () => {
      document.removeEventListener("visibilitychange", save);
      window.removeEventListener("pagehide", save);
      save();
    };
  }, [save]);

  /**
   * One key per opened form, reused on every retry — that is what makes a
   * double-tap or a retry after a timeout safe. Generated in an effect
   * rather than in useState's initialiser because crypto.randomUUID() is not
   * available during server rendering, and calling it there would make the
   * first client render disagree with the HTML and break hydration.
   */
  const idempotencyKey = useRef<string>("");
  useEffect(() => {
    if (!idempotencyKey.current) idempotencyKey.current = newIdempotencyKey();
  }, []);

  const setField = useCallback(
    <K extends keyof EnquiryDraft>(field: K, value: EnquiryDraft[K]) => {
      touched.current = true;
      setDraft((prev) => ({ ...prev, [field]: value }));
      // A field the visitor is actively correcting should stop showing the
      // server's complaint about its previous value.
      setServerErrors((prev) => {
        if (!(field in prev)) return prev;
        const next = { ...prev };
        delete next[field as string];
        return next;
      });
    },
    [],
  );

  const clientErrors = useMemo(() => validateDraft(draft), [draft]);

  const errors = useMemo<FieldErrors>(() => {
    const merged: FieldErrors = { ...clientErrors };
    // The server is the authority, so its message wins where both complain.
    for (const [field, messages] of Object.entries(serverErrors)) {
      if (field in EMPTY_DRAFT && messages.length) {
        merged[field as keyof EnquiryDraft] = messages[0];
      }
    }
    return merged;
  }, [clientErrors, serverErrors]);

  const unmappedErrors = useMemo(() => {
    const out: string[] = [];
    for (const [field, messages] of Object.entries(serverErrors)) {
      if (!(field in EMPTY_DRAFT)) out.push(...messages);
    }
    return out;
  }, [serverErrors]);

  const startOver = useCallback(() => {
    touched.current = false;
    forget("enquiry");
    setRestored(null);
    setDraft(EMPTY_DRAFT);
    setSubmitted(false);
  }, []);

  const reset = useCallback(() => {
    touched.current = false;
    setRestored(null);
    setDraft(EMPTY_DRAFT);
    setServerErrors({});
    setResult(null);
    setSubmitted(false);
    setTurnstileToken("");
    // A new enquiry must not be deduplicated against the previous one.
    idempotencyKey.current = newIdempotencyKey();
  }, []);

  const submit = useCallback(async () => {
    setSubmitted(true);
    setServerErrors({});

    // A bot that filled the honeypot still gets submitted, deliberately: the
    // server answers 201 with a null reference and stores nothing. Blocking
    // it here instead would tell the bot which field gave it away.
    if (!draft.leaveBlank.trim() && Object.keys(validateDraft(draft)).length > 0) {
      setResult(null);
      return;
    }

    if (!idempotencyKey.current) idempotencyKey.current = newIdempotencyKey();

    setSubmitting(true);
    const outcome = await submitEnquiry(draft, idempotencyKey.current, turnstileToken);
    setSubmitting(false);
    setResult(outcome);

    if (outcome.kind === "invalid") {
      setServerErrors(outcome.errors);
      return;
    }

    if (outcome.kind === "sent" || outcome.kind === "discarded") {
      // POPIA: the site keeps no copy of the visitor's details once it has an
      // answer. Their details live in the Manager app from here on.
      touched.current = false;
      forget("enquiry");
      setDraft(EMPTY_DRAFT);
      setTurnstileToken("");
    }
  }, [draft, turnstileToken]);

  return {
    draft,
    restored,
    startOver,
    setField,
    errors,
    unmappedErrors,
    submitting,
    result,
    submitted,
    submit,
    reset,
    setTurnstileToken,
    messageLength: draft.message.trim().length,
    awake,
    wake,
  };
}

export const PREFERRED_CONTACT_LABELS: Record<PreferredContact, string> = {
  phone: "Phone call",
  whatsapp: "WhatsApp",
  email: "Email",
};

export const SERVICE_TYPE_LABELS: Record<ServiceType, string> = {
  refrigeration: "Refrigeration",
  cold_room: "Cold room",
  electrical: "Electrical installation or CoC",
  hvac: "HVAC / air conditioning",
  emergency: "Emergency call-out",
  other: "Something else",
};
