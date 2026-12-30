/**
 * Questions people ask, with their answers: one list for the front page, /questions, each
 * service's page, the site search and the chatbot (services/chatbot/build_knowledge.py
 * reads it, so keep it a plain list of plain strings). The chat quotes an answer without
 * its question, so each one has to make sense alone.
 *
 * WHERE THE ANSWERS COME FROM. Everything about the company restates lib/services.ts,
 * lib/work.ts, the cold-room section or the enquiry form's own wording. Everything about
 * the law names its source, read on 28 December 2026:
 *
 *   Electrical Installation Regulations, 2009: Government Gazette 31975, 6 March 2009,
 *   regulations 7 and 9 (the scanned Gazette at nioh.ac.za).
 *   Department of Employment and Labour, media statement, 22 October 2025 (gov.za).
 *
 * NOT ANSWERED, because nobody has confirmed it: how soon somebody can come, what a
 * call-out costs, whether a quote is free, and any guarantee. Ask the owner first.
 */
export interface Question {
  /** Its address on /questions, e.g. /questions#selling. */
  id: string;
  /** An id in lib/services.ts, or "general". */
  about: string;
  question: string;
  answer: string;
  /** Where the law or an official body says it. */
  source?: { name: string; href: string };
}

export const QUESTIONS: Question[] = [
  {
    id: "sunday",
    about: "emergency",
    question: "The power is out and it’s Sunday. Can somebody come?",
    answer:
      "Yes. We come out for power failures, tripping boards and cold room breakdowns any day of the week. Phone us: emergencies are handled by phone, not by the online form.",
  },
  {
    id: "burning",
    about: "emergency",
    question: "I smell burning, or a socket is sparking. What now?",
    answer:
      "If there is a fire or anyone is hurt, call the emergency services first. Then keep people away from it and phone us. Do not try to repair it yourself.",
  },
  {
    id: "load-shedding",
    about: "backup-power",
    question: "What will still run when load-shedding starts?",
    answer:
      "Tell us what has to stay on. We work out the load, recommend a set-up, and install a generator with manual or automatic changeover. We test it under load before we hand it over.",
  },
  {
    id: "changeover",
    about: "backup-power",
    question: "Can the generator take over by itself?",
    answer:
      "With an automatic changeover, yes. With a manual one, you switch over by hand. We install both, and recommend one once we know what has to keep running.",
  },
  {
    id: "kitchen",
    about: "kitchen-equipment",
    question: "Our oven is dead and the kitchen opens at six. Do you fix those?",
    answer:
      "Yes. We repair commercial kitchen equipment, such as ovens and ice machines. Tell us which machine has stopped and what it is doing.",
  },
  {
    id: "certificate",
    about: "electrical",
    question: "Who can test my wiring and give me a certificate?",
    answer:
      "A qualified electrician inspects and tests the installation to SANS 10142, lists any faults found and quotes for the repairs. We issue the certificate of compliance where it applies.",
  },
  {
    id: "selling",
    about: "electrical",
    question: "I am selling my property. Do I need a certificate?",
    answer:
      "Yes. A valid certificate of compliance has to be handed over before the property changes hands, and the law does not accept one that is more than two years old.",
    source: {
      name: "Department of Employment and Labour",
      href: "https://www.gov.za/news/media-statements/employment-and-labour-electrical-installation-laws-and-certificate-compliance",
    },
  },
  {
    id: "alterations",
    about: "electrical",
    question: "I had wiring added. Is my old certificate still good?",
    answer:
      "Your old certificate covers the work it was issued for, but not the new part. The law asks for a certificate for at least the addition, and whoever does the work must see that one is issued.",
    source: {
      name: "Electrical Installation Regulations, 2009",
      href: "https://www.nioh.ac.za/wp-content/uploads/2020/03/eir2009.pdf",
    },
  },
  {
    id: "renting",
    about: "electrical",
    question: "I rent my property out. Does it need a certificate?",
    answer:
      "Yes. The landlord or the user of an installation must have a valid certificate for it. The exception is an installation from before 23 October 1992 that has not changed owner since 1 March 1994 and has not been altered.",
    source: {
      name: "Electrical Installation Regulations, 2009",
      href: "https://www.nioh.ac.za/wp-content/uploads/2020/03/eir2009.pdf",
    },
  },
  {
    id: "warm-room",
    about: "refrigeration",
    question: "My cold room is running but it is not cold. What could it be?",
    answer:
      "A cold room that runs but stays warm can have an iced-up coil, a blocked drain, a worn door seal that lets warm air in, or a fault in the compressor or the thermostat. A technician finds the fault before anything is replaced. If your stock is at risk, phone us.",
  },
  {
    id: "new-room",
    about: "refrigeration",
    question: "Can you build a cold room for my shop?",
    answer:
      "Yes. We install new cold rooms sized to what you store. Tell us what has to stay cold and where it will stand. A technician inspects the site, and you get a written quote before any work starts.",
  },
  {
    id: "aircon-size",
    about: "hvac",
    question: "What size of air conditioner do I need?",
    answer:
      "The right size depends on the space and how it is used, so tell us both. We check the site and recommend a unit size and a position for it before we quote.",
  },
  {
    id: "aircon-service",
    about: "hvac",
    question: "What do you do when you service an air conditioner?",
    answer:
      "We see to the filters, the coils, the gas and the drainage. If there is a fault, we find it and repair it.",
  },
  {
    id: "ready",
    about: "general",
    question: "What should I have ready when I phone?",
    answer:
      "Have your town ready, what has stopped, what it is doing or not doing, and since when. If it is a machine, read us the name and model from its label.",
  },
  {
    id: "quote",
    about: "general",
    question: "How do I get a quote?",
    answer:
      "Phone us, or send an enquiry from this site. We do not publish prices: you get a written quote for your job, and you see it before any work starts.",
  },
  {
    id: "after",
    about: "general",
    question: "What happens after I send an enquiry?",
    answer:
      "One of our team reads your enquiry and contacts you directly. You can tell us whether you want a phone call, a WhatsApp message or an email. Nothing is scheduled automatically.",
  },
];

export const questionsAbout = (about: string) => QUESTIONS.filter((q) => q.about === about);
