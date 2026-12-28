import CallBand from "@/components/layout/CallBand";
import JsonLd from "@/components/layout/JsonLd";
import PageHead from "@/components/layout/PageHead";
import OpenLinked from "@/components/questions/OpenLinked";
import QuestionList from "@/components/questions/QuestionList";
import { QUESTIONS, questionsAbout } from "@/lib/questions";
import { questionsSchema } from "@/lib/schema";
import { SERVICE_GROUPS } from "@/lib/services";
import { shareAs } from "@/lib/share";

/** Every question in lib/questions.ts, by what it is about. The chat answers from the same list. */
export const metadata = {
  title: "Questions and answers",
  description:
    "Certificates of compliance when you sell or rent, cold rooms that will not stay cold, generators and load-shedding, emergencies on a Sunday, and how to get a quote.",
  alternates: { canonical: "/questions" },
  ...shareAs("home", "Questions people ask Rams @Elec"),
};

const GROUPS = [{ id: "general", title: "Quotes and enquiries" }, ...SERVICE_GROUPS]
  .map(({ id, title }) => ({ id: `about-${id}`, title, questions: questionsAbout(id) }))
  .filter((group) => group.questions.length > 0);

export default function QuestionsPage() {
  return (
    <>
      <OpenLinked />
      <JsonLd data={questionsSchema(QUESTIONS)} />
      <PageHead title="Questions and answers" trail={[{ name: "Questions and answers", href: "/questions" }]}>
        <p>
          What people ask before a job. If yours is not here, ask us: use the chat on this page, or
          phone.
        </p>
      </PageHead>

      <div className="field-light">
        <div className="wrap sect grid gap-10 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)] lg:gap-16">
          <nav aria-label="On this page" className="lg:sticky lg:top-28 lg:self-start">
            <ul className="jump">
              {GROUPS.map((group) => (
                <li key={group.id}>
                  <a href={`#${group.id}`}>{group.title}</a>
                </li>
              ))}
            </ul>
          </nav>
          <div className="space-y-14">
            {GROUPS.map((group) => (
              <section key={group.id} id={group.id} aria-labelledby={`${group.id}-title`} className="scroll-mt-28">
                <h2 id={`${group.id}-title`} className="mb-5 font-display text-heading">
                  {group.title}
                </h2>
                <QuestionList questions={group.questions} anchors />
              </section>
            ))}
          </div>
        </div>
      </div>

      <CallBand title="Still not sure?" words="Phone us, or describe the problem and we will tell you what it needs." />
    </>
  );
}
