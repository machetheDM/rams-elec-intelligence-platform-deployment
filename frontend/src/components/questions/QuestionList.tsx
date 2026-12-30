import type { Question } from "@/lib/questions";

/**
 * Questions that open one at a time to their answers. Plain <details>: they work without
 * scripts, and "find on this page" opens the right one.
 *
 * With `anchors`, each answer has the question's id. It is on the answer and not on the
 * question because a browser opens a closed <details> when a link points INSIDE it.
 */
export default function QuestionList({ questions, anchors = false }: { questions: readonly Question[]; anchors?: boolean }) {
  return (
    <div className="border-b border-line">
      {questions.map((q) => (
        // The browser may have opened the one a link points at before React arrives. That is not a mismatch.
        <details key={q.id} suppressHydrationWarning className="question border-t border-line">
          <summary className="flex cursor-pointer items-start justify-between gap-5 py-5">
            <h3 className="font-display text-title">{q.question}</h3>
            <svg aria-hidden="true" viewBox="0 0 24 24" className="question-mark mt-1 h-5 w-5 shrink-0" fill="none" stroke="currentColor" strokeWidth={2.4} strokeLinecap="round">
              <path d="M4 12h16" />
              <path className="question-open" d="M12 4v16" />
            </svg>
          </summary>
          <div id={anchors ? q.id : undefined} className="scroll-mt-44 pb-6 pr-8">
            <p className="max-w-[43rem] text-body text-soft">{q.answer}</p>
            {q.source && (
              <p className="mt-2 text-small text-soft">
                Source:{" "}
                <a href={q.source.href} rel="noopener" className="link font-normal">
                  {q.source.name}
                </a>
              </p>
            )}
          </div>
        </details>
      ))}
    </div>
  );
}
