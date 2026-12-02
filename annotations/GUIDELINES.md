# Labelling guidelines: SkillLens USAJOBS test set

These rules follow the definitions of the SkillSpan dataset (Zhang et al., 2022), so that
models trained on SkillSpan can be scored fairly on our sentences. Annotator: Arshi Zabeen Khan (AZK).

## The two labels

| Label | What it is | Typical form | Examples |
| --- | --- | --- | --- |
| **Skill** | Something a person can **do** | Verb phrase with its object | *analyze large data sets*, *brief senior leaders*, *develop data pipelines*, *communicate technical information* |
| **Knowledge** | Something a person **knows** | Noun phrase: tool, technology, topic, field, method, standard, certification | *Python*, *cloud computing*, *statistics*, *machine learning*, *RMF*, *Security+* |

Soft skills count: *work independently*, *lead a team* (Skill); *leadership* as a noun on its own is Knowledge only
if it is clearly a subject area, otherwise leave it out.

## Rules

1. **Copy the words exactly** as they appear in the sentence (the app checks this).
2. **Mark the shortest phrase that still means the whole skill.** Keep the object and its important modifiers
   (*analyze **large, complex** data sets*), leave out filler.
3. **Leave out frame words**: *experience in*, *ability to*, *knowledge of*, *proficiency with*, *skill in*,
   *demonstrated*, *must be able to*. Example: "Knowledge of **cloud security principles**".
4. **Split lists** into separate items: "Python, R and SQL" = three Knowledge lines.
   For "develop and maintain databases" write one Skill (*develop and maintain databases*), because both verbs share the object.
5. **A skill may contain knowledge.** In "build dashboards in Power BI", mark *build dashboards in Power BI* as Skill
   **and** *Power BI* as Knowledge.
6. **Do not mark** the job title, the agency, grades, locations, dates, pay, or application instructions
   ("upload your resume").
7. **Nothing to mark?** Leave both boxes empty and save. Many sentences have no skills; that is a valid answer.
8. **Unsure?** Decide quickly (under 20 seconds), stay consistent, and note the case under *Decisions* below.

## Decisions made while labelling

Write down any rule you had to decide on, so it is applied the same way every time.

| Date | Case | Decision |
| 2 Dec 2026 | Sentence names the job title (e.g. "serve as the Senior ... Engineer") | Do not mark the title; still mark subject areas named in the sentence |
| 2 Dec 2026 | List of expertise areas ("expert on X, Y, and Z") | Each item is Knowledge, on its own line |
| 2 Dec 2026 | Verb(s) followed by a list of objects ("leads and/or participates in discussions, meetings, ...") | One Skill covering the verb and the whole list; nouns on their own are not skills |
| 2 Dec 2026 | Several verbs, each with its own object | One Skill line per verb + object |
| 2 Dec 2026 | Names of regulations or documents that only say where rules are described (e.g. OPM Qualification Standards) | Not marked |
| 2 Dec 2026 | Hiring-process wording ("demonstrate the required competencies", "meet the qualifications") | Not marked; a Skill must name a concrete work activity |
| 2 Dec 2026 | "serve as advisor / expert" vs "serve as [formal job title]" | Advisor/expert role = Skill; formal job title = not marked |
| 2 Dec 2026 | Purpose clause ("... to ensure ...") | Not part of the skill; leave it out |
| 2 Dec 2026 | Soft skills written as nouns ("problem solving", "oral communication", "attention to detail") | Skill, one per line (they are abilities, not objects) |