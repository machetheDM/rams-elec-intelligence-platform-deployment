"use client";

/**
 * Public enquiry form — presentation only.
 *
 * Every rule lives in `useEnquiryForm`, every request in `lib/api/enquiries`.
 * This file decides how it looks and nothing else, per CLAUDE.md's frontend
 * separation, so the redesign can rework it freely.
 *
 * This is NOT `InquiryForm.tsx`. That one calls the triage service through a
 * same-origin Next route to produce an AI estimate, which a static export
 * cannot serve. This one posts straight to the Manager app's public enquiry
 * endpoint and makes no claim about an instant answer.
 *
 * Styling uses the surface classes in globals.css (.surface, .input) and the
 * field variables (text-fg, text-soft, text-danger), so the form is right on a
 * light or a dark section without editing it.
 */

import { useEffect, useRef } from "react";
import Link from "next/link";
import Script from "next/script";

import { FALLBACK_PHONE, TURNSTILE_SITE_KEY } from "@/lib/api/enquiries";
import {
  MESSAGE_MAX,
  PREFERRED_CONTACT_LABELS,
  SERVICE_TYPE_LABELS,
  useEnquiryForm,
} from "@/hooks/useEnquiryForm";

const LABEL = "mb-1.5 block text-body font-semibold text-fg";
const ERROR = "mt-1.5 text-small font-medium text-danger";

/** A dialable href — strip spaces so the phone app gets a clean number. */
const PHONE_HREF = `tel:${FALLBACK_PHONE.replace(/[^+\d]/g, "")}`;

