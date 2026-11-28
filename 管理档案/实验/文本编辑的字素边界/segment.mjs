import assert from 'node:assert/strict';

const segmenter = new Intl.Segmenter('en', {granularity: 'grapheme'});
const cases = [
  ['combining', 'Xe\u0301', [0, 1, 3]],
  ['flag', 'X🇯🇵', [0, 1, 5]],
  ['zwj', 'X👩‍🔧', [0, 1, 6]],
  ['modifier', 'X👍🏾', [0, 1, 5]],
  ['three-RI', '🇯🇵🇺', [0, 4, 6]],
  ['prepend-RI', '🇧🇯🇵🇺', [0, 4, 8]],
  ['delete-X-joins', '🇯🇵', [0, 4]],
];
const codepoints = s => [...s].map(x => x.codePointAt(0).toString(16)).join('+');
console.log('node', process.versions.node, 'icu', process.versions.icu, 'unicode', process.versions.unicode);
for (const [name, text, expected] of cases) {
  const boundaries = [...segmenter.segment(text)].map(x => x.index).concat(text.length);
  assert.deepEqual(boundaries, expected);
  const scalar = [...text].slice(0, -1).join('');
  const whole = text.slice(0, boundaries.at(-2));
  const unit = text.slice(0, -1);
  console.log(name, JSON.stringify(boundaries), 'unit', codepoints(unit),
    'scalar', codepoints(scalar), 'cluster', codepoints(whole));
}
