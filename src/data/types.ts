/** 1 = the answer everybody gives first … 5 = the one Rockillion answer. */
export type Tier = 1 | 2 | 3 | 4 | 5;

/** What a question is about; the plan mixes these across a day. */
export type Group = 'songs' | 'albums' | 'acts' | 'people' | 'lists' | 'concepts';

/**
 * What kind of thing the answers are. Drives which shortened forms are understood:
 *  - act: "Band"/"Group" is optional, a unique leading or distinctive word is enough ("Zeppelin", "Smashing")
 *  - person: middle names are optional and a unique surname is enough ("Hendrix")
 *  - title: leading articles and bracketed parts are optional, unique leading words are enough ("Smells Like")
 *  - genre: "rock", "metal" and "music" at the end are optional
 *  - term: only the name and its aliases (plus typo tolerance)
 */
export type Kind = 'act' | 'person' | 'title' | 'genre' | 'term';

/** [canonical display name, tier, ...other accepted spellings] */
export type AnswerDef = [name: string, tier: Tier, ...aliases: string[]];

export interface QuestionDef {
  /** kebab-case, globally unique, never reused: the name of its file in bank/ */
  id: string;
  /** "Name a…" */
  prompt: string;
  kind: Kind;
  group: Group;
  /** one short clarifying line under the prompt */
  note?: string;
  /** for lists that drift over time: when the list was compiled */
  asOf?: string;
  /** plausible wrong answers that must never be auto-corrected into right ones */
  rejects?: string[];
  /** right in spirit but fits several answers: the player is asked to be more specific */
  tooVague?: string[];
  answers: AnswerDef[];
}
