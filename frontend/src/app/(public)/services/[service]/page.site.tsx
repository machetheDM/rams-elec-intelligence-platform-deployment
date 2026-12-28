import Link from "next/link";
import { notFound } from "next/navigation";

import Art from "@/components/art/Art";
import Breadcrumbs from "@/components/layout/Breadcrumbs";
import CallBand from "@/components/layout/CallBand";
import JsonLd from "@/components/layout/JsonLd";
import BuildInline from "@/components/motion/BuildInline";
import QuestionList from "@/components/questions/QuestionList";
import { AREAS, PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import { SERVICE_PICTURES } from "@/lib/equipment";
import { questionsAbout } from "@/lib/questions";
import { questionsSchema, serviceSchema } from "@/lib/schema";
import { SERVICE_GROUPS } from "@/lib/services";
import { shareAs } from "@/lib/share";

/**
 * One page per service, written from lib/services.ts and lib/questions.ts. The picture is
 * our own model of the kind of equipment, and puts itself together as it comes into view.
 */
interface Props {
  params: Promise<{ service: string }>;
}
export const dynamicParams = false;
export const generateStaticParams = () => SERVICE_GROUPS.map((group) => ({ service: group.id }));

const wanted = async ({ params }: Props) => {
  const { service } = await params;
  return SERVICE_GROUPS.find((group) => group.id === service) ?? notFound();
};

export async function generateMetadata(props: Props) {
  const group = await wanted(props);
  return {
    title: group.title,
    description: `${group.summary} Across ${AREAS}.`,
    alternates: { canonical: `/services/${group.id}` },
    ...shareAs("services", `${group.title}: Rams @Elec`),
  };
}

export default async function ServicePage(props: Props) {
  const group = await wanted(props);
  const picture = SERVICE_PICTURES.get(group.id);
  const questions = questionsAbout(group.id);
  const urgent = group.id === "emergency";
  const quote = `/inquire?service=${group.id}`;

  return (
    <>
      <JsonLd data={serviceSchema(group)} />
      {questions.length > 0 && <JsonLd data={questionsSchema(questions)} />}

      <div className="field-dark overflow-hidden">
        <div className="wrap pb-14 pt-8 lg:pb-20 lg:pt-12">
          <Breadcrumbs
            trail={[
              { name: "Services", href: "/services" },
              { name: group.title, href: `/services/${group.id}` },
            ]}
          />
          <div className="grid items-center gap-10 lg:grid-cols-[minmax(0,6fr)_minmax(0,6fr)] lg:gap-16">
            <div>
              <h1 className="max-w-[14ch] font-display text-display">{group.title}</h1>
              <p className="mt-6 max-w-[33rem] text-body text-soft">{group.summary}</p>
              <div className="mt-8 flex flex-col gap-3 sm:flex-row">
                <a href={PHONE_HREF} className="btn-primary">
                  Phone {PHONE_DISPLAY}
                </a>
                {!urgent && (
                  <Link href={quote} className="btn-outline">
                    Ask for a quote
                  </Link>
                )}
              </div>
              <p className="mt-6 text-body font-medium">
                {urgent
                  ? "Emergencies are handled by phone, not by the online form."
                  : "You see the quote before any work starts."}
              </p>
            </div>
            {picture && (
              <div className={`mx-auto w-full ${picture.tall ? "max-w-[360px]" : "max-w-[600px]"}`}>
                {picture.build ? (
                  <BuildInline art={picture.art} alt={picture.alt} {...picture.build} />
                ) : (
                  <Art name={picture.art} alt={picture.alt} className="h-auto w-full" />
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      <section className="field-light" aria-label="What it includes and how it runs">
        <div className="wrap sect grid gap-12 lg:grid-cols-[minmax(0,6fr)_minmax(0,6fr)] lg:gap-20">
          <div>
            <h2 className="font-display text-heading">What it includes</h2>
            <ul className="mt-6 border-b border-line">
              {group.includes.map((item) => (
                <li key={item} className="flex gap-4 border-t border-line py-4 text-body">
                  <svg aria-hidden="true" viewBox="0 0 24 24" className="mt-0.5 h-5 w-5 flex-shrink-0 text-tick">
                    <path d="M4 12.5 9.5 18 20 6.5" fill="none" stroke="currentColor" strokeWidth="3.2" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                  {item}
                </li>
              ))}
            </ul>
          </div>
          <div className="surface self-start p-7 sm:p-9">
            <h2 className="font-display text-heading">How it runs</h2>
            <ol className="mt-6 space-y-5">
              {group.howItRuns.map((step, index) => (
                <li key={step} className="grid grid-cols-[34px_minmax(0,1fr)] text-body">
                  <span className="font-display text-title tabular-nums text-accent">{index + 1}</span>
                  <span className="self-center text-soft">{step}</span>
                </li>
              ))}
            </ol>
          </div>
        </div>
      </section>

      {questions.length > 0 && (
        <section className="field-dark field-turn" aria-labelledby="asked-title">
          <div className="wrap sect grid gap-10 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)] lg:gap-16">
            <div>
              <h2 id="asked-title" className="max-w-[12ch] font-display text-heading">
                What people ask us
              </h2>
              <p className="mt-5 text-body">
                <Link href="/questions" className="link">
                  All questions and answers
                </Link>
              </p>
            </div>
            <QuestionList questions={questions} />
          </div>
        </section>
      )}

      <section className="field-light field-turn" aria-labelledby="other-title">
        <div className="wrap sect">
          <h2 id="other-title" className="font-display text-heading">
            What else we do
          </h2>
          <ul className="mt-8 grid gap-x-10 border-b border-line sm:grid-cols-2">
            {SERVICE_GROUPS.filter((other) => other.id !== group.id).map((other) => (
              <li key={other.id} className="border-t border-line">
                <Link href={`/services/${other.id}`} className="menu-item">
                  <span className="grid h-[88px] w-[88px] shrink-0 place-items-center">
                    <Art name={`small/${SERVICE_PICTURES.get(other.id)?.art}`} className="h-[76px] w-[76px] object-contain" />
                  </span>
                  <span>
                    <strong className="font-display text-title">{other.title}</strong>
                    <span className="mt-0.5 block text-body text-soft">{other.short}</span>
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <CallBand
        title={urgent ? "Something wrong right now?" : "Have a job like this?"}
        words={urgent ? "Phone us. We ask what has happened and tell you whether it is safe to wait." : "Tell us about it and we will quote it."}
        href={urgent ? null : quote}
      />
    </>
  );
}