export default function EnquiryForm() {
  const {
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
    messageLength,
    awake,
    wake,
  } = useEnquiryForm();

  const form = useRef<HTMLFormElement>(null);
  useEffect(() => {
    const box = (id: string) => form.current?.querySelector<HTMLInputElement>(`#enq-${id}`);
    const typed = (id: string) => box(id)?.value ?? "";
    wake({
      name: typed("name"),
      phone: typed("phone"),
      email: typed("email"),
      area: typed("area"),
      serviceType: typed("service"),
      message: typed("message"),
      leaveBlank: typed("leaveblank"),
      consent: box("consent")?.checked ?? false,
    });
  }, [wake]);

  // Show a field's error only after a submit attempt, so the form does not
  // turn red while someone is still typing their first field. Takes the
  // message itself rather than a field name, so there is no computed lookup.
  const show = (message?: string) => (submitted ? message : undefined);

  // ---- Terminal states: the enquiry is done, so the fields are gone -------

  if (result?.kind === "sent") {
    return (
      <div
        role="status"
        className="surface p-6 sm:p-9"
      >
        <h3 className="font-display text-title">Thank you — we have your enquiry.</h3>
        <p className="mt-3 text-body text-soft">
          Your reference is{" "}
          <span className="font-semibold">{result.reference}</span>.
          Quote it if you phone us about this job.
        </p>
        <p className="mt-4 text-body text-soft">
          One of our team will read it and contact you directly.
          Nothing is scheduled automatically.
        </p>
        <p className="mt-4 text-small text-soft">
          Urgent? Phone{" "}
          <a className="link" href={PHONE_HREF}>
            {FALLBACK_PHONE}
          </a>
          .
        </p>
        <button type="button" onClick={reset} className="link mt-6 min-h-[44px] text-body">
          Send another enquiry
        </button>
      </div>
    );
  }

  if (result?.kind === "discarded") {
    // Honeypot was filled. Nothing was stored, and we say nothing about why.
    return (
      <div role="status" className="surface p-6 sm:p-9">
        <h3 className="font-display text-title">Thank you — we have your enquiry.</h3>
        <p className="mt-3 text-body text-soft">
          If you need an answer urgently, phone{" "}
          <a className="link" href={PHONE_HREF}>
            {FALLBACK_PHONE}
          </a>
          .
        </p>
      </div>
    );
  }

  // ---- Non-terminal problems: keep the fields, explain what happened ------

  const banner = (() => {
    if (!result) return null;

    if (result.kind === "undelivered") {
      // Never claim it was sent. We genuinely do not know.
      return {
        tone: "bad" as const,
        title: "We could not send that just now.",
        body: (
          <>
            Nothing has reached us yet, so please phone{" "}
            <a className="font-semibold underline" href={PHONE_HREF}>
              {FALLBACK_PHONE}
            </a>{" "}
            and we will take the details over the phone. You can also try again in a moment —
            retrying will not create a duplicate.
          </>
        ),
      };
    }

    if (result.kind === "rate-limited") {
      const wait = result.retryAfterSeconds;
      return {
        tone: "bad" as const,
        title: "That is a few enquiries in a short time.",
        body: (
          <>
            Please wait{" "}
            {wait ? `about ${Math.max(1, Math.ceil(wait / 60))} minute(s)` : "a few minutes"} and
            try again, or phone{" "}
            <a className="font-semibold underline" href={PHONE_HREF}>
              {FALLBACK_PHONE}
            </a>
            .
          </>
        ),
      };
    }

    if (result.kind === "challenge-failed") {
      return {
        tone: "bad" as const,
        title: "That check did not pass.",
        body: <>{result.message} Please try once more.</>,
      };
    }

    if (result.kind === "too-large") {
      return {
        tone: "bad" as const,
        title: "That message is too long to send.",
        body: <>Please shorten the description and try again.</>,
      };
    }

    if (result.kind === "invalid") {
      return {
        tone: "bad" as const,
        title: "Please check the details below.",
        body: unmappedErrors.length ? <>{unmappedErrors.join(" ")}</> : <>We have marked what needs fixing.</>,
      };
    }

    return null;
  })();

  // No field here has a `name`, on purpose. A browser that sends a form by itself, because this script
  // is not there yet, puts every field with a name in the address of the page, and that goes to the
  // host. build-site.mjs checks for it.
  return (
    <form
      ref={form}
      noValidate
      onSubmit={(event) => {
        event.preventDefault();
        void submit();
      }}
      className="surface p-5 sm:p-9"
    >
      {banner && (
        <div
          role="alert"
          className="alert mb-6 rounded-xl p-5 text-body"
        >
          <p className="font-semibold text-danger">{banner.title}</p>
          <p className="mt-1">{banner.body}</p>
        </div>
      )}

      {/* Two lines tall whichever it says, so the fields below never move. */}
      <p className="mb-5 min-h-[45px] text-small text-soft sm:min-h-0">
        {restored ? (
          <>
            We kept what you typed on{" "}
            {restored.toLocaleDateString("en-ZA", { day: "numeric", month: "long" })}, on this device only.{" "}
            <button type="button" onClick={startOver} className="link">
              Clear it
            </button>
          </>
        ) : (
          <>
            We need the fields marked <span className="text-danger">*</span> to answer you. The rest is up
            to you.
          </>
        )}
      </p>

      <div className="grid gap-5 sm:grid-cols-2">
        <div className="sm:col-span-1">
          <label className={LABEL} htmlFor="enq-name">
            Your name <span className="text-danger">*</span>
          </label>
          <input
            id="enq-name"
            type="text"
            autoComplete="name"
            required
            value={draft.name}
            onChange={(e) => setField("name", e.target.value)}
            aria-invalid={show(errors.name) ? true : undefined}
            aria-describedby={show(errors.name) ? "enq-name-error" : undefined}
            className="input"
          />
          {show(errors.name) && (
            <p id="enq-name-error" className={ERROR}>
              {errors.name}
            </p>
          )}
        </div>

        <div className="sm:col-span-1">
          <label className={LABEL} htmlFor="enq-phone">
            Phone number <span className="text-danger">*</span>
          </label>
          <input
            id="enq-phone"
            type="tel"
            inputMode="tel"
            autoComplete="tel"
            required
            placeholder="0XX XXX XXXX"
            value={draft.phone}
            onChange={(e) => setField("phone", e.target.value)}
            aria-invalid={show(errors.phone) ? true : undefined}
            aria-describedby={show(errors.phone) ? "enq-phone-error" : undefined}
            className="input"
          />
          {show(errors.phone) && (
            <p id="enq-phone-error" className={ERROR}>
              {errors.phone}
            </p>
          )}
        </div>

        <div className="sm:col-span-1">
          <label className={LABEL} htmlFor="enq-email">
            Email <span className="font-normal text-soft">(optional)</span>
          </label>
          <input
            id="enq-email"
            type="email"
            autoComplete="email"
            value={draft.email}
            onChange={(e) => setField("email", e.target.value)}
            aria-invalid={show(errors.email) ? true : undefined}
            aria-describedby={show(errors.email) ? "enq-email-error" : undefined}
            className="input"
          />
          {show(errors.email) && (
            <p id="enq-email-error" className={ERROR}>
              {errors.email}
            </p>
          )}
        </div>

        <div className="sm:col-span-1">
          <label className={LABEL} htmlFor="enq-area">
            Suburb or town <span className="text-danger">*</span>
          </label>
          <input
            id="enq-area"
            type="text"
            autoComplete="address-level2"
            required
            placeholder="Polokwane"
            value={draft.area}
            onChange={(e) => setField("area", e.target.value)}
            aria-invalid={show(errors.area) ? true : undefined}
            aria-describedby={show(errors.area) ? "enq-area-error" : undefined}
            className="input"
          />
          {show(errors.area) && (
            <p id="enq-area-error" className={ERROR}>
              {errors.area}
            </p>
          )}
        </div>

        <div className="sm:col-span-2">
          <label className={LABEL} htmlFor="enq-service">
            What do you need? <span className="text-danger">*</span>
          </label>
          <div className="relative">
            <select
              id="enq-service"
              required
              value={draft.serviceType}
              onChange={(e) => setField("serviceType", e.target.value as typeof draft.serviceType)}
              aria-invalid={show(errors.serviceType) ? true : undefined}
              aria-describedby={show(errors.serviceType) ? "enq-service-error" : undefined}
              className="input appearance-none pr-12"
            >
              <option value="">Choose one…</option>
              {Object.entries(SERVICE_TYPE_LABELS).map(([type, label]) => (
                <option key={type} value={type}>
                  {label}
                </option>
              ))}
            </select>
            <svg aria-hidden="true" viewBox="0 0 24 24" className="pointer-events-none absolute right-4 top-1/2 h-4 w-4 -translate-y-1/2" fill="none" stroke="currentColor" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round">
              <path d="M5 9l7 7 7-7" />
            </svg>
          </div>
          {show(errors.serviceType) && (
            <p id="enq-service-error" className={ERROR}>
              {errors.serviceType}
            </p>
          )}
        </div>

        <div className="sm:col-span-2">
          <label className={LABEL} htmlFor="enq-message">
            What is wrong, or what do you need done?{" "}
            <span className="text-danger">*</span>
          </label>
          <textarea
            id="enq-message"
            required
            rows={5}
            maxLength={MESSAGE_MAX}
            placeholder="The cold room at our shop is holding 8°C instead of 2°C since yesterday."
            value={draft.message}
            onChange={(e) => setField("message", e.target.value)}
            aria-invalid={show(errors.message) ? true : undefined}
            aria-describedby={`enq-message-count${show(errors.message) ? " enq-message-error" : ""}`}
            className="input"
          />
          <div className="mt-1.5 flex items-start justify-between gap-4">
            {show(errors.message) ? (
              <p id="enq-message-error" className="text-small font-medium text-danger">
                {errors.message}
              </p>
            ) : (
              <span />
            )}
            <p id="enq-message-count" className="shrink-0 text-fine text-soft">
              {messageLength} / {MESSAGE_MAX}
            </p>
          </div>
        </div>

        <fieldset className="sm:col-span-2">
          <legend className={LABEL}>
            How should we reply? <span className="font-normal text-soft">(optional)</span>
          </legend>
          <div className="flex flex-wrap gap-2">
            {Object.entries(PREFERRED_CONTACT_LABELS).map(([option, label]) => {
              const selected = draft.preferredContact === option;
              return (
                <button
                  key={option}
                  type="button"
                  aria-pressed={selected}
                  onClick={() =>
                    setField(
                      "preferredContact",
                      selected ? "" : (option as typeof draft.preferredContact),
                    )
                  }
                  className="choice"
                >
                  {label}
                </button>
              );
            })}
          </div>
        </fieldset>
      </div>

      {/*
        Honeypot. Off-screen rather than display:none — some bots skip hidden
        inputs but will happily fill one that is merely positioned away. Not
        reachable by keyboard (tabindex -1) and hidden from assistive tech.
      */}
      <div aria-hidden="true" className="pointer-events-none absolute left-[-9999px] top-auto h-px w-px overflow-hidden">
        <label htmlFor="enq-leaveblank">Leave this field blank</label>
        <input
          id="enq-leaveblank"
          type="text"
          tabIndex={-1}
          autoComplete="off"
          value={draft.leaveBlank}
          onChange={(e) => setField("leaveBlank", e.target.value)}
        />
      </div>

      <div className="mt-6 border-t border-line pt-5">
        <div className="flex gap-3">
          <input
            id="enq-consent"
            type="checkbox"
            required
            checked={draft.consent}
            onChange={(e) => setField("consent", e.target.checked)}
            aria-invalid={show(errors.consent) ? true : undefined}
            aria-describedby={show(errors.consent) ? "enq-consent-error" : undefined}
            className="mt-0.5 h-6 w-6 shrink-0 accent-[#12131b]"
          />
          <label htmlFor="enq-consent" className="text-small text-fg">
            I agree that Rams @Elec may use the details above to contact me about this enquiry.{" "}
            <span className="text-soft">
              We keep them only for that purpose and do not share them. You can ask us to delete
              them at any time.
            </span>{" "}
            <span className="text-danger">*</span>
          </label>
        </div>
        {show(errors.consent) && (
          <p id="enq-consent-error" className={ERROR}>
            {errors.consent}
          </p>
        )}
        {/* Outside the label: the consent wording is recorded by version (CONSENT_VERSION). */}
        <p className="mt-3 pl-9 text-small">
          <Link href="/privacy#enquiry" className="link">
            What we do with your details
          </Link>
        </p>
      </div>

      {/*
        Turnstile renders only when a site key was present at build time. A
        site key is public by design; the secret stays on the server.
      */}
      {TURNSTILE_SITE_KEY && (
        <div className="mt-5">
          <Script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer />
          <div
            className="cf-turnstile"
            data-sitekey={TURNSTILE_SITE_KEY}
            data-theme="light"
            data-callback="onRamsElecTurnstile"
            ref={(node) => {
              if (!node) return;
              // The widget calls a global by name, so bridge it into state.
              (window as unknown as Record<string, unknown>).onRamsElecTurnstile = (
                token: string,
              ) => setTurnstileToken(token);
            }}
          />
        </div>
      )}

      {/*
        Off until the script is there: sent before that, the form would only come back empty.
        autocomplete, because Firefox otherwise turns the button on again by itself when the page
        is reloaded. React's types do not know that a button can have it.
      */}
      <button
        {...{ autoComplete: "off" }}
        type="submit"
        disabled={!awake || submitting}
        className="btn-primary mt-6 w-full disabled:cursor-not-allowed disabled:opacity-60 sm:w-auto"
      >
        {submitting ? "Sending…" : "Send enquiry"}
      </button>

      {!awake && (
        <p className="not-awake text-small font-semibold">
          <span className="needs-script">The form is still loading. </span>
          If you cannot press “Send enquiry”, please phone us instead. What you typed has not been sent.
        </p>
      )}

      <p className="mt-4 text-small text-soft">
        Rather talk to someone? Phone{" "}
        <a className="link" href={PHONE_HREF}>
          {FALLBACK_PHONE}
        </a>
        .
      </p>
    </form>
  );
}
