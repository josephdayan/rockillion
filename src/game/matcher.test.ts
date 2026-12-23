import { describe, expect, it } from 'vitest';
import type { AnswerDef, Kind } from '../data/types';
import { buildIndex, matchAnswer } from './matcher';
import { normalize } from './normalize';

const ask = (kind: Kind, answers: AnswerDef[], extra: { rejects?: string[]; tooVague?: string[] } = {}) => {
  const { index } = buildIndex({ kind, answers, ...extra });
  return (typed: string) => {
    const r = matchAnswer(index, typed);
    return r.status === 'match' ? r.name : r.status === 'miss' ? r.reason : r.status;
  };
};

describe('normalize', () => {
  it('folds the ways a name can be typed into one', () => {
    expect(normalize('Mötley Crüe')).toBe('motley crue');
    expect(normalize('R.E.M.')).toBe('rem');
    expect(normalize('AC/DC')).toBe('ac dc');
    expect(normalize('A$AP')).toBe('asap');
    expect(normalize("Guns N' Roses")).toBe(normalize('guns and roses'));
    expect(normalize("Rock 'n' Roll")).toBe(normalize('Rock & Roll'));
    expect(normalize('Florence + the Machine')).toBe('florence and the machine');
    expect(normalize('Кино')).toBe('кино');
    expect(normalize('!!!')).toBe('!!!');
  });
});

describe('acts', () => {
  const band = ask(
    'act',
    [
      ['The Beatles', 1, 'Beatles', 'Fab Four'],
      ['Led Zeppelin', 1],
      ['AC/DC', 1],
      ["Guns N' Roses", 2, 'GNR'],
      ['The Smashing Pumpkins', 2],
      ['Steve Miller Band', 3],
      ['Neil Young', 2],
      ['Young the Giant', 2],
      ['The Black Keys', 3],
      ['Black Sabbath', 1],
      ['The Black Crowes', 3],
    ],
    { rejects: ['Backstreet Boys'] },
  );
  it('accepts names, nicknames and dropped words in any case', () => {
    expect(band('beatles')).toBe('The Beatles');
    expect(band('THE BEATLES')).toBe('The Beatles');
    expect(band('gnr')).toBe("Guns N' Roses");
    expect(band('guns and roses')).toBe("Guns N' Roses");
    expect(band('acdc')).toBe('AC/DC');
    expect(band('steve miller')).toBe('Steve Miller Band');
    expect(band('smashing')).toBe('The Smashing Pumpkins');
    expect(band('zeppelin')).toBe('Led Zeppelin');
  });
  it('forgives typos', () => {
    expect(band('led zepplin')).toBe('Led Zeppelin');
    expect(band('beetles')).toBe('The Beatles');
    expect(band('black sabath')).toBe('Black Sabbath');
  });
  it('does not accept generic words and known wrong answers', () => {
    expect(band('young')).toBe('unknown');
    expect(band('black')).toBe('unknown');
    expect(band('the band')).toBe('unknown');
    expect(band('backstreet boys')).toBe('known-wrong');
    expect(band('')).toBe('empty');
  });
});

describe('people', () => {
  const person = ask('person', [
    ['Jimi Hendrix', 1],
    ['Eddie Van Halen', 1],
    ['Alex Van Halen', 2],
    ['Roger Taylor', 2, 'Roger Meddows Taylor'],
    ['Mick Taylor', 2],
  ]);
  it('takes a surname when only one person has it', () => {
    expect(person('hendrix')).toBe('Jimi Hendrix');
    expect(person('jimmy hendrix')).toBe('Jimi Hendrix');
    expect(person('van halen')).toBe('Eddie Van Halen');
    expect(person('taylor')).toBe('ambiguous');
  });
});

describe('titles and genres', () => {
  it('takes the opening words of a title', () => {
    const song = ask('title', [['Smells Like Teen Spirit', 1], ['(I Can’t Get No) Satisfaction', 1, 'Satisfaction'], ['A Day in the Life', 2]]);
    expect(song('smells like')).toBe('Smells Like Teen Spirit');
    expect(song('teen spirit')).toBe('Smells Like Teen Spirit');
    expect(song('satisfaction')).toContain('Satisfaction');
    expect(song('day in the life')).toBe('A Day in the Life');
  });
  it('lets "rock" and "metal" be dropped from a genre, or added to it', () => {
    const genre = ask('genre', [['Glam rock', 1], ['Glam metal', 2], ['Shoegaze', 2]]);
    expect(genre('shoegaze rock')).toBe('Shoegaze');
    expect(genre('glam metal')).toBe('Glam metal');
    expect(genre('glam')).toBe('Glam rock');
  });
});

describe('huge pools', () => {
  const filler = Array.from({ length: 4000 }, (_, i): AnswerDef => [`Zq${i.toString(36)} Obscure${i}`, 4]);
  const band = ask('act', [['The Beatles', 1], ['Wishbone Ash', 4], ['Wishbone Asp', 4], ['Purple Mountains', 4], ...filler]);
  it('stays generous with famous names and strict with obscure ones', () => {
    expect(band('beetles')).toBe('The Beatles');
    expect(band('wishbone ash')).toBe('Wishbone Ash');
    expect(band('purple mountain')).toBe('Purple Mountains');
    expect(band('purple')).toBe('unknown');
    expect(band('purple fountain')).toBe('unknown');
  });
});
